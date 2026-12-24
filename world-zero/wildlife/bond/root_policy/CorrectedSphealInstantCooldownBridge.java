package origins.partybond.root;
import java.util.*;
import java.util.concurrent.ArrayBlockingQueue;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.CorrectedFieldCombatHost;
import static origins.partybond.root.PrivateCombatInputScheduler.*;

/** Exact native accepted F025 command + saved worker grant. Unmounted until
 * the distinct typed route and real F025 field admission are independently
 * prepared. No generic grant, no synchronous world-thread persistence. */
final class CorrectedSphealInstantCooldownBridge {
 static final String EXACT="CORRECTED_SPHEAL_BREAKWATER";
 private static final int CAP=64;
 private static final class Pending{
  final MinecraftServer server;final class_3218 world;final class_3222 actor;
  final PrivateNativeCombatInputGate gate;final CorrectedCombatBondCompositionUnit.NativeCommand original;
  final Request request;final Scope scope;final long saved;final int tick;
  CorrectedSphealInstantCooldownLedger.Grant grant;boolean claimed,offered;
  Pending(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,CorrectedCombatBondCompositionUnit.NativeCommand o,Request r,Scope sc,int t){server=s;world=w;actor=p;gate=g;original=o;request=r;scope=sc;saved=w.method_8510();tick=t;}
 }
 static final class Permit{
  private final CorrectedSphealInstantCooldownBridge bridge;private final Pending pending;private final Cue cue;private final int tick;private boolean settled;
  private Permit(CorrectedSphealInstantCooldownBridge b,Pending p,Cue c,int t){bridge=b;pending=p;cue=c;tick=t;}
  Scope scope(){return pending.scope;}Object cue(){return cue;}class_3222 actor(){return pending.actor;}
  boolean current(int t){return !settled&&t==tick&&bridge.current(this,t);}
  boolean retainedSelection(int t){return settled&&bridge.selection(pending,t);}
  boolean settle(int t){return bridge.settle(this,t);}
 }
 private record Offered(Pending row,CorrectedSphealInstantCooldownLedger.Grant grant){}
 private record Completed(Pending row,boolean used,boolean uncertain,long saved){}
 private final Thread worker=Thread.currentThread(),game;
 private final CorrectedSphealInstantCooldownLedger ledger;
 private final Map<UUID,Pending> nativeRows=new HashMap<>();
 private final Map<Pending,CorrectedSphealInstantCooldownLedger.Grant> workerRows=new IdentityHashMap<>();
 private final ArrayBlockingQueue<Pending> requests=new ArrayBlockingQueue<>(CAP);
 private final ArrayBlockingQueue<Offered> replies=new ArrayBlockingQueue<>(CAP);
 private final ArrayBlockingQueue<Completed> complete=new ArrayBlockingQueue<>(CAP);
 private volatile boolean closed;private long lastSaved=-1;
 CorrectedSphealInstantCooldownBridge(Thread game,CorrectedSphealInstantCooldownLedger ledger){if(game==null||game==worker||ledger==null)throw new IllegalArgumentException("exact F025 worker/game custody");this.game=game;this.ledger=ledger;}
 private boolean game(){return !closed&&Thread.currentThread()==game;}
 private static boolean selected(PrivateNativeCombatInputGate gate,Scope scope,int t){
  var a=gate.selectedBond(t);var nativeType=a==null?null:a.nativeAffinity();return scope!=null&&a!=null&&a.role()==Role.GUARDIAN&&"F025".equals(a.family())&&"cobblemon:spheal".equals(a.species())&&nativeType!=null&&(nativeType.name().equals("ice")||nativeType.name().equals("water"))&&a.matches(scope,t);
 }
 private boolean exact(Pending p,int t,boolean preview){
  return selection(p,t)&&p.world.method_8510()>=p.saved&&p.world.method_8510()<=p.saved+CorrectedSphealInstantCooldownLedger.WINDOW&&(!preview||p.request.same(p.gate.previewBond(p.original,t)));
 }
 private boolean selection(Pending p,int t){
  if(!game()||p==null||!p.server.method_18854()||p.server.method_3780()!=t||p.world.method_8503()!=p.server||p.actor.method_37908()!=p.world||p.gate==null||!p.gate.boundTo(p.server,p.world,p.actor)||!p.scope.same(p.gate.selectedScopeRead(t))||!selected(p.gate,p.scope,t))return false;
  var room=CorrectedFieldCombatHost.room(p.server,p.actor,t);return room!=null&&room.collider()==p.scope.room();
 }
 boolean prepare(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,CorrectedCombatBondCompositionUnit.NativeCommand o,Request r,int t){
  if(!game()||s==null||w==null||p==null||g==null||o==null||r==null||!EXACT.equals(r.skill().name())||r.nativeAcceptedEvent()!=o||r.direction()!=Direction.NONE||o.actor()!=p||o.tick()!=t||o.saved()!=w.method_8510()||!o.action().equalsIgnoreCase(EXACT)||nativeRows.size()>=CAP||nativeRows.containsKey(r.id())||nativeRows.values().stream().anyMatch(x->x.actor==p))return false;
  Scope sc=g.selectedScopeRead(t);if(sc==null)return false;var x=new Pending(s,w,p,g,o,r,sc,t);
  if(!exact(x,t,true)||!requests.offer(x))return false;nativeRows.put(r.id(),x);return true;
 }
 boolean pump(long saved)throws Exception{
  if(closed||Thread.currentThread()!=worker||saved<0)return false;
  for(int i=0;i<CAP;i++){var p=requests.peek();if(p==null||p.saved>saved)break;p=requests.poll();if(p==null)break;var gr=ledger.reserve(p.request.id(),p.scope.account(),p.scope.specimen(),p.saved,saved);if(gr!=null)workerRows.put(p,gr);if(!replies.offer(new Offered(p,gr))){closed=true;return false;}}
  for(int i=0;i<CAP;i++){var p=complete.peek();if(p==null||p.saved>saved)break;p=complete.poll();if(p==null)break;var gr=workerRows.remove(p.row);if(gr!=null&&!p.uncertain&&!ledger.finish(gr,p.used,p.saved,saved)){closed=true;return false;}}
  return true;
 }
 boolean advance(class_3218 w,int t){
  if(!game()||w==null||!w.method_8503().method_18854()||w.method_8503().method_3780()!=t||w.method_8510()<lastSaved)return false;lastSaved=w.method_8510();
  for(int i=0;i<CAP;i++){var r=replies.poll();if(r==null)break;var p=r.row;if(nativeRows.get(p.request.id())==p&&!p.offered){p.grant=r.grant;p.offered=true;}}
  for(var p:new ArrayList<>(nativeRows.values()))if(!exact(p,t,false)||p.offered&&p.grant==null)abandon(p.request.id(),p.claimed);
  return !closed;
 }
 boolean waiting(Request r,int t){var p=r==null?null:nativeRows.get(r.id());return game()&&p!=null&&p.request.same(r)&&!p.offered&&exact(p,t,true);}
 boolean ready(Request r,int t){var p=r==null?null:nativeRows.get(r.id());return game()&&p!=null&&p.request.same(r)&&!p.claimed&&p.offered&&p.grant!=null&&exact(p,t,true)&&p.grant.id().equals(r.id())&&p.grant.owner().equals(p.scope.account())&&p.grant.specimen().equals(p.scope.specimen())&&p.grant.start()==p.saved&&lastSaved>=p.grant.start()&&lastSaved<=p.grant.due();}
 Permit claim(Cue cue,int t){
  if(!game()||cue==null||!EXACT.equals(cue.request().skill().name())||cue.start()!=t||cue.due()!=t)return null;var p=nativeRows.get(cue.request().id());
  if(p==null||p.claimed||!p.request.same(cue.request())||!p.scope.same(cue.scope())||p.grant==null||!exact(p,t,false)||lastSaved!=p.world.method_8510()||lastSaved<p.grant.start()||lastSaved>p.grant.due()||!p.gate.dispatchWitness(cue,cue.request().skill(),Phase.START,t))return null;
  p.claimed=true;return new Permit(this,p,cue,t);
 }
 private boolean current(Permit x,int t){var p=x.pending;return game()&&nativeRows.get(p.request.id())==p&&p.claimed&&p.grant!=null&&exact(p,t,false)&&p.gate.dispatchWitness(x.cue,x.cue.request().skill(),Phase.START,t);}
 boolean settle(Permit x,int t){if(x==null||!x.current(t))return false;var p=x.pending;if(!complete.offer(new Completed(p,true,false,lastSaved))){closed=true;return false;}x.settled=true;return nativeRows.remove(p.request.id(),p);}
 void abandon(UUID id,boolean uncertain){if(!game()||id==null)return;var p=nativeRows.remove(id);if(p!=null&&!complete.offer(new Completed(p,false,uncertain||p.claimed,Math.max(lastSaved,p.saved))))closed=true;}
 void retireActor(class_3222 p){if(game())for(var x:new ArrayList<>(nativeRows.values()))if(x.actor==p)abandon(x.request.id(),x.claimed);}
 void closeWorker(){if(Thread.currentThread()==worker){closed=true;ledger.close();}}
}
