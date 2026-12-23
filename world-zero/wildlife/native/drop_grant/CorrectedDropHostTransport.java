package origins.wilddrops;

import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.*;

/** Concrete bounded DROP child of the REWARDS unit. Signed worker quotes/permits enter
 * off-thread, native main performs only exact read/project/freeze/start, then the existing
 * native writer performs one mutation; projection and receipt files publish off-thread.
 * The installation still requires independently reviewed authentication/durable authority. */
public final class CorrectedDropHostTransport implements CorrectedDropLane.Host,CorrectedDropQuoteTransport.Admission{
 public interface Authority{
  boolean reviewed(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,Full43RuntimeCodeWitness.Witness code,String book,String policy,Map<String,String> independentPins);
  boolean current(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,long tick);
  boolean currentQuote(MinecraftServer s,class_3218 w,class_3222 actor,UUID owner,UUID session,UUID nonce,long tick);
  boolean priorSettled(UUID owner,String previousPlan,String nextPlan);
  default boolean exactQuoteWire(UUID nonce,byte[] raw,byte[] tag){return false;}
  default void pumpNative(long tick){}
  default boolean currentReservation(class_3222 actor,CorrectedOwnerPermit.Plan plan,long tick){return false;}
  default boolean unstartedObserved(CorrectedOwnerPermit.Plan plan,long nativeTick){return false;}
  default boolean releasedObserved(CorrectedOwnerPermit.Plan plan,long nativeTick){return false;}
  default boolean neverInstalledObserved(CorrectedOwnerPermit.Plan plan,long nativeTick){return false;}
  default boolean expiredQuote(UUID nonce){return false;}
  default void retireNative(){}
  /** Worker-published immutable durable common STARTED/receipt hold. Called from both threads: no disk IO and no native reads here. */
  boolean durableFrozen(UUID owner,UUID nonce,String intent);
  /** Worker-only actual RESERVED observation issued only after native install + retained check.
   * Independently persist the acknowledgement; worker cannot issue STARTED just from a quote. */
  boolean reservedObserved(CorrectedOwnerPermit.Plan plan,long nativeTick);
  Path playerdata(class_3218 w);
  void uncertain(UUID owner,UUID nonce);
 }
 public static final class Active{
  private final CorrectedDropLane lane;private Active(CorrectedDropLane lane){this.lane=lane;}
  public boolean ready(){return lane.ready();}public void tick(MinecraftServer s){lane.tick(s);}
  public void join(class_3222 actor){lane.join(actor);}public void leave(class_3222 actor){lane.leave(actor);}public void retire(){lane.retire();}
 }
 private enum Phase{PROJECTED,RESERVED,STARTED,DISPATCHED,RELEASED,UNCERTAIN}
 private static final class Entry{
  final CorrectedDropQuoteTransport.Projected projected;final class_3222 actor;final CorrectedOwnerPermit.Plan plan;final String intent;
  volatile Phase phase=Phase.PROJECTED;volatile boolean projectionPublished,reservedAck,receiptPublished,ackPending,expiryAckPending,releaseAckPending,releaseAckPublished;boolean reservedSeen,nativeInstalled,nativeStarted;
  volatile CorrectedDropLane.Release release;
  Entry(CorrectedDropQuoteTransport.Projected p,class_3222 actor,CorrectedOwnerPermit.Plan plan){projected=p;this.actor=actor;this.plan=plan;intent=plan.intent();}
 }
 private record Incoming(CorrectedOwnerPermit.Permit permit,byte[] raw,byte[] seal){Incoming{raw=raw.clone();seal=seal.clone();}}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Full43RuntimeCodeWitness.Witness code;
 private final Authority authority;private final SecretKey coordinator,receiptKey;private final CorrectedDropBook book;private final CorrectedDropQuoteTransport quotes;private final CorrectedDropProofSpool spool;
 private final Map<String,String> pins;private final Thread nativeThread;
 private final ArrayBlockingQueue<CorrectedDropQuoteTransport.Signed> quoteQueue=new ArrayBlockingQueue<>(32);
 private final ArrayBlockingQueue<Incoming> permitQueue=new ArrayBlockingQueue<>(64);
 private final ConcurrentMap<UUID,Entry> entries=new ConcurrentHashMap<>();
 private final Set<UUID> seen=new HashSet<>();
 private final ThreadPoolExecutor io=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(32),r->{var t=new Thread(r,"origins-corrected-drop-host-transport");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
 private volatile boolean retired;private Active active;
 /** Constructor deliberately off native main thread: private spool path inspection performs IO. */
 public CorrectedDropHostTransport(boolean explicit,MinecraftServer server,class_3218 world,CorrectedNativeOwnerFence fence,Full43RuntimeCodeWitness.Witness code,Authority authority,Path privateSpool,Thread nativeThread,byte[] bookRaw,SecretKey coordinator,SecretKey quote,SecretKey projection,SecretKey receipt,Map<String,String> pins)throws Exception{
  if(!explicit||server==null||world==null||fence==null||code==null||authority==null||nativeThread==null||Thread.currentThread()==nativeThread||!CorrectedDropNativeWriter.validKey(coordinator)||!CorrectedDropNativeWriter.validKey(quote)||!CorrectedDropNativeWriter.validKey(projection)||!CorrectedDropNativeWriter.validKey(receipt)||pins==null||!pins.equals(Map.of("coordinator",CorrectedDropBook.hash(coordinator.getEncoded()),"quote",CorrectedDropBook.hash(quote.getEncoded()),"projection",CorrectedDropBook.hash(projection.getEncoded()),"receipt",CorrectedDropBook.hash(receipt.getEncoded())))||new HashSet<>(pins.values()).size()!=4)throw new IllegalArgumentException("exact independent corrected DROP host");
  this.server=server;this.world=world;this.fence=fence;this.code=code;this.authority=authority;this.nativeThread=nativeThread;this.coordinator=coordinator;receiptKey=receipt;this.pins=Map.copyOf(pins);
  book=new CorrectedDropBook(bookRaw);quotes=new CorrectedDropQuoteTransport(true,book,quote,projection,pins.get("quote"),pins.get("projection"));spool=new CorrectedDropProofSpool(true,privateSpool,nativeThread,projection,receipt,pins.get("projection"),pins.get("receipt"));
 }
 public boolean reviewReadyForComposition(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact){return reviewReady(s,w,exact,CorrectedDropBook.INDEX,CorrectedDropBook.POLICY);}
 @SuppressWarnings("unchecked")
 public static boolean validDescriptor(AttachmentType<?> descriptor){return descriptor!=null&&CorrectedDropReceipt.descriptor((AttachmentType<CorrectedDropReceipt.Mark>)descriptor);}
 public static AttachmentType<?> receiptDescriptor(boolean explicit){if(!explicit)return null;return AttachmentRegistry.<CorrectedDropReceipt.Mark>create(class_2960.method_60654(CorrectedDropReceipt.ID),b->b.persistent(CorrectedDropReceipt.CODEC).copyOnDeath());}
 @SuppressWarnings("unchecked")
 public Active bind(boolean explicit,AttachmentType<?> descriptor,CorrectedWoodlandRuntimeComposition.Token token)throws ReflectiveOperationException{
  if(!explicit||retired||active!=null||Thread.currentThread()!=nativeThread||descriptor==null||!CorrectedDropReceipt.descriptor((AttachmentType<CorrectedDropReceipt.Mark>)descriptor))return null;
  var child=CorrectedDropLane.candidate(true,server,world,fence,code,this,book,(AttachmentType<CorrectedDropReceipt.Mark>)descriptor,receiptKey,token);if(child==null)return null;active=new Active(child);return active;
 }
 /** Private transport input only; authenticates exact quote on next native tick. */
 public boolean offerQuote(byte[] raw,byte[] tag){return !retired&&Thread.currentThread()!=nativeThread&&raw!=null&&raw.length>=1&&raw.length<=16384&&tag!=null&&tag.length==32&&quoteQueue.offer(new CorrectedDropQuoteTransport.Signed(raw,tag));}
 public boolean offerPermit(byte[] raw,byte[] seal){
  if(retired||Thread.currentThread()==nativeThread)return false;var permit=CorrectedOwnerPermit.verify(raw,seal,coordinator);
  if(permit==null||!"DROP".equals(permit.plan().lane())||!sameScope(permit.plan()))return false;return permitQueue.offer(new Incoming(permit,raw,seal));
 }
 private boolean sameScope(CorrectedOwnerPermit.Plan p){var s=fence.scope();return p!=null&&s.world().equals(p.world())&&s.deployment().equals(p.deployment())&&s.stage().equals(p.stage())&&s.geometry().equals(p.geometry())&&s.packset().equals(p.packset());}
 private boolean nativeNow(long tick){return !retired&&Thread.currentThread()==nativeThread&&server.method_18854()&&world.method_8503()==server&&world.method_8510()==tick&&fence.accepts(server,fence.scope())&&authority.current(server,world,fence.scope(),tick);}
 @Override public boolean reviewReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,String book,String policy){return s==server&&w==world&&fence.scope().equals(scope)&&exactReviewedDropWriter(scope,code,book,policy);}
 @Override public boolean exactReviewedDropWriter(CorrectedNativeOwnerFence.Scope scope,Full43RuntimeCodeWitness.Witness proof,String book,String policy){return !retired&&proof==code&&fence.scope().equals(scope)&&CorrectedDropBook.INDEX.equals(book)&&CorrectedDropBook.POLICY.equals(policy)&&code.matchesActualClassOrigin(getClass())&&authority.reviewed(server,world,scope,proof,book,policy,pins);}
 @Override public boolean current(class_3218 w,CorrectedNativeOwnerFence.Scope scope,long tick){return w==world&&scope.equals(fence.scope())&&nativeNow(tick);}
 @Override public boolean current(MinecraftServer s,class_3218 w,class_3222 actor,CorrectedDropReceipt.Scope scope,long tick){return s==server&&w==world&&nativeNow(tick)&&scope.deployment(fence.scope())&&authority.currentQuote(s,w,actor,scope.owner(),scope.session(),scope.nonce(),tick);}
 private static CorrectedOwnerPermit.Plan plan(CorrectedDropReceipt.Mark m){var s=m.scope();return new CorrectedOwnerPermit.Plan(s.stage(),s.geometry(),s.packset(),s.world(),s.deployment(),s.owner(),s.session(),s.nonce(),"DROP",s.revision(),s.observed(),s.expires(),CorrectedDropReceipt.planSha(m));}
 private void schedule(Runnable r){io.execute(r);}
 private void reject(Entry e){
  Phase previous=e.phase;if(previous==Phase.RELEASED)return;e.phase=Phase.UNCERTAIN;
  if(Thread.currentThread()==nativeThread&&(previous==Phase.STARTED||previous==Phase.DISPATCHED)&&fence.startedExactUnclaimed(e.actor,e.plan))fence.externalMutation(e.plan.owner());
  try{schedule(()->authority.uncertain(e.plan.owner(),e.plan.nonce()));}catch(RejectedExecutionException ignored){}
 }
 private void project(CorrectedDropQuoteTransport.Signed wire,long tick){
  var scope=quotes.scope(wire,tick);if(scope==null||!authority.exactQuoteWire(scope.nonce(),wire.raw(),wire.tag())||!scope.deployment(fence.scope())||fence.frozen(scope.owner())||seen.contains(scope.nonce())||entries.values().stream().anyMatch(e->e.plan.owner().equals(scope.owner())))return;
  var actor=server.method_3760().method_14602(scope.owner());if(actor==null)return;var p=quotes.online(wire,server,world,actor,fence,this);if(p==null)return;
  seen.add(scope.nonce());var e=new Entry(p,actor,plan(p.mark()));entries.put(scope.nonce(),e);
  try{schedule(()->{try{e.projectionPublished=!retired&&spool.publishProjection(p);}catch(Exception|LinkageError denied){e.projectionPublished=false;}if(!e.projectionPublished)reject(e);});}catch(RejectedExecutionException denied){reject(e);}
 }
 private void reserved(Entry e,long tick){
  e.ackPending=true;try{schedule(()->{try{e.reservedAck=!retired&&e.phase==Phase.RESERVED&&authority.reservedObserved(e.plan,tick);}catch(RuntimeException|LinkageError denied){e.reservedAck=false;}finally{e.ackPending=false;}if(!e.reservedAck)reject(e);});}catch(RejectedExecutionException denied){e.ackPending=false;reject(e);}
 }
 private void releaseObserved(Entry e,long tick){if(e.releaseAckPending||e.releaseAckPublished)return;e.releaseAckPending=true;try{schedule(()->{try{e.releaseAckPublished=authority.releasedObserved(e.plan,tick);}finally{e.releaseAckPending=false;}});}catch(RejectedExecutionException denied){e.releaseAckPending=false;}}
 private void apply(Incoming in,long tick){
  var p=in.permit();var e=entries.get(p.plan().nonce());if(e==null||!e.plan.equals(p.plan())||p.tick()>tick)return;
  switch(p.phase()){
   case "RESERVED" -> {
    if(e.phase!=Phase.PROJECTED)return;e.reservedSeen=true;if(tick>e.plan.expires()){e.phase=Phase.UNCERTAIN;return;}
    if(!e.projectionPublished){if(!permitQueue.offer(in))reject(e);return;}
    if(!authority.currentReservation(e.actor,e.plan,tick)){reject(e);return;}
    e.nativeInstalled=fence.installReserved(in.raw(),in.seal(),e.actor);if(!e.nativeInstalled||!fence.reservedExact(e.actor,e.plan)){reject(e);return;}
    e.phase=Phase.RESERVED;reserved(e,tick);
   }
   case "STARTED" -> {
    if(e.phase!=Phase.RESERVED||tick>e.plan.expires())return;
    if(e.ackPending&&!e.reservedAck){if(!permitQueue.offer(in))reject(e);return;}
    if(!e.reservedAck||!fence.advanceExact(e.actor,e.plan,in.raw(),in.seal())||!fence.startedExactUnclaimed(e.actor,e.plan)){reject(e);return;}
    e.nativeStarted=true;e.phase=Phase.STARTED;
   }
   case "EXPIRED" -> {
    if((e.phase==Phase.PROJECTED||e.phase==Phase.UNCERTAIN)&&tick>e.plan.expires()&&!fence.frozen(e.plan.owner())&&!e.nativeInstalled&&!e.nativeStarted){e.phase=Phase.RELEASED;releaseObserved(e,tick);return;}
    if((e.phase==Phase.RESERVED||e.phase==Phase.UNCERTAIN)&&fence.expiredUnstartedExact(e.actor,e.plan)&&fence.releasePlanExact(e.plan,"EXPIRED",in.raw(),in.seal())){e.phase=Phase.RELEASED;releaseObserved(e,tick);}
   }
   case "SETTLED" -> {
    if(e.phase==Phase.DISPATCHED){if(e.receiptPublished)e.release=new CorrectedDropLane.Release(in.raw(),in.seal());else if(!permitQueue.offer(in))reject(e);}
   }
   default -> {}
  }
 }
 @Override public void pump(class_3218 w,long tick){
  if(w!=world||!nativeNow(tick))throw new IllegalStateException("exact corrected DROP transport unavailable");authority.pumpNative(tick);
  int count=Math.min(16,permitQueue.size());for(int i=0;i<count;i++){var p=permitQueue.poll();if(p!=null)apply(p,tick);}
  for(var e:List.copyOf(entries.values())){
   if(e.phase==Phase.RELEASED){if(e.releaseAckPublished)entries.remove(e.plan.nonce(),e);else releaseObserved(e,tick);}
   else if(e.phase==Phase.STARTED&&tick>e.plan.expires())reject(e);
   else if((e.phase==Phase.RESERVED||e.phase==Phase.UNCERTAIN)&&tick>e.plan.expires()&&!e.nativeStarted&&!e.expiryAckPending&&fence.expiredUnstartedExact(e.actor,e.plan)){e.expiryAckPending=true;try{schedule(()->{try{authority.unstartedObserved(e.plan,tick);}finally{e.expiryAckPending=false;}});}catch(RejectedExecutionException denied){e.expiryAckPending=false;reject(e);}}
   else if(e.phase==Phase.UNCERTAIN&&e.reservedSeen&&!e.nativeInstalled&&!e.nativeStarted&&tick>e.plan.expires()&&!e.expiryAckPending&&!fence.frozen(e.plan.owner())&&e.actor.method_45163()!=null&&e.plan.session().equals(e.actor.method_45163().comp_1085())&&CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,e.actor)){e.expiryAckPending=true;try{schedule(()->{try{authority.neverInstalledObserved(e.plan,tick);}finally{e.expiryAckPending=false;}});}catch(RejectedExecutionException denied){e.expiryAckPending=false;}}
   else if(e.phase==Phase.PROJECTED&&tick>e.plan.expires()&&!e.reservedSeen&&authority.expiredQuote(e.plan.nonce()))entries.remove(e.plan.nonce(),e);
  }
  drainProjectionQuotes(entries::size,seen::size,()->{var q=quoteQueue.poll();if(q!=null)project(q,tick);});
 }
 /** Recheck hard caps before each dequeue; one successful quote may fill either. */
 static void drainProjectionQuotes(java.util.function.IntSupplier active,java.util.function.IntSupplier observed,Runnable poll){
  for(int i=0;i<2&&active.getAsInt()<32&&observed.getAsInt()<100000;i++)poll.run();
 }
 @Override public CorrectedDropLane.Request next(class_3218 w,long tick,Set<UUID> excluded){
  if(w!=world||!nativeNow(tick))return null;
  for(var e:entries.values().stream().sorted(Comparator.comparing(x->x.plan.nonce())).toList()){
   if(e.phase!=Phase.STARTED||excluded.contains(e.plan.owner()))continue;
   if(!fence.startedExactUnclaimed(e.actor,e.plan)||!authority.durableFrozen(e.plan.owner(),e.plan.nonce(),e.intent)){reject(e);continue;}
   var request=e.projected.request(e.actor);if(request==null){reject(e);continue;}e.phase=Phase.DISPATCHED;return request;
  }return null;
 }
 private Entry exact(CorrectedDropReceipt.Mark mark,String intent){if(mark==null||!CorrectedDropReceipt.valid(mark))return null;var e=entries.get(mark.scope().nonce());return e!=null&&e.phase==Phase.DISPATCHED&&e.intent.equals(intent)&&mark.equals(e.projected.mark())?e:null;}
 @Override public boolean exactDropSource(class_3218 w,class_3222 p,CorrectedDropReceipt.Mark mark,String intent){var e=exact(mark,intent);return e!=null&&w==world&&p==e.actor&&nativeNow(world.method_8510())&&authority.durableFrozen(e.plan.owner(),e.plan.nonce(),intent);}
 @Override public boolean priorSettled(class_3218 w,class_3222 p,CorrectedDropReceipt.Mark previous,CorrectedDropReceipt.Mark next){String intent=CorrectedDropReceipt.planSha(next);var e=exact(next,intent);return e!=null&&w==world&&p==e.actor&&authority.priorSettled(e.plan.owner(),previous==null?null:CorrectedDropReceipt.planSha(previous),intent);}
 @Override public String otherCustody(class_3218 w,class_3222 p){return w==world?CorrectedDropCustody.actual(w,p):null;}
 @Override public String savedOtherCustody(class_2487 root,class_7225.class_7874 registry,UUID owner){return CorrectedDropCustody.saved(root,owner);}
 @Override public Path playerdata(class_3218 w){return w==world?authority.playerdata(w):null;}
 @Override public boolean durableStillFrozen(CorrectedDropReceipt.Mark mark,String intent){var e=exact(mark,intent);return !retired&&e!=null&&authority.durableFrozen(e.plan.owner(),e.plan.nonce(),intent);}
 @Override public boolean commitNativeDrop(CorrectedDropNativeWriter.Proof proof){
  if(proof==null||Thread.currentThread()==nativeThread)return false;var e=exact(proof.mark(),CorrectedDropReceipt.planSha(proof.mark()));
  if(e==null||!durableStillFrozen(proof.mark(),e.intent))return false;try{e.receiptPublished=spool.publishReceipt(proof);return e.receiptPublished;}catch(Exception|LinkageError denied){return false;}
 }
 @Override public CorrectedDropLane.Release release(CorrectedDropReceipt.Mark mark,long tick){var e=exact(mark,CorrectedDropReceipt.planSha(mark));return e!=null&&e.receiptPublished&&nativeNow(tick)?e.release:null;}
 @Override public void released(CorrectedDropReceipt.Mark mark,long tick){if(mark==null)return;var e=exact(mark,CorrectedDropReceipt.planSha(mark));if(e!=null&&e.receiptPublished&&e.release!=null){e.phase=Phase.RELEASED;releaseObserved(e,tick);}}
 @Override public void quarantine(CorrectedDropReceipt.Mark mark){if(mark!=null){var e=entries.get(mark.scope().nonce());if(e!=null)reject(e);}}
 @Override public void uncertain(UUID owner,UUID nonce){var e=entries.get(nonce);if(e!=null&&e.plan.owner().equals(owner))reject(e);}
 @Override public void retireTransport(){if(retired)return;retired=true;quoteQueue.clear();permitQueue.clear();for(var e:entries.values())reject(e);authority.retireNative();io.shutdown();}
}
