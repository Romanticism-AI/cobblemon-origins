package origins.partybond.root;
import java.util.*;
import java.util.concurrent.ArrayBlockingQueue;
import origins.nativeproof.Full43RuntimeCodeWitness;
import net.minecraft.class_3218;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
/** Concrete worker/game partition for original F007 movement. No native I/O
 * at cast time. Actual every-tick position/correction observations are required
 * throughout the windup; physical room source must independently approve it. */
final class CorrectedAbraTeleportBridge implements NativeCorrectedAbraTeleport.Authority{
 interface MovementSource{
  NativeLitwickWicklight.Room room(Scope exact,int tick);
  boolean allowed(NativeCorrectedAbraTeleport.Scope scope,NativeCorrectedAbraTeleport.Motion path,int tick);
 }
 private static final int CAP=64;
 private static final class Request{final NativeCorrectedAbraTeleport.Original action;int last;boolean unstable,claimed;CorrectedAbraTeleportLedger.Grant grant;Request(NativeCorrectedAbraTeleport.Original a){action=a;last=a.start();}}
 private record Offered(Request original,CorrectedAbraTeleportLedger.Grant grant){}
 private record Completed(Request original,boolean used,long observed,boolean uncertain){}
 private final Thread worker=Thread.currentThread(),game;private final CorrectedAbraTeleportLedger ledger;private final MovementSource movement;
 private final ArrayBlockingQueue<Request> requests=new ArrayBlockingQueue<>(CAP);private final ArrayBlockingQueue<Offered> offered=new ArrayBlockingQueue<>(CAP);private final ArrayBlockingQueue<Completed> completed=new ArrayBlockingQueue<>(CAP);
 private final Map<UUID,Request> nativeRows=new HashMap<>();private final Map<Request,CorrectedAbraTeleportLedger.Grant> workerRows=new IdentityHashMap<>();
 private volatile boolean closed;private long lastSaved=-1;
 CorrectedAbraTeleportBridge(Thread game,CorrectedAbraTeleportLedger ledger,MovementSource movement){if(game==null||game==worker||ledger==null||movement==null)throw new IllegalArgumentException("exact F007 bridge");this.game=game;this.ledger=ledger;this.movement=movement;}
 boolean reviewed(Full43RuntimeCodeWitness.Witness code){return code!=null&&code.matchesActualClassOrigin(getClass())&&code.matchesActualClassOrigin(movement.getClass());}
 boolean pump(long saved)throws Exception{
  if(closed||Thread.currentThread()!=worker||saved<0)return false;
  for(int i=0;i<CAP;i++){var next=requests.peek();if(next==null||next.action.savedStart()>saved)break;var r=requests.poll();if(r==null)break;var a=r.action;var g=ledger.reserve(a.id(),a.account(),a.specimen(),a.savedStart(),saved);if(g!=null)workerRows.put(r,g);if(!offered.offer(new Offered(r,g))){closed=true;return false;}}
  for(int i=0;i<CAP;i++){var next=completed.peek();if(next==null||next.observed>saved)break;var c=completed.poll();if(c==null)break;var g=workerRows.remove(c.original);if(g!=null&&!c.uncertain&&!ledger.finish(g,c.used,c.observed,saved)){closed=true;return false;}}
  return true;
 }
 boolean advance(class_3218 w,int t){if(closed||Thread.currentThread()!=game||w==null||!w.method_8503().method_18854()||w.method_8503().method_3780()!=t||w.method_8510()<lastSaved)return false;long saved=w.method_8510();lastSaved=saved;
  for(int i=0;i<CAP;i++){var o=offered.poll();if(o==null)break;var r=o.original;if(nativeRows.get(r.action.id())==r&&r.grant==null)r.grant=o.grant;}
  for(var r:new ArrayList<>(nativeRows.values())){
   if(t>r.action.due()){abandoned(r.action,r,r.claimed);continue;}
   if(t==r.last)continue;if(t!=r.last+1||!r.action.retainedWindup(t,saved))r.unstable=true;r.last=t;
  }return true;
 }
 @Override public NativeLitwickWicklight.Room room(Scope s,int t){return !closed&&Thread.currentThread()==game?s==null?null:movement.room(s,t):null;}
 @Override public boolean movementAllowed(NativeCorrectedAbraTeleport.Scope s,NativeCorrectedAbraTeleport.Motion m,int t){return !closed&&Thread.currentThread()==game&&s!=null&&m!=null&&movement.allowed(s,m,t);}
 @Override public Object prepare(NativeCorrectedAbraTeleport.Original a){
  if(closed||Thread.currentThread()!=game||a==null||nativeRows.size()>=CAP||!a.originalCurrent(a.start(),NativeCorrectedAbraTeleport.Step.AIM)||!a.retainedWindup(a.start(),a.savedStart())||nativeRows.values().stream().anyMatch(r->r.action.account().equals(a.account())))return null;
  var r=new Request(a);if(!requests.offer(r))return null;nativeRows.put(a.id(),r);return r;
 }
 @Override public boolean windupStable(NativeCorrectedAbraTeleport.Original a,int t){var r=a==null?null:nativeRows.get(a.id());return !closed&&Thread.currentThread()==game&&r!=null&&r.action==a&&!r.unstable&&r.last==t&&t==a.due()&&a.retainedWindup(t,lastSaved);}
 @Override public Object oneUsePermit(NativeCorrectedAbraTeleport.Original a,Object queued,int t){if(!windupStable(a,t)||!(queued instanceof Request r)||nativeRows.get(a.id())!=r||r.claimed||r.grant==null||!r.grant.id().equals(a.id())||!r.grant.owner().equals(a.account())||!r.grant.specimen().equals(a.specimen())||r.grant.start()!=a.savedStart()||r.grant.due()!=lastSaved)return null;r.claimed=true;return r.grant;}
 @Override public boolean retained(NativeCorrectedAbraTeleport.Original a,Object permit,int t){var r=a==null?null:nativeRows.get(a.id());return !closed&&Thread.currentThread()==game&&r!=null&&r.action==a&&r.claimed&&r.grant==permit&&t==a.due()&&a.originalCurrent(t,NativeCorrectedAbraTeleport.Step.FINISH);}
 @Override public boolean settle(NativeCorrectedAbraTeleport.Original a,Object permit,NativeTeleportReceipt.State before,NativeTeleportReceipt.State after,int t){if(!retained(a,permit,t)||!NativeTeleportReceipt.issued(before,after,a.motion().to()))return false;var r=nativeRows.get(a.id());if(!completed.offer(new Completed(r,true,lastSaved,false))){closed=true;return false;}return nativeRows.remove(a.id(),r);}
 @Override public void abandoned(NativeCorrectedAbraTeleport.Original a,Object queued,boolean uncertain){if(Thread.currentThread()!=game||a==null||!(queued instanceof Request r)||r.action!=a||!nativeRows.remove(a.id(),r))return;if(!completed.offer(new Completed(r,false,Math.max(a.savedStart(),lastSaved),uncertain||r.claimed)))closed=true;}
 void closeWorker(){if(Thread.currentThread()==worker){closed=true;ledger.close();}}
}
