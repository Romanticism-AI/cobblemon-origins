package origins.partybond.root;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
/** OFF controlled hostile vacant native target field; not vanilla AI replacement or Cobblemon battle challenge. */
final class NativeStage33GuardianFocus{
 record Seat(class_3222 actor,Object session,Object life,Object profile,Object room,PokemonEntity target,UUID entity,UUID pokemon,Object managedOriginal,Object shieldProof){
    boolean valid(){return actor!=null&&session!=null&&life!=null&&profile!=null&&room!=null&&target!=null&&entity!=null&&pokemon!=null&&managedOriginal!=null&&shieldProof!=null;}}
 record Lease(Seat seat,Object operation,int until){}
 interface Authority{boolean vacant(MinecraftServer s,class_3218 w,Seat seat,int t);boolean current(MinecraftServer s,class_3218 w,Seat seat,Object operation,int t);boolean owns(MinecraftServer s,class_3218 w,Seat seat,Object operation,int t);boolean settled(MinecraftServer s,class_3218 w,Lease lease,int t);}
 private final MinecraftServer server;private final class_3218 world;private final Authority authority;private final Map<UUID,Lease> active=new HashMap<>();private boolean closed,busy;private int last=-1;
 NativeStage33GuardianFocus(boolean on,MinecraftServer s,class_3218 w,Authority a){if(on&&(s==null||w==null||a==null||!s.method_18854()||w.method_8503()!=s))throw new IllegalArgumentException("missing exact managed focus");server=s;world=w;authority=a;closed=!on;}
 private boolean live(int t){return !closed&&server!=null&&server.method_18854()&&server.method_3780()==t&&t>=0&&t<=Integer.MAX_VALUE-40;}
 private boolean exact(Seat s){if(s==null||!s.valid())return false;var e=s.target;var p=e.getPokemon();return e.method_37908()==world&&e.method_5805()&&!e.method_31481()&&world.method_14190(s.entity)==e&&e.method_5667().equals(s.entity)&&e.getBattleId()==null&&!e.isBattling()&&!e.isBattleClone()&&p!=null&&p.getUuid().equals(s.pokemon)&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
 private boolean shield(Seat s){return s.shieldProof instanceof NativeStage33GuardianAction.ShieldCustody c&&c.nativeCurrent(s.actor);}
 private void release(Lease l,int t){var k=l.seat;if(exact(k)&&k.target.method_5968()==k.actor&&authority.owns(server,world,k,l.operation,t)){k.target.method_5980(null);if(k.target.method_5968()!=null)closed=true;}}
 boolean advance(int t){if(!live(t)||busy)return false;busy=true;try{boolean gap=last>=0&&(t<last||t>last+1);last=t;for(var iter=active.values().iterator();iter.hasNext();){var l=iter.next();var s=l.seat;if(gap||t>=l.until||!exact(s)||!shield(s)||s.target.method_5968()!=s.actor||!authority.current(server,world,s,l.operation,t)){release(l,t);iter.remove();}}
    return !closed;}catch(RuntimeException|LinkageError ex){closed=true;return false;}finally{busy=false;}}
 boolean canAcquire(Seat s,int t){return advance(t)&&exact(s)&&shield(s)&&s.target.method_5968()==null&&!active.containsKey(s.entity)&&active.size()<64&&authority.vacant(server,world,s,t);}
 Lease acquire(Seat s,Object operation,int extra,int t){if(extra!=0&&extra!=8||operation==null||!canAcquire(s,t)||!authority.current(server,world,s,operation,t))return null;busy=true;
  try{var l=new Lease(s,operation,t+32+extra);s.target.method_5980(s.actor);if(s.target.method_5968()!=s.actor||!authority.current(server,world,s,operation,t)||!authority.settled(server,world,l,t)){release(l,t);return null;}active.put(s.entity,l);return l;}
  catch(RuntimeException|LinkageError ex){closed=true;return null;}finally{busy=false;}}
 void retireOwner(class_3222 actor,Object session,int t){if(server!=null&&server.method_18854())for(var i=active.values().iterator();i.hasNext();){var l=i.next();if(l.seat.actor==actor&&l.seat.session==session){release(l,t);i.remove();}}}
}
