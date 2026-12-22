package origins.partybond.root;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
/** OFF exact managed hostile ability scheduler. Fence Flare cannot cancel vanilla/Cobblemon battles or attack AI.
 * Proposed literal seven-tick opportunity: current initial preparation or next interruptible managed cast beginning within seven ticks. */
final class NativeFenceInterruptBank{
 record Target(PokemonEntity original,UUID entity,UUID pokemon,Object room){
  boolean same(Target a){return a!=null&&original!=null&&original==a.original&&entity!=null&&entity.equals(a.entity)&&pokemon!=null&&pokemon.equals(a.pokemon)&&room!=null&&room==a.room;}}
 record Origin(NativeSouthernDirect.Scope scope,class_3222 donor,Target target,Object cue,int hitTick){
  boolean valid(){return scope!=null&&scope.valid()&&scope.family()==NativeSouthernDirect.Family.HOUNDOUR&&donor!=null&&target!=null&&target.room==scope.room().generation()&&cue!=null;}}
 record Cast(UUID id,Object acceptedEvent,Target target,int start,int due,boolean interruptible,boolean ordinaryManaged,boolean scripted){
  boolean same(Cast a){return a!=null&&id!=null&&!id.equals(new UUID(0,0))&&id.equals(a.id)&&acceptedEvent!=null&&acceptedEvent==a.acceptedEvent&&target!=null&&target.same(a.target)&&start==a.start&&due==a.due&&interruptible==a.interruptible&&ordinaryManaged&&a.ordinaryManaged&&scripted==a.scripted;}}
 enum State{OFF,REFUSED,ARMED,SCHEDULED,INTERRUPTED,DUE}
 private record Pending(Cast cast,boolean cancelled){}
 interface Authority{boolean exactTarget(MinecraftServer s,class_3218 w,Target target,int t);boolean exactOrigin(MinecraftServer s,class_3218 w,Origin o,int t);boolean exactManagedCast(MinecraftServer s,class_3218 w,Cast cast,int t,boolean delivery);boolean exclusiveScheduler(MinecraftServer s,class_3218 w,int t);}
 private final MinecraftServer server;private final class_3218 world;private final Authority authority;
 private final Map<UUID,Origin> armed=new HashMap<>();private final Map<UUID,Pending> pending=new HashMap<>();private final Set<UUID> ids=new HashSet<>();private final Set<Object> events=Collections.newSetFromMap(new IdentityHashMap<>());private boolean closed,busy;private int last=-1;
 NativeFenceInterruptBank(boolean on,MinecraftServer s,class_3218 w,Authority a){if(on&&(s==null||w==null||a==null||!s.method_18854()||w.method_8503()!=s))throw new IllegalArgumentException("missing exact managed hostile scheduler");server=s;world=w;authority=a;closed=!on;}
 boolean bound(MinecraftServer s,class_3218 w){return !closed&&server==s&&world==w&&s!=null&&s.method_18854();}
 private boolean live(int t){return bound(server,world)&&server.method_3780()==t&&t>=0&&t<=Integer.MAX_VALUE-400&&authority.exclusiveScheduler(server,world,t);}
 static boolean eligible(int hit,int start,int due,int t,boolean interruptible,boolean scripted){return interruptible&&!scripted&&hit>=0&&start>=0&&due>t&&hit<=t&&t-hit<7&&start<=t&&t-start<7;}
 private boolean exact(Target k,int t){if(k==null||!k.same(k))return false;var e=k.original;var p=e.getPokemon();return e.method_37908()==world&&e.method_5805()&&!e.method_31481()&&world.method_14190(k.entity)==e&&e.method_5667().equals(k.entity)&&e.getBattleId()==null&&!e.isBattling()&&!e.isBattleClone()&&p!=null&&p.getUuid().equals(k.pokemon)&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0&&authority.exactTarget(server,world,k,t);}
 boolean advance(int t){if(!live(t)||busy)return false;if(last>=0&&(t<last||t>last+1)){close();return false;}busy=true;try{last=t;armed.values().removeIf(o->t-o.hitTick>=7||!exact(o.target,t)||!authority.exactOrigin(server,world,o,t));pending.values().removeIf(p->t>p.cast.due||!exact(p.cast.target,t));return true;}catch(RuntimeException|LinkageError ex){close();return false;}finally{busy=false;}}
 boolean canArm(Origin o,int t){return o!=null&&o.valid()&&o.hitTick==t&&advance(t)&&exact(o.target,t)&&authority.exactOrigin(server,world,o,t)&&(armed.containsKey(o.target.entity)||armed.size()<128);}
 State arm(Origin o,NativeHoundourPen.FenceHit proof,int t){
  if(proof==null||!proof.exact(server,world,o,t)||!canArm(o,t))return State.REFUSED;var k=o.target.entity;var p=pending.get(k);
  if(p!=null&&!p.cancelled&&eligible(t,p.cast.start,p.cast.due,t,p.cast.interruptible,p.cast.scripted)&&o.target.same(p.cast.target)&&authority.exactManagedCast(server,world,p.cast,t,false)){
      pending.put(k,new Pending(p.cast,true));armed.remove(k);return State.INTERRUPTED;}
  if(!armed.containsKey(k))armed.put(k,o);return State.ARMED;}
 State admit(Cast a,int t){
  if(!advance(t)||a==null||!a.same(a)||a.start!=t||a.due<=t||a.due>t+400||!exact(a.target,t)||!authority.exactManagedCast(server,world,a,t,false)||pending.containsKey(a.target.entity)||pending.size()>=128||ids.size()>=65536||events.size()>=65536||!ids.add(a.id)||!events.add(a.acceptedEvent))return State.REFUSED;
  var o=armed.get(a.target.entity);boolean cancel=o!=null&&o.target.same(a.target)&&eligible(o.hitTick,a.start,a.due,t,a.interruptible,a.scripted)&&authority.exactOrigin(server,world,o,t);
  if(cancel)armed.remove(a.target.entity);pending.put(a.target.entity,new Pending(a,cancel));return cancel?State.INTERRUPTED:State.SCHEDULED;}
 State claimDue(Cast a,int t){
  if(!advance(t)||a==null||!a.same(a)||a.due!=t)return State.REFUSED;var p=pending.get(a.target.entity);
  if(p==null||!p.cast.same(a)||!exact(a.target,t)||!authority.exactManagedCast(server,world,a,t,true))return State.REFUSED;
  pending.remove(a.target.entity);return p.cancelled?State.INTERRUPTED:State.DUE; // one original native action only, no replacement
 }
 void retireDonor(class_3222 p,Object session){if(bound(server,world))armed.values().removeIf(o->o.donor==p&&o.scope.session()==session);}
 void close(){closed=true;armed.clear();pending.clear();}
}
