package origins.partybond.root;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.util.*;
import java.util.concurrent.ArrayBlockingQueue;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.Full43RuntimeCodeWitness;
/** Concrete bounded bridge: worker writes durable charges and records immutable
 * receipts. Native input never opens a file. An independent reviewed original
 * field encounter reader is mandatory; current F041 field-v1 cannot supply F001. */
final class CorrectedSturdyChargeBridge implements NativeCorrectedSturdy.Authority{
 interface EncounterReader{
  NativeCorrectedSturdy.Encounter exact(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity attacker,int tick);
 }
 private static final int CAP=128;
 private final Thread game,worker=Thread.currentThread();private final CorrectedSturdyChargeLedger ledger;private final EncounterReader encounters;
 private final ArrayBlockingQueue<CorrectedSturdyChargeLedger.Grant> offered=new ArrayBlockingQueue<>(CAP);
 private final ArrayBlockingQueue<CorrectedSturdyChargeLedger.Receipt> receipts=new ArrayBlockingQueue<>(CAP);
 private final Map<UUID,CorrectedSturdyChargeLedger.Grant> active=new HashMap<>();
 private volatile boolean closed;
 CorrectedSturdyChargeBridge(Thread game,CorrectedSturdyChargeLedger ledger,EncounterReader encounters){
  if(game==null||game==worker||ledger==null||encounters==null)throw new IllegalArgumentException("F001 separate game/worker and encounter authority required");this.game=game;this.ledger=ledger;this.encounters=encounters;
 }
 boolean reviewed(Full43RuntimeCodeWitness.Witness code){return code!=null&&code.matchesActualClassOrigin(CorrectedSturdyChargeBridge.class)&&code.matchesActualClassOrigin(encounters.getClass());}
 void closeWorker(){if(Thread.currentThread()==worker){closed=true;ledger.close();}}
 /** Only the independent encounter worker can request a preauthorization.
  * Admission/target/selected root are rechecked in the original native event. */
 boolean prepare(UUID owner,UUID specimen,UUID encounter,long now,long expires)throws Exception{
  if(closed||Thread.currentThread()!=worker||offered.remainingCapacity()==0)return false;var g=ledger.reserve(owner,specimen,encounter,now,expires);if(g==null)return false;
  if(!offered.offer(g)){closed=true;return false;}return true;
 }
 boolean drain(long now)throws Exception{
  if(closed||Thread.currentThread()!=worker)return false;for(int i=0;i<CAP;i++){var receipt=receipts.poll();if(receipt==null)return true;if(!ledger.record(receipt,now)){closed=true;return false;}}return true;
 }
 boolean advance(long now){
  if(closed||Thread.currentThread()!=game||now<0)return false;
  for(int i=0;i<CAP;i++){var g=offered.poll();if(g==null)break;if(active.size()>=CAP||active.putIfAbsent(g.owner(),g)!=null){closed=true;return false;}}
  for(var e:new ArrayList<>(active.entrySet())){var g=e.getValue();if(now>=g.expires()){
    var r=g.expiredUnused(now);if(r==null||!receipts.offer(r)){closed=true;return false;}active.remove(e.getKey(),g);
  }}return true;
 }
 @Override public NativeCorrectedSturdy.Encounter current(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity attacker,int tick){
  if(closed||Thread.currentThread()!=game||s==null||w==null||actor==null||attacker==null||!s.method_18854()||s.method_3780()!=tick||w.method_8503()!=s||actor.method_37908()!=w||attacker.method_37908()!=w)return null;
  var a=encounters.exact(s,w,actor,attacker,tick);var b=encounters.exact(s,w,actor,attacker,tick);return a!=null&&a.valid()&&b!=null&&b.valid()&&a.id().equals(b.id())&&a.identity()==b.identity()?a:null;
 }
 @Override public Object claim(NativeCorrectedSturdy.Original a,long now){if(closed||Thread.currentThread()!=game||a==null)return null;var g=active.get(a.account());return g!=null&&g.claim(a,now)?g:null;}
 @Override public boolean retained(Object permit,NativeCorrectedSturdy.Original a,long now){return !closed&&Thread.currentThread()==game&&a!=null&&permit instanceof CorrectedSturdyChargeLedger.Grant g&&active.get(a.account())==g&&g.retained(a,now);}
 @Override public boolean settled(Object permit,NativeCorrectedSturdy.Original a,float result,float abs,long now){
  if(!retained(permit,a,now))return false;var g=(CorrectedSturdyChargeLedger.Grant)permit;var receipt=g.settled(a,result,abs,now);
  if(receipt==null||!receipts.offer(receipt)){closed=true;return false;}return active.remove(a.account(),g);
 }
 @Override public void uncertain(Object permit,NativeCorrectedSturdy.Original a){
  if(Thread.currentThread()==game&&a!=null&&permit instanceof CorrectedSturdyChargeLedger.Grant g&&active.remove(a.account(),g))closed=true; // no guessed refund or second hit
 }
}
