package origins.huntxp;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import java.nio.file.Path;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.wilddrops.CorrectedDropHostTransport;
/** Actual corrected selected dungeon reward coordinator. One native saved profile write per exact started owner fence; immutable receipt worker never writes playerdata. */
public final class CorrectedRewardsCompositionUnit implements CorrectedWoodlandRuntimeComposition.Unit {
 record Request(class_3222 actor,FiftyHuntXpNativeSave.DurableProof before,FiftyHuntXpNativeSave.FirstService first,FiftyHuntXpPersistentProfile after,UUID nonce,byte[] marker){Request{marker=marker.clone();}@Override public byte[] marker(){return marker.clone();}}
 record Release(byte[] raw,byte[] seal){Release{raw=raw.clone();seal=seal.clone();}@Override public byte[] raw(){return raw.clone();}@Override public byte[] seal(){return seal.clone();}}
 interface Host extends FiftyHuntXpNativeSave.NativeHost {
  boolean reviewReady(MinecraftServer server,class_3218 world,CorrectedNativeOwnerFence.Scope exact,CorrectedOriginScope scope);
  boolean current(CorrectedOriginScope scope,class_3218 world,long tick);
  Request next(CorrectedOriginScope scope,class_3218 world,long tick,Set<UUID> excludedOwners);
  boolean exactRequest(Request request,long tick);
  /** Original common token must be handed to concrete host before any native effect. */
  default boolean claimed(Request request,CorrectedNativeOwnerFence.WriteToken owner,long tick){return false;}
  default void released(Request request){}
  default void retireHost(){}
  /** Independent original receipt/freeze still current; scoreboard is only an absolute mirror. */
  default boolean exactMirror(Request request,FiftyHuntXpNativeSave.DurableProof proof,long tick){return false;}
  boolean publishReceipt(byte[] raw,String tag);
  Release settled(Request request,byte[] raw,String tag,long tick);
  void uncertain(UUID owner,UUID nonce);
 }
 private static final class Work {final Request request;final CorrectedNativeOwnerFence.WriteToken owner;final long savedTick;final AtomicBoolean busy=new AtomicBoolean();volatile FiftyHuntXpNativeSave.DurableProof proof;volatile DungeonRewardCommitWire.Wire wire;volatile boolean published,failed;Work(Request r,CorrectedNativeOwnerFence.WriteToken o,long t){request=r;owner=o;savedTick=t;}}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedOriginScope scope;private final AttachmentType<FiftyHuntXpPersistentProfile> profile;private final Host host;private final CorrectedFactionRewardLane.Host factionHost;private final CorrectedDropHostTransport dropHost;private final AttachmentType<?> dropReceipt;private final byte[] receiptKey,factionKey,xpReceiptKey;private final String receiptPin,factionPin,xpReceiptPin;
 private final Map<UUID,Work> pending=new ConcurrentHashMap<>();private final Set<UUID> consumed=new HashSet<>();private final ThreadPoolExecutor worker=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(8),r->{var t=new Thread(r,"origins-corrected-dungeon-rewards");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
 private CorrectedWoodlandRuntimeComposition.Prepared prepared;private CorrectedWoodlandRuntimeComposition.Token token;private FiftyHuntXpNativeSave save;private FiftyHuntXpScoreMirror mirror;private CorrectedFactionRewardLane faction;private CorrectedDropHostTransport.Active dropActive;private volatile boolean retired;private boolean armed;private long lastFaction=Long.MIN_VALUE;
 CorrectedRewardsCompositionUnit(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness code,CorrectedOriginScope scope,AttachmentType<FiftyHuntXpPersistentProfile> profile,Host host,CorrectedFactionRewardLane.Host factionHost,byte[] receiptKey,String receiptPin,byte[] factionKey,String factionPin,byte[] xpReceiptKey,String xpReceiptPin,CorrectedDropHostTransport dropHost,AttachmentType<?> dropReceipt){server=Objects.requireNonNull(s);world=Objects.requireNonNull(w);fence=Objects.requireNonNull(f);this.code=Objects.requireNonNull(code);this.scope=Objects.requireNonNull(scope);this.profile=profile;this.host=Objects.requireNonNull(host);this.factionHost=Objects.requireNonNull(factionHost);this.receiptKey=receiptKey.clone();this.receiptPin=receiptPin;this.factionKey=factionKey.clone();this.factionPin=factionPin;this.xpReceiptKey=xpReceiptKey.clone();this.xpReceiptPin=xpReceiptPin;this.dropHost=Objects.requireNonNull(dropHost);this.dropReceipt=Objects.requireNonNull(dropReceipt);}
 private boolean key(byte[] k,String pin){try{return k.length==32&&!Arrays.equals(k,new byte[32])&&DungeonRewardCommitWire.sha(k).equals(pin);}catch(Exception denied){return false;}}
 @Override public CorrectedWoodlandRuntimeComposition.Prepared prepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedNativeOwnerFence f){
  if(retired||prepared!=null||s!=server||w!=world||f!=fence||!f.accepts(s,exact)||!scope.exact()||!scope.world().equals(exact.world())||!scope.deployment().equals(exact.deployment())||!scope.archive().equals(exact.geometry())||!scope.stage().equals(exact.stage())||!scope.packset().equals(exact.packset())||!code.matchesActualClassOrigin(getClass())||!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||!(pins.get("REWARDS") instanceof String sha)||!FiftyHuntXpNativeSave.descriptor(profile)||!key(receiptKey,receiptPin)||!key(factionKey,factionPin)||!key(xpReceiptKey,xpReceiptPin)||new HashSet<>(List.of(receiptPin,factionPin,xpReceiptPin)).size()!=3||!host.reviewReady(s,w,exact,scope)||!host.current(scope,w,w.method_8510())||!factionHost.reviewReady(scope,s,w)||!CorrectedDropHostTransport.validDescriptor(dropReceipt)||!dropHost.reviewReadyForComposition(s,w,exact))return null;
  prepared=new CorrectedWoodlandRuntimeComposition.Prepared(CorrectedWoodlandRuntimeComposition.Kind.REWARDS,exact,sha,new Object(),f);return prepared;
 }
 @Override public boolean attach(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token inactive,CorrectedWoodlandRuntimeComposition.Prepared own){if(retired||token!=null||s!=server||w!=world||inactive==null||inactive.active()||own!=prepared||!origins.qa.lifecycle.Stage33OwnerFreezeHooks.installedCorrectedExact(s,fence))return false;token=inactive;return true;}
 private boolean active(){return !retired&&token!=null&&token.current(server,fence.scope());}
 private boolean current(long t){return active()&&world.method_8510()==t&&host.current(scope,world,t);}
 private Work work(FiftyHuntXpPersistentProfile after){if(after==null)return null;var w=pending.get(after.owner());return w!=null&&w.request.after().equals(after)&&fence.stillFrozen(w.owner)?w:null;}
 private void activate(){
  if(armed)return;if(!current(world.method_8510())||server.method_3788()!=0)throw new IllegalStateException("corrected rewards exact zero-client activation required");
  try{save=FiftyHuntXpNativeSave.candidateOnly(true,new FiftyHuntXpNativeSave.NativeHost(){
   public boolean exactNativeVictoryAndFrozenProfile(class_3218 w,class_3222 p,FiftyHuntXpPersistentProfile before,FiftyHuntXpPersistentProfile after){var x=work(after);return w==world&&current(w.method_8510())&&x!=null&&x.request.actor()==p&&x.request.before()!=null&&x.request.before().mark().equals(before)&&!after.dungeonReward()&&!after.migration()&&host.exactRequest(x.request,w.method_8510())&&host.exactNativeVictoryAndFrozenProfile(w,p,before,after);}
   public boolean freshFirstServiceEnrollment(class_3218 w,class_3222 p,FiftyHuntXpPersistentProfile after){return false;}
   public boolean exactSelectedScopeCurrent(class_3218 w,class_3222 p,FiftyHuntXpPersistentProfile a){return w==world&&current(w.method_8510())&&a.selected()&&scope.fields().equals(DungeonRewardCommitWire.scope(a))&&work(a)!=null&&host.exactSelectedScopeCurrent(w,p,a);}
   public boolean exactDungeonRewardAndFrozenProfile(class_3218 w,class_3222 p,FiftyHuntXpPersistentProfile before,FiftyHuntXpPersistentProfile a){var x=work(a);return w==world&&current(w.method_8510())&&x!=null&&x.request.actor()==p&&x.request.before()!=null&&x.request.before().mark().equals(before)&&host.exactRequest(x.request,w.method_8510())&&host.exactDungeonRewardAndFrozenProfile(w,p,before,a);}
   public boolean exactDungeonRewardFirstServiceAndFrozenProfile(class_3218 w,class_3222 p,FiftyHuntXpNativeSave.FirstService first,FiftyHuntXpPersistentProfile a){var x=work(a);return w==world&&current(w.method_8510())&&x!=null&&x.request.actor()==p&&x.request.first()==first&&host.exactRequest(x.request,w.method_8510())&&host.exactDungeonRewardFirstServiceAndFrozenProfile(w,p,first,a);}
   public Path playerdata(class_3218 w){return w==world?host.playerdata(w):null;}
   public class_2487 exactNativeInventoryWitness(class_3218 w,class_3222 p){return w==world&&current(w.method_8510())?host.exactNativeInventoryWitness(w,p):null;}
   public boolean stillFrozen(FiftyHuntXpNativeSave.Ticket t){return !retired&&token.active()&&t!=null&&work(t.mark())!=null&&host.stillFrozen(t);}
  },profile);mirror=FiftyHuntXpScoreMirror.candidateOnly(true,(w,p,proof)->{var x=work(proof.mark());return w==world&&current(w.method_8510())&&x!=null&&x.request.actor()==p&&x.proof==proof&&host.exactMirror(x.request,proof,w.method_8510());},profile);if(!factionHost.arm(token))throw new IllegalStateException("actual native faction membership authority absent");faction=CorrectedFactionRewardLane.candidate(true,scope,world,factionHost,this::active,factionKey,factionPin);dropActive=dropHost.bind(true,dropReceipt,token);if(save==null||mirror==null||faction==null||dropActive==null)throw new IllegalStateException("actual native reward/faction lanes not armed");armed=true;
  }catch(Exception|LinkageError denied){retire();throw new IllegalStateException("corrected native reward arm failed",denied);}
 }
 private boolean request(Request q,long t){
  try{if(q==null||q.actor()==null||q.after()==null||q.nonce()==null||q.marker().length==0||q.marker().length>8192||!q.after().selected()||q.after().migration()||!q.after().valid()||!scope.fields().equals(DungeonRewardCommitWire.scope(q.after()))||!q.after().owner().equals(q.actor().method_5667())||q.actor().method_45163()==null||!q.after().session().equals(q.actor().method_45163().comp_1085())||(q.before()==null)==(q.first()==null)||q.first()!=null&&!q.after().dungeonReward()||!host.exactRequest(q,t))return false;
   var marker=q.first()!=null?DungeonRewardCommitWire.firstMarker(q.first(),q.after()):q.after().dungeonReward()?DungeonRewardCommitWire.marker(q.before().mark(),q.after(),q.before().playerFileSha()):SelectedHuntXpCommitWire.marker(q.before().mark(),q.after(),q.before().playerFileSha());return marker!=null&&Arrays.equals(q.marker(),DungeonRewardCommitWire.canonical(marker));
  }catch(Exception|LinkageError denied){return false;}
 }
 private void hold(Work w){if(w.failed)return;w.failed=true;fence.quarantine(w.owner);try{host.uncertain(w.request.after().owner(),w.request.nonce());}catch(RuntimeException|LinkageError denied){}}
 private long activeWork(){return pending.values().stream().filter(v->!v.failed).count();}
 private void start(Request q,long now){
  if(activeWork()>=8||consumed.size()>=100000||!request(q,now)||consumed.contains(q.nonce())||pending.containsKey(q.after().owner()))return;
  Work claimed=null;try{String intent=DungeonRewardCommitWire.sha(q.marker());var owner=fence.claim(q.actor(),q.after().dungeonReward()?"DUNGEON_REWARD":"XP",q.nonce(),intent);if(owner==null)return;var w=new Work(q,owner,now);claimed=w;consumed.add(q.nonce());pending.put(q.after().owner(),w);if(!host.claimed(q,owner,now)){hold(w);return;}
   FiftyHuntXpNativeSave.Ticket ticket;
   try{ticket=q.first()!=null?save.beginDungeonRewardFirstServiceSave(world,q.actor(),q.first(),q.after()):q.after().dungeonReward()?save.beginDungeonRewardSave(world,q.actor(),q.after()):save.beginNativeSave(world,q.actor(),q.after());}catch(Exception|LinkageError denied){hold(w);return;}
   if(ticket==null||!fence.stillFrozen(owner)){hold(w);return;}
   w.busy.set(true);try{worker.execute(()->{try{
    if(retired||!token.active()||!fence.stillFrozen(owner)){hold(w);return;}
    var proof=save.verifyOffThread(ticket);if(proof==null){hold(w);return;}
    if(!fence.stillFrozen(owner)||retired||!token.active()){hold(w);return;}w.proof=proof; // main thread independently reconciles absolute score values before either receipt
   }catch(Exception|LinkageError denied){hold(w);}finally{w.busy.set(false);}});}catch(RejectedExecutionException denied){w.busy.set(false);hold(w);}
  }catch(Exception|LinkageError denied){if(claimed!=null)hold(claimed);/* pre-claim refusal may safely retry; a claimed native token never retries */}
 }
 private void mirrorAndSeal(Work w,long tick){if(w.failed||w.proof==null||w.wire!=null||w.busy.get())return;try{
   var q=w.request;var m=mirror.nativeProof(world,q.actor(),w.proof);if(m==null||!fence.stillFrozen(w.owner)){hold(w);return;}
   var raw=q.first()!=null?DungeonRewardCommitWire.savedFirstService(q.first(),w.proof,q.marker(),q.nonce(),w.savedTick,receiptKey):q.after().dungeonReward()?DungeonRewardCommitWire.saved(q.before(),w.proof,q.marker(),q.nonce(),w.savedTick,receiptKey):SelectedHuntXpCommitWire.saved(q.before(),w.proof,m,q.marker(),q.nonce(),tick,xpReceiptKey);
   if(raw==null||!fence.stillFrozen(w.owner)){hold(w);return;}w.wire=raw;retry(w);
  }catch(Exception|LinkageError denied){hold(w);}}
 private void publish(Work w){if(w.wire==null||w.published||w.failed||retired||!token.active()||!fence.stillFrozen(w.owner))return;try{w.published=host.publishReceipt(w.wire.raw(),w.wire.mac());}catch(RuntimeException|LinkageError pendingReceipt){/* same raw may be retried, never native write */}}
 private void retry(Work w){if(w.failed||w.published||w.wire==null||!w.busy.compareAndSet(false,true))return;try{worker.execute(()->{try{publish(w);}finally{w.busy.set(false);}});}catch(RejectedExecutionException denied){w.busy.set(false);}}
 @Override public boolean activated(CorrectedWoodlandRuntimeComposition.Token a){return a==token&&active()&&armed&&save!=null&&mirror!=null&&faction!=null&&faction.ready()&&dropActive!=null&&dropActive.ready()&&!worker.isShutdown();}
 @Override public void tick(MinecraftServer s,CorrectedWoodlandRuntimeComposition.Token a){
  if(s!=server||a!=token||!active())throw new IllegalStateException("wrong corrected REWARDS composition");activate();if(!activated(a))throw new IllegalStateException("corrected reward authority lost");long t=world.method_8510();dropActive.tick(s);
  if(lastFaction==Long.MIN_VALUE||t-lastFaction>=4){faction.tick();lastFaction=t;}
  for(var w:List.copyOf(pending.values())){if(w.failed)continue;if(!fence.stillFrozen(w.owner)){hold(w);continue;}if(w.proof!=null&&w.wire==null){mirrorAndSeal(w,t);continue;}if(w.published&&w.wire!=null){var release=host.settled(w.request,w.wire.raw(),w.wire.mac(),t);if(release!=null&&fence.releaseExact(w.owner,release.raw(),release.seal())){pending.remove(w.request.after().owner(),w);host.released(w.request);}}else if(t%20==0)retry(w);}
  if(activeWork()<8){var q=host.next(scope,world,t,Set.copyOf(pending.keySet()));if(q!=null)start(q,t);}
 }
 @Override public void join(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token a){if(s!=server||!activated(a))throw new IllegalStateException("corrected reward lane unavailable");if(p!=null){faction.reconcile(p);dropActive.join(p);}}
 @Override public void leave(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token a){if(s==server&&p!=null){if(dropActive!=null)dropActive.leave(p);var w=pending.get(p.method_5667());if(w!=null)hold(w);}}
 @Override public void retire(){if(retired)return;retired=true;armed=false;for(var w:pending.values())hold(w);worker.shutdown();if(faction!=null)faction.retire();else factionHost.close();if(dropActive!=null)dropActive.retire();else dropHost.retireTransport();host.retireHost();}
}
