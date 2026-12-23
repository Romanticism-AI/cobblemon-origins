package origins.huntxp;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;

/** Concrete corrected rewards/XP host: signed native profiles → actual
 * independent SQLite plan → shared reserved freeze → STARTED → a single
 * original native save and readback → independently durable release.
 * No synthetic actor, score grant, or unauthenticated input. */
final class CorrectedProgressionAdmission implements CorrectedRewardsCompositionUnit.Host{
 private static final class State{
  final CorrectedProgressionProfileSource.Snapshot before;final CorrectedRewardsCompositionUnit.Request request;final CorrectedProgressionMailbox.Control reservation;
  volatile CorrectedNativeOwnerFence.WriteToken token;boolean installed,started;volatile boolean held;long lastAck=-1;
  State(CorrectedProgressionProfileSource.Snapshot b,CorrectedRewardsCompositionUnit.Request q,CorrectedProgressionMailbox.Control r){before=b;request=q;reservation=r;}
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedOriginScope scope;private final CorrectedProgressionProfileSource profiles;private final CorrectedProgressionMailbox mailbox;private final Path playerdata;private final UUID boot;
 private final Map<UUID,ArrayDeque<CorrectedProgressionProfileSource.Snapshot>> snapshots=new HashMap<>();
 private final Map<UUID,State> byOwner=new ConcurrentHashMap<>();private final Map<UUID,CorrectedProgressionMailbox.Control> releases=new HashMap<>();private long lastObserve=-1;
 CorrectedProgressionAdmission(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness c,CorrectedOriginScope sc,UUID b,CorrectedProgressionProfileSource p,CorrectedProgressionMailbox m){
  server=Objects.requireNonNull(s);world=Objects.requireNonNull(w);fence=Objects.requireNonNull(f);code=Objects.requireNonNull(c);scope=Objects.requireNonNull(sc);boot=Objects.requireNonNull(b);profiles=Objects.requireNonNull(p);mailbox=Objects.requireNonNull(m);playerdata=s.method_27050(class_5218.field_24182).toAbsolutePath().normalize();
 }
 public boolean reviewReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedOriginScope sc){return s==server&&w==world&&scope.equals(sc)&&fence.accepts(s,exact)&&mailbox.exact(scope,boot)&&code.matchesActualClassOrigin(getClass())&&code.matchesActualClassOrigin(CorrectedProgressionMailbox.class)&&code.matchesActualClassOrigin(CorrectedProgressionWire.class);}
 public boolean current(CorrectedOriginScope sc,class_3218 w,long now){return w==world&&now==w.method_8510()&&server.method_18854()&&reviewReady(server,w,fence.scope(),sc);}
 private boolean actual(class_3222 p){return CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,p);}
 private void observe(long now){
  if(lastObserve==now||lastObserve!=-1&&now-lastObserve<5)return;lastObserve=now;
  var wanted=mailbox.demand(now);var current=new HashSet<UUID>();for(var p:world.method_18456()){
   if(current.size()>=50)break;if(!actual(p))continue;UUID id=p.method_5667();current.add(id);
   if(!wanted.contains(id)||fence.frozen(id)||byOwner.containsKey(id))continue;
   var b=profiles.observe(p);if(b==null)continue;var q=snapshots.computeIfAbsent(id,k->new ArrayDeque<>());q.removeIf(x->now-x.frame.observed()>40||x.actor!=p||x.session!=p.method_45163());if(q.size()>=9)q.removeFirst();if(mailbox.profile(b.frame))q.addLast(b);
  }
  snapshots.keySet().removeIf(id->!current.contains(id)&&!byOwner.containsKey(id));
 }
 private void pump(long now){
  observe(now);for(var row:mailbox.rows(now)){
   var p=row.permit();var plan=p.plan();UUID owner=plan.owner();var state=byOwner.get(owner);
   switch(p.phase()){
    case "RESERVED" -> {
      if(state==null){
       if(now>plan.expires()){
        var original=server.method_3760().method_14602(owner);
        if(actual(original)&&original.method_45163()!=null&&plan.session().equals(original.method_45163().comp_1085())&&!fence.frozen(owner))mailbox.acknowledge(row,now,true);
        continue;
       }
       var candidates=snapshots.get(owner);if(candidates==null||byOwner.size()>=50)continue;
       State chosen=null;for(var b:candidates){try{var a=CorrectedProgressionWire.successor(scope,b,plan,row.marker());if(a==null||!actual(b.actor)||b.actor.method_45163()!=b.session||now-b.frame.observed()>40||plan.observed()<b.frame.observed()||fence.frozen(owner))continue;var request=new CorrectedRewardsCompositionUnit.Request(b.actor,b.before,b.first,a,plan.nonce(),row.marker());chosen=new State(b,request,row);break;}catch(Exception|LinkageError denied){}}
       if(chosen==null)continue;byOwner.put(owner,chosen);state=chosen;
      }
      if(state.held||state.started||!state.reservation.permit().plan().equals(plan))continue;
      if(!state.installed&&now<=plan.expires()&&actual(state.before.actor)&&state.before.actor.method_45163()==state.before.session&&!fence.frozen(owner))state.installed=fence.installReserved(row.raw(),row.tag(),state.before.actor);
      if(now>plan.expires()){
       boolean noDispatch=state.installed?fence.expiredUnstartedExact(state.before.actor,plan):actual(state.before.actor)&&state.before.actor.method_45163()==state.before.session&&state.before.actor.field_13987==state.before.handler&&!fence.frozen(owner);
       if(state.lastAck!=now&&noDispatch&&mailbox.acknowledge(row,now,true))state.lastAck=now;
      }else if(state.installed&&state.lastAck!=now&&profiles.retainedBefore(state.before,plan,null)&&mailbox.acknowledge(row,now,false))state.lastAck=now;
    }
    case "STARTED" -> {
      if(state==null||!state.installed||state.held||state.started||!state.reservation.permit().plan().equals(plan)||!profiles.retainedBefore(state.before,plan,null))continue;
      if(fence.advance(row.raw(),row.tag())&&profiles.retainedBefore(state.before,plan,null))state.started=true;
    }
    case "SETTLED" -> {if(state!=null&&state.started&&state.token!=null&&state.reservation.permit().plan().equals(plan))releases.put(owner,row);}
    case "EXPIRED" -> {if(state!=null&&!state.started&&state.token==null&&state.reservation.permit().plan().equals(plan)&&(state.installed?fence.releasePlanExact(plan,"EXPIRED",row.raw(),row.tag()):!fence.frozen(owner))){byOwner.remove(owner,state);snapshots.remove(owner);}}
    default -> {}
   }
  }
 }
 /** Read-only eligibility. Offering a request is not the one-use native
  * write claim: a transient pre-claim refusal may be offered again. Once the
  * exact native token is retained or uncertainty is held, never re-offer. */
 static boolean offerable(boolean started,boolean held,Object claimed){return started&&!held&&claimed==null;}
 @Override public CorrectedRewardsCompositionUnit.Request next(CorrectedOriginScope sc,class_3218 w,long now,Set<UUID> excluded){
  if(!current(sc,w,now))return null;pump(now);
  for(var e:byOwner.entrySet()){var x=e.getValue();if(offerable(x.started,x.held,x.token)&&!excluded.contains(e.getKey())&&profiles.retainedBefore(x.before,x.reservation.permit().plan(),null))return x.request;}
  return null;
 }
 private State state(CorrectedRewardsCompositionUnit.Request q){if(q==null)return null;var x=byOwner.get(q.after().owner());return x!=null&&x.request==q&&!x.held&&x.started?x:null;}
 @Override public boolean exactRequest(CorrectedRewardsCompositionUnit.Request q,long now){var x=state(q);return x!=null&&actual(q.actor())&&world.method_8510()==now&&profiles.retainedBefore(x.before,x.reservation.permit().plan(),x.token);}
 @Override public boolean claimed(CorrectedRewardsCompositionUnit.Request q,CorrectedNativeOwnerFence.WriteToken t,long now){var x=state(q);if(x==null||x.token!=null||t==null||!t.plan().equals(x.reservation.permit().plan())||!fence.stillFrozen(t))return false;x.token=t;return exactRequest(q,now);}
 private State after(FiftyHuntXpPersistentProfile mark){var x=mark==null?null:byOwner.get(mark.owner());return x!=null&&!x.held&&x.request.after().equals(mark)&&x.token!=null&&fence.stillFrozen(x.token)?x:null;}
 @Override public boolean exactNativeVictoryAndFrozenProfile(class_3218 w,class_3222 p,FiftyHuntXpPersistentProfile b,FiftyHuntXpPersistentProfile a){var x=after(a);return w==world&&x!=null&&x.request.actor()==p&&x.request.before()!=null&&x.request.before().mark().equals(b)&&!a.dungeonReward()&&exactRequest(x.request,w.method_8510());}
 @Override public boolean exactDungeonRewardAndFrozenProfile(class_3218 w,class_3222 p,FiftyHuntXpPersistentProfile b,FiftyHuntXpPersistentProfile a){var x=after(a);return w==world&&x!=null&&a.dungeonReward()&&x.request.actor()==p&&x.request.before()!=null&&x.request.before().mark().equals(b)&&exactRequest(x.request,w.method_8510());}
 @Override public boolean exactDungeonRewardFirstServiceAndFrozenProfile(class_3218 w,class_3222 p,FiftyHuntXpNativeSave.FirstService b,FiftyHuntXpPersistentProfile a){var x=after(a);return w==world&&x!=null&&a.dungeonReward()&&x.request.actor()==p&&x.request.first()==b&&exactRequest(x.request,w.method_8510());}
 @Override public boolean exactSelectedScopeCurrent(class_3218 w,class_3222 p,FiftyHuntXpPersistentProfile a){var x=after(a);return w==world&&x!=null&&x.request.actor()==p&&exactRequest(x.request,w.method_8510());}
 @Override public boolean freshFirstServiceEnrollment(class_3218 w,class_3222 p,FiftyHuntXpPersistentProfile a){return false;}
 @Override public Path playerdata(class_3218 w){return w==world?playerdata:null;}
 @Override public class_2487 exactNativeInventoryWitness(class_3218 w,class_3222 p){var x=p==null?null:byOwner.get(p.method_5667());if(w!=world||x==null||x.token==null||!exactRequest(x.request,w.method_8510()))return null;var n=p.method_5647(new class_2487());return n.method_10573("Inventory",9)&&n.method_10573("SelectedItemSlot",3)?n:null;}
 @Override public boolean stillFrozen(FiftyHuntXpNativeSave.Ticket t){return t!=null&&after(t.mark())!=null;} // safe off-native thread: own immutable marker+common token only
 @Override public boolean exactMirror(CorrectedRewardsCompositionUnit.Request q,FiftyHuntXpNativeSave.DurableProof proof,long now){var x=state(q);return x!=null&&x.token!=null&&fence.stillFrozen(x.token)&&proof!=null&&proof.mark().equals(q.after())&&actual(q.actor())&&world.method_8510()==now;}
 @Override public boolean publishReceipt(byte[] raw,String tag){return mailbox.receipt(raw,tag);}
 @Override public CorrectedRewardsCompositionUnit.Release settled(CorrectedRewardsCompositionUnit.Request q,byte[] raw,String tag,long now){
  pump(now);var x=state(q);var row=releases.get(q.after().owner());if(x==null||row==null||x.token==null||!fence.stillFrozen(x.token))return null;
  try{var md=java.security.MessageDigest.getInstance("SHA-256");md.update(raw);md.update(tag.getBytes(java.nio.charset.StandardCharsets.US_ASCII));return HexFormat.of().formatHex(md.digest()).equals(row.permit().receipt())?new CorrectedRewardsCompositionUnit.Release(row.raw(),row.tag()):null;}catch(Exception denied){return null;}
 }
 @Override public void released(CorrectedRewardsCompositionUnit.Request q){if(q!=null){var id=q.after().owner();byOwner.remove(id);releases.remove(id);snapshots.remove(id);}}
 @Override public void uncertain(UUID owner,UUID nonce){var x=byOwner.get(owner);if(x!=null&&x.request.nonce().equals(nonce))x.held=true;}
 @Override public void retireHost(){mailbox.close();snapshots.clear();releases.clear();byOwner.clear();}
}
