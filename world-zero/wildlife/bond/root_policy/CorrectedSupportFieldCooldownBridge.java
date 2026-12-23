package origins.partybond.root;
import java.util.*;
import java.util.concurrent.ArrayBlockingQueue;
/** Exact root-specific cooldown worker; no native I/O or generic cooldown
 * grant. Unknown native write leaves the committed ARMED row held. */
final class CorrectedSupportFieldCooldownBridge{
 static final class Request{
  private final UUID id,owner,specimen;private final long saved;private CorrectedSupportFieldCooldownLedger.Grant grant;private boolean claimed;
  private Request(UUID id,UUID owner,UUID specimen,long saved){this.id=id;this.owner=owner;this.specimen=specimen;this.saved=saved;}
 }
 private record Offered(Request r,CorrectedSupportFieldCooldownLedger.Grant grant){}
 private record Done(Request r,boolean used,long saved,boolean uncertain){}
 private final Thread worker=Thread.currentThread(),game;private final CorrectedSupportFieldCooldownLedger ledger;private final NativeSupportFieldActionWitness.Ability ability;
 private final ArrayBlockingQueue<Request> requests=new ArrayBlockingQueue<>(64);private final ArrayBlockingQueue<Offered> offers=new ArrayBlockingQueue<>(64);private final ArrayBlockingQueue<Done> done=new ArrayBlockingQueue<>(64);
 private final Map<UUID,Request> active=new HashMap<>();private final Map<Request,CorrectedSupportFieldCooldownLedger.Grant> workerRows=new IdentityHashMap<>();private volatile boolean failed;private long last=-1;
 CorrectedSupportFieldCooldownBridge(Thread game,CorrectedSupportFieldCooldownLedger ledger,NativeSupportFieldActionWitness.Ability ability){if(game==null||game==worker||ledger==null||ability==null)throw new IllegalArgumentException("exact support cooldown bridge");this.game=game;this.ledger=ledger;this.ability=ability;}
 boolean pump(long saved)throws Exception{
  if(failed||Thread.currentThread()!=worker||saved<0)return false;
  for(int i=0;i<64;i++){var r=requests.peek();if(r==null||r.saved>saved)break;requests.poll();var g=ledger.reserve(r.id,r.owner,r.specimen,r.saved,saved);if(g!=null)workerRows.put(r,g);if(!offers.offer(new Offered(r,g))){failed=true;return false;}}
  for(int i=0;i<64;i++){var d=done.peek();if(d==null||d.saved>saved)break;done.poll();var g=workerRows.remove(d.r);if(g!=null&&!d.uncertain&&!ledger.finish(g,d.used,d.saved,saved)){failed=true;return false;}}return true;
 }
 boolean advance(long saved){
  if(failed||Thread.currentThread()!=game||saved<last)return false;last=saved;
  for(int i=0;i<64;i++){var o=offers.poll();if(o==null)break;var r=o.r;if(active.get(r.owner)==r&&r.grant==null)r.grant=o.grant;}
  for(var r:new ArrayList<>(active.values()))if(saved>r.saved+ability.cast)cancel(r,r.claimed);return !failed;
 }
 Request reserve(UUID id,UUID owner,UUID specimen,long saved){
  if(failed||Thread.currentThread()!=game||saved!=last||id==null||owner==null||specimen==null||active.size()>=64||active.containsKey(owner))return null;
  var r=new Request(id,owner,specimen,saved);if(!requests.offer(r))return null;active.put(owner,r);return r;
 }
 boolean ready(Request r,long now){return !failed&&Thread.currentThread()==game&&r!=null&&active.get(r.owner)==r&&!r.claimed&&r.grant!=null&&now==last&&r.grant.due()==now&&r.grant.id().equals(r.id)&&r.grant.owner().equals(r.owner)&&r.grant.specimen().equals(r.specimen);}
 boolean claim(Request r,long now){if(!ready(r,now))return false;r.claimed=true;return true;}
 boolean retained(Request r,long now){return !failed&&Thread.currentThread()==game&&r!=null&&active.get(r.owner)==r&&r.claimed&&r.grant!=null&&r.grant.due()==now&&now==last;}
 boolean finish(Request r,long now){if(!retained(r,now)||!done.offer(new Done(r,true,now,false))){failed=true;return false;}return active.remove(r.owner,r);}
 void cancel(Request r,boolean uncertain){if(Thread.currentThread()!=game||r==null||!active.remove(r.owner,r))return;if(!done.offer(new Done(r,false,Math.max(last,r.saved),uncertain||r.claimed)))failed=true;}
 void closeWorker(){if(Thread.currentThread()==worker){failed=true;ledger.close();}}
}
