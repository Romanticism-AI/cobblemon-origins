package origins.partybond.root;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
/** OFF strongest one-hit outgoing ordinary PvE basic weakness; no status substitution, buffs or boss writes. */
final class NativeSouthernWeakenBank{
 enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
 enum Source{F082_SAND,F086_CONFUSE}
 record Seat(NativeSouthernDirect.Scope scope,class_3222 donor,PokemonEntity target,UUID entity,UUID pokemon,Kind kind,Source source){
  boolean valid(){return scope!=null&&scope.valid()&&donor!=null&&target!=null&&entity!=null&&pokemon!=null&&!entity.equals(new UUID(0,0))&&!pokemon.equals(new UUID(0,0))&&pct(source,kind)>0&&(source==Source.F082_SAND?scope.family()==NativeSouthernDirect.Family.SANDILE:scope.family()==NativeSouthernDirect.Family.VULPIX);}
 }
 record Head(Seat seat,Object cue,int percent,int expires){}
 record Attack(UUID id,Object operation,PokemonEntity attacker,class_3222 victim,class_1282 source,int tick,boolean ordinaryBasic,boolean complete,boolean scripted){
  boolean same(Attack a){return a!=null&&id!=null&&!id.equals(new UUID(0,0))&&id.equals(a.id)&&operation!=null&&operation==a.operation&&attacker==a.attacker&&victim==a.victim&&source==a.source&&tick==a.tick&&ordinaryBasic&&a.ordinaryBasic&&complete&&a.complete&&!scripted&&!a.scripted;}
 }
 record Debit(Head head,Attack attack,float stock,float remainder){}
 interface Authority{boolean exact(MinecraftServer s,class_3218 w,Seat seat,int t);boolean exclusive(Head head,Attack attack,int t);boolean mounted(MinecraftServer s,class_3218 w,int t);}
 enum Result{OFF,REFUSED,APPLIED,KEPT}
 private final MinecraftServer server;private final class_3218 world;private final Authority authority;
 private final Map<UUID,Head> heads=new HashMap<>();private final Map<UUID,Debit> pending=new HashMap<>();private final Set<UUID> ids=new HashSet<>();private final Set<Object> ops=Collections.newSetFromMap(new IdentityHashMap<>());private boolean busy,closed;private int last=-1;
 NativeSouthernWeakenBank(boolean on,MinecraftServer s,class_3218 w,Authority a){if(on&&(s==null||w==null||a==null||!s.method_18854()||w.method_8503()!=s))throw new IllegalArgumentException("missing exact outgoing weakness coordinator");server=s;world=w;authority=a;closed=!on;}
 static int pct(Source s,Kind k){return s==null||k==null?0:k==Kind.NORMAL?s==Source.F082_SAND?15:20:k==Kind.ELITE?s==Source.F082_SAND?7:10:0;}
 static float reduce(float stock,int p){if(!Float.isFinite(stock)||stock<=0||p!=7&&p!=10&&p!=15&&p!=20)return stock;double exact=(double)stock*(100-p)/100;float r=(float)exact;if(r<exact)r=Math.nextUp(r);return r;}
 boolean bound(MinecraftServer s,class_3218 w){return !closed&&server==s&&world==w&&s!=null&&s.method_18854();}
 private boolean live(int t){return bound(server,world)&&server.method_3780()==t&&t>=0&&t<=Integer.MAX_VALUE-60&&authority.mounted(server,world,t);}
 private boolean exact(Seat s,int t){if(s==null||!s.valid()||s.donor.method_37908()!=world||!s.donor.method_5805()||s.donor.field_13987==null||s.donor.field_13987.method_32311()!=s.donor||server.method_3760().method_14602(s.donor.method_5667())!=s.donor)return false;
  var e=s.target;var p=e.getPokemon();return e.method_37908()==world&&e.method_5805()&&!e.method_31481()&&world.method_14190(s.entity)==e&&e.method_5667().equals(s.entity)&&e.getBattleId()==null&&!e.isBattling()&&!e.isBattleClone()&&p!=null&&p.getUuid().equals(s.pokemon)&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0&&authority.exact(server,world,s,t);}
 boolean advance(int t){if(!live(t)||busy)return false;if(last>=0&&(t<last||t>last+1)||pending.values().stream().anyMatch(d->d.attack.tick<t)){close();return false;}busy=true;
  try{last=t;heads.values().removeIf(h->t>=h.expires||!exact(h.seat,t));return true;}catch(RuntimeException|LinkageError ex){close();return false;}finally{busy=false;}}
 boolean canInstall(Seat s,int t){if(!advance(t)||!exact(s,t)||pending.containsKey(s.entity))return false;var h=heads.get(s.entity);return h==null?heads.size()<128:h.seat.target==s.target&&h.seat.pokemon.equals(s.pokemon);}
 Result install(Seat s,Object cue,int t){if(cue==null||!canInstall(s,t))return Result.REFUSED;var h=heads.get(s.entity);int p=pct(s.source,s.kind);if(h!=null&&h.percent>=p)return Result.KEPT;heads.put(s.entity,new Head(s,cue,p,t+60));return Result.APPLIED;}
 Head head(PokemonEntity e,int t){if(e==null||!advance(t))return null;var h=heads.get(e.method_5667());return h!=null&&h.seat.target==e?h:null;}
 Debit debit(Attack a,float stock,int t){if(a==null||!a.same(a)||a.tick!=t||a.attacker==null||!Float.isFinite(stock)||stock<=0||!advance(t))return null;var h=heads.get(a.attacker.method_5667());if(h==null||h.seat.target!=a.attacker||pending.containsKey(h.seat.entity)||ids.size()>=65536||ops.size()>=65536||ids.contains(a.id)||ops.contains(a.operation)||!authority.exclusive(h,a,t))return null;
  float rest=reduce(stock,h.percent);if(rest>=stock)return null;var d=new Debit(h,a,stock,rest);pending.put(h.seat.entity,d);ids.add(a.id);ops.add(a.operation);return d;}
 boolean finish(Debit d,Attack a,int t){if(!live(t)||d==null||!d.attack.same(a)||pending.get(d.head.seat.entity)!=d||heads.get(d.head.seat.entity)!=d.head||!authority.exclusive(d.head,a,t)){if(d!=null)uncertain(d);return false;}pending.remove(d.head.seat.entity);heads.remove(d.head.seat.entity);return true;}
 void uncertain(Debit d){if(d!=null&&pending.get(d.head.seat.entity)==d){pending.remove(d.head.seat.entity);heads.remove(d.head.seat.entity);}}
 void retireDonor(class_3222 donor,Object session){if(bound(server,world)){heads.values().removeIf(h->h.seat.donor==donor&&h.seat.scope.session()==session);pending.values().removeIf(d->d.head.seat.donor==donor&&d.head.seat.scope.session()==session);}}
 void close(){closed=true;heads.clear();pending.clear();}
}
