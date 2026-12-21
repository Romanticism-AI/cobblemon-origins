package origins.nativeproof;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.battles.BattleRegistry;
import java.lang.reflect.Field;
import java.security.*;
import java.util.*;
import javax.crypto.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.PlayerLookup;
/** Explicit stage33 native stock temperament controller. No autonomous hunt
 * activation, grief, teleport, target setter, projectile or capture mutation.
 * Passive cue; skittish one bounded dry step; defensive self shell only after
 * two real nonlethal direct hits; aggressive warned contact 1 HP nonlethal. */
public final class FiftyTemperamentHost implements AutoCloseable{
 static final String DOMAIN="ORIGINS-FIFTY-STAGE33-TEMPERAMENT-V1";
 static final int AGGRESSIVE_WARNING_TICKS=20,AGGRESSIVE_COOLDOWN=120,DEFENSIVE_WINDOW=40,DEFENSIVE_COOLDOWN=120;
 static boolean warnedFor(long t,long warning,long previous){return warning>=0&&t>=warning&&t-warning>=AGGRESSIVE_WARNING_TICKS&&t-previous==1;}
 private enum Hooks{NEW,INSTALLED,POISONED}private static Hooks hooks=Hooks.NEW;
 private static final IdentityHashMap<MinecraftServer,FiftyTemperamentHost> ACTIVE=new IdentityHashMap<>();
 public record Lease(FiftyRegionalAdmission.Scope scope,String slot,long generation,UUID entity,UUID pokemon,UUID actor,UUID session,
                     String temperament,long issued,long expires,String regionalProof,String boundSerial){
   Map<String,Object> fields(){return Map.ofEntries(Map.entry("scope",scope.fields()),Map.entry("source",FiftyTemperamentPolicy.SOURCE),Map.entry("slot",slot),Map.entry("generation",generation),Map.entry("entity",FiftyRegionalAdmission.hex(entity)),Map.entry("pokemon",FiftyRegionalAdmission.hex(pokemon)),Map.entry("actor",FiftyRegionalAdmission.hex(actor)),Map.entry("session",FiftyRegionalAdmission.hex(session)),Map.entry("temperament",temperament),Map.entry("issued",issued),Map.entry("expires",expires),Map.entry("regionalProof",regionalProof),Map.entry("boundSerial",boundSerial));}
 }
 public interface Host{
   default FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return null;}
   default FiftyRegionalAdmission.StageReview currentStageReview(MinecraftServer s,class_3218 w,long t){return null;}
   default byte[] stageReviewTag(FiftyRegionalAdmission.StageReview r){return null;}
   default Lease currentLease(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity target,long t){return null;}
   default byte[] leaseTag(Lease l){return null;}
   /** Separately reviewed no legacy/capture/other behavior claim and eligible current regional actor. */
   default boolean exclusiveBehaviour(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity p,Lease l,long t){return false;}
 }
 private record Contact(class_1282 source,float hp,long tick){}
 private static final class Active{
   final Lease lease;final class_3222 actor;final class_7822 session;final class_2535 channel;final PokemonEntity target;final Pokemon pokemon;final FiftyStage33Roster.Site site;final FiftyTemperamentPolicy.Kind kind;
   long warning=-1,last=-1,cooldown=-1,flightStart=-1;int hits;boolean writing;Contact before;class_11 path;
   Active(Lease l,class_3222 a,class_7822 ss,class_2535 c,PokemonEntity e,FiftyStage33Roster.Site h,FiftyTemperamentPolicy.Kind k){lease=l;actor=a;session=ss;channel=c;target=e;pokemon=e.getPokemon();site=h;kind=k;}
 }
 private final MinecraftServer server;private final class_3218 world;private final Host host;private final FiftyRegionalAdmission.Scope scope;private final SecretKey stageKey,behaviorKey;private final FiftyStage33NativeInventory.Witness files;private final Field connection;
 private final Map<String,Active> active=new LinkedHashMap<>();private final Map<String,Long> spent=new HashMap<>();private boolean closed,reading;
 private FiftyTemperamentHost(MinecraftServer s,class_3218 w,Host h,FiftyRegionalAdmission.Scope scope,SecretKey stage,SecretKey behavior,FiftyStage33NativeInventory.Witness files,Field f){server=s;world=w;host=h;this.scope=scope;stageKey=stage;behaviorKey=behavior;this.files=files;connection=f;}
 private static synchronized FiftyTemperamentHost instance(MinecraftServer s){return ACTIVE.get(s);}
 public static synchronized FiftyTemperamentHost arm(boolean requested,MinecraftServer s,class_3218 w,Host h,SecretKey stage,SecretKey behavior,FiftyStage33NativeInventory.Witness files){
   if(!requested||h==null||stage==null||behavior==null||stage.getEncoded()==null||behavior.getEncoded()==null||Arrays.equals(stage.getEncoded(),behavior.getEncoded())||files==null||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||ACTIVE.containsKey(s)||hooks==Hooks.POISONED)return null;
   try{var scope=h.independentlyReviewedScope(s,w);if(scope==null||!scope.exact())return null;
     var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
     var x=new FiftyTemperamentHost(s,w,h,scope,stage,behavior,files,f);if(!x.stage(w.method_8510()))return null;
     if(hooks==Hooks.NEW){hooks=Hooks.POISONED;
       ServerLivingEntityEvents.ALLOW_DAMAGE.register((v,d,amount)->{if(v.method_37908() instanceof class_3218 world){var a=instance(world.method_8503());if(a!=null)a.before(v,d,amount);}return true;});
       ServerLivingEntityEvents.AFTER_DAMAGE.register((v,d,base,dealt,blocked)->{if(v.method_37908() instanceof class_3218 world){var a=instance(world.method_8503());if(a!=null)a.after(v,d,base,dealt,blocked);}});
       ServerTickEvents.START_WORLD_TICK.register(w0->{var a=instance(w0.method_8503());if(a!=null&&a.world==w0)a.beforeMovement();});
       ServerTickEvents.END_WORLD_TICK.register(w0->{var a=instance(w0.method_8503());if(a!=null&&a.world==w0)a.tick();});
       ServerLifecycleEvents.SERVER_STOPPING.register(s0->{var a=instance(s0);if(a!=null)a.close();});hooks=Hooks.INSTALLED;}
     ACTIVE.put(s,x);return x;
   }catch(Exception|LinkageError denied){return null;}
 }
 static boolean validLease(Lease l,FiftyRegionalAdmission.Scope s,FiftyStage33Roster.Site site,FiftyTemperamentPolicy.Kind k,long t){
   return l!=null&&s!=null&&s.exact()&&s.equals(l.scope())&&site!=null&&k!=null&&site.slot().equals(l.slot())&&k.name().equalsIgnoreCase(l.temperament())&&l.generation()>0
     &&FiftyRegionalAdmission.real(l.entity())&&FiftyRegionalAdmission.real(l.pokemon())&&FiftyRegionalAdmission.real(l.actor())&&FiftyRegionalAdmission.real(l.session())
     &&new HashSet<>(List.of(l.entity(),l.pokemon(),l.actor(),l.session())).size()==4&&l.issued()>=0&&l.issued()<=t&&l.expires()>t&&l.expires()-l.issued()<=240
     &&FiftyRegionalAdmission.digest(l.regionalProof())&&FiftyRegionalAdmission.digest(l.boundSerial());
 }
 private boolean stage(long t){try{var r=host.currentStageReview(server,world,t);return !closed&&FiftyRegionalAdmission.runtime(server,world)&&scope.equals(host.independentlyReviewedScope(server,world))&&r!=null&&FiftyRegionalAdmission.trustedStage(server,world,scope,r,host.stageReviewTag(r),stageKey,files,t)&&r.equals(host.currentStageReview(server,world,t));}catch(Exception|LinkageError e){return false;}}
 private boolean seal(Lease l){try{var m=Mac.getInstance("HmacSHA256");if(behaviorKey.getEncoded().length!=32)return false;m.init(behaviorKey);var tag=host.leaseTag(l);return tag!=null&&MessageDigest.isEqual(m.doFinal(FiftyRegionalAdmission.canonical(List.of(DOMAIN,l.fields()))),tag);}catch(Exception e){return false;}}
 public boolean admit(class_3222 actor,PokemonEntity target){
   if(closed||reading||actor==null||target==null||!server.method_18854()||active.size()>=50)return false;
   reading=true;
   try{long t=world.method_8510();if(!stage(t)||actor.field_13987==null)return false;
     var l=host.currentLease(server,world,actor,target,t);if(l==null)return false;var site=FiftyStage33Roster.exact(l.slot());var k=FiftyTemperamentPolicy.exact(l.slot());if(!validLease(l,scope,site,k,t)||!seal(l)||active.containsKey(l.slot()))return false;
     for(var x:active.values())if(x.actor==actor||x.target==target)return false;
     var session=actor.method_45163();var conn=(class_2535)connection.get(actor.field_13987);var x=new Active(l,actor,session,conn,target,site,k);
     if(!current(x,t)||!bed(x)||!near(x,6))return false;
     x.cooldown=spent.getOrDefault(l.slot(),-1L);active.put(l.slot(),x);return true;
   }catch(Exception|LinkageError denied){return false;}finally{reading=false;}
 }
 private boolean current(Active x,long t){
   try{
     var l=x.lease;var bound=FiftyManagedSpawnHost.knownBound(server,x.target);var e=x.target;var p=x.pokemon;
     return stage(t)&&validLease(l,scope,x.site,x.kind,t)&&bound!=null&&bound.scope().equals(scope)&&bound.slot().equals(l.slot())&&bound.generation()==l.generation()&&bound.entity()==e&&bound.original()==p&&bound.durableBSerial().equals(l.boundSerial())
       &&e.getPokemon()==p&&e.method_37908()==world&&world.method_14190(l.entity())==e&&e.method_5667().equals(l.entity())&&p.getUuid().equals(l.pokemon())&&p.getCurrentHealth()>0&&e.method_5805()&&!e.method_31481()&&p.getOwnerUUID()==null&&p.getStoreCoordinates()!=null&&p.getStoreCoordinates().get()==null&&p.isUncatchable()&&!p.isBattleClone()&&!e.isBattleClone()
       &&e.getBattleId()==null&&!e.isBattling()&&!FiftyFirstEngagementHost.busyNative(server,e)&&BattleRegistry.getBattleByParticipatingPlayer(x.actor)==null
       &&x.actor.field_13987!=null&&connection.get(x.actor.field_13987)==x.channel&&FiftyRegionalAdmission.actor(server,world,x.actor,x.session,x.channel)&&l.actor().equals(x.actor.method_5667())&&l.session().equals(x.session.comp_1085())
       &&host.exclusiveBehaviour(server,world,x.actor,e,l,t)&&l.equals(host.currentLease(server,world,x.actor,e,t))&&seal(l)&&world.method_8510()==t;
   }catch(Exception|LinkageError denied){return false;}
 }
 private boolean dry(int x,int y,int z){if(!world.method_8398().method_12123(x>>4,z>>4))return false;return world.method_8320(new class_2338(x,y,z)).method_26215()&&world.method_8320(new class_2338(x,y+1,z)).method_26215();}
 private boolean bed(Active x){
   var s=x.site;var b=FiftyNativeBedGeometry.exact(s.slot());if(b==null)return false;int r=b.radius(),i=0;
   boolean naturalHover=(x.kind==FiftyTemperamentPolicy.Kind.PASSIVE||x.kind==FiftyTemperamentPolicy.Kind.DEFENSIVE)&&x.target.canFly()&&x.target.isFlying()&&x.target.method_23318()>=s.by()&&x.target.method_23318()<=s.by()+1.75;
   if(!naturalHover&&(Math.abs(x.target.method_23318()-s.by())>.12||!x.target.method_24828())||Math.abs(x.target.method_23317()-s.bx()-.5)>r+.49||Math.abs(x.target.method_23321()-s.bz()-.5)>r+.49)return false;
   for(int a=s.bx()-r;a<=s.bx()+r;a++)for(int z=s.bz()-r;z<=s.bz()+r;z++){
     if(!dry(a,s.by(),z)||!b.floor().get(i++).equals(class_7923.field_41175.method_10221(world.method_8320(new class_2338(a,s.by()-1,z)).method_26204()).toString()))return false;
     for(int y=2;y<b.height();y++)if(!world.method_8320(new class_2338(a,s.by()+y,z)).method_26215())return false;
   }
   return true;
 }
 private boolean near(Active x,double range){return Math.abs(x.actor.method_23318()-x.target.method_23318())<1.25&&Math.hypot(x.actor.method_23317()-x.target.method_23317(),x.actor.method_23321()-x.target.method_23321())<=range
   &&x.actor.method_6057(x.target)&&x.target.method_6057(x.actor)&&PlayerLookup.tracking(x.target).stream().anyMatch(p->p==x.actor);}
 private boolean contact(Active x){var s=x.site;var b=FiftyNativeBedGeometry.exact(s.slot());int r=b.radius();return bed(x)&&near(x,1.65)&&x.actor.method_24828()&&Math.abs(x.actor.method_23318()-s.by())<.12
   &&Math.abs(x.actor.method_23317()-s.bx()-.5)<r+.49&&Math.abs(x.actor.method_23321()-s.bz()-.5)<r+.49&&x.target.method_5968()==null&&x.target.getNavigation().method_6357()&&x.actor.method_6032()>=8&&Float.isFinite(x.actor.method_6032());}
 private void cue(Active x,String message){
   x.actor.field_13987.method_14364(new class_2767(class_6880.method_40223(class_3414.method_47908(class_2960.method_60655("cobblemon","pokemon."+x.site.species().substring(10)+".cry"))),class_3419.field_15254,x.target.method_23317(),x.target.method_23318()+.55,x.target.method_23321(),.65f,1f,0L));
   x.actor.method_7353(class_2561.method_43470(message),true);
 }
 private static boolean direct(Active x,class_1282 source){return source!=null&&source.method_49708(class_8111.field_42320)&&source.method_5526()==x.actor&&source.method_5529()==x.actor;}
 private void before(class_1309 victim,class_1282 source,float amount){
   if(closed||reading||!server.method_18854())return;
   for(var x:active.values())if(victim==x.target&&x.kind==FiftyTemperamentPolicy.Kind.DEFENSIVE&&!x.writing&&amount>0&&Float.isFinite(amount)){
     long t=world.method_8510();if(current(x,t)&&direct(x,source)&&bed(x)&&near(x,3))x.before=new Contact(source,victim.method_6032(),t);else x.before=null;return;}
 }
 private void after(class_1309 victim,class_1282 source,float base,float dealt,boolean blocked){
   if(closed||reading||!server.method_18854())return;
   for(var x:active.values())if(victim==x.target&&x.kind==FiftyTemperamentPolicy.Kind.DEFENSIVE&&!x.writing){
     long t=world.method_8510();var prior=x.before;x.before=null;
     if(prior==null||prior.source!=source||prior.tick!=t||blocked||!Float.isFinite(dealt)||dealt<=0||victim.method_6032()<=0||victim.method_6032()>=prior.hp||!current(x,t)||!direct(x,source)||!bed(x)||!near(x,3)||t<x.cooldown)return;
     if(x.hits==0||t-x.warning>DEFENSIVE_WINDOW){x.hits=1;x.warning=t;cue(x,"The wild Pokémon is bracing. Leave it alone.");return;}
     if(t<=x.warning)return;x.hits=0;x.cooldown=t+DEFENSIVE_COOLDOWN;spent.put(x.site.slot(),x.cooldown);
     if(!x.target.method_6059(class_1294.field_5907)){
       x.writing=true;try{boolean accepted=x.target.method_37222(new class_1293(class_1294.field_5907,40,0,false,true,true),x.target);
         var effect=x.target.method_6112(class_1294.field_5907);if(!origins.hunt.control.NativeWildStatusReceipt.exact(accepted,effect,class_1294.field_5907,40,0))x.cooldown=t+240;
       }finally{x.writing=false;}
     }return;
   }
 }
 private static class_9 node(int x,int y,int z){var n=new class_9(x,y,z);n.field_41=class_7.field_12;return n;}
 private void retreat(Active x,long now){
   var s=x.site;var b=FiftyNativeBedGeometry.exact(s.slot());if(b.radius()==0||!bed(x)||!near(x,3)||!x.target.canWalk()||x.target.isFlying()||x.target.method_5968()!=null)return;
   var nav=x.target.getNavigation();if(!nav.method_6357()||nav.method_6345()!=null||nav.method_6355()!=null)return;
   int fx=(int)Math.floor(x.target.method_23317()),fz=(int)Math.floor(x.target.method_23321()),tx=fx,tz=fz;
   double best=Math.hypot(x.actor.method_23317()-fx-.5,x.actor.method_23321()-fz-.5);
   for(int[] d:new int[][]{{1,0},{-1,0},{0,1},{0,-1}}){int a=fx+d[0],c=fz+d[1];if(Math.abs(a-s.bx())>b.radius()||Math.abs(c-s.bz())>b.radius())continue;
     double dist=Math.hypot(x.actor.method_23317()-a-.5,x.actor.method_23321()-c-.5);if(dist>best+.25&&world.method_8333(x.target,new class_238(a,s.by(),c,a+1,s.by()+b.height(),c+1),e->e instanceof class_1309&&e.method_5805()).isEmpty()){best=dist;tx=a;tz=c;}}
   if(tx==fx&&tz==fz)return;
   var body=x.target.method_5829();double dx=tx+.5-x.target.method_23317(),dz=tz+.5-x.target.method_23321();
   if(body.field_1323+dx<s.bx()-b.radius()||body.field_1320+dx>s.bx()+b.radius()+1||body.field_1321+dz<s.bz()-b.radius()||body.field_1324+dz>s.bz()+b.radius()+1)return;
   // Exact already-verified same-level bed treads; no pursuit target or path search through surrounding terrain.
   var path=new class_11(new ArrayList<>(List.of(node(fx,s.by(),fz),node(tx,s.by(),tz))),new class_2338(tx,s.by(),tz),true);
   x.path=path;x.flightStart=now;boolean launched=nav.method_6334(path,.55);if(!launched||nav.method_6345()!=path)stopPath(x);
 }
 private void stopPath(Active x){var path=x.path;if(path==null)return;var n=x.target.getNavigation();if(n.method_6345()==path)n.method_6340();x.path=null;}
 private void beforeMovement(){if(closed||!server.method_18854())return;long t=world.method_8510();for(var x:active.values())if(x.path!=null&&(!current(x,t)||!bed(x)||t-x.flightStart>12||x.target.getNavigation().method_6345()!=x.path))stopPath(x);}
 private void tick(){
   if(closed||reading||!server.method_18854())return;reading=true;
   try{long t=world.method_8510();
     for(var entry:new ArrayList<>(active.entrySet())){var x=entry.getValue();if(!current(x,t)){stopPath(x);active.remove(entry.getKey());continue;}
       if(x.path!=null){if(x.target.getNavigation().method_6345()!=x.path||x.target.getNavigation().method_6357()||t-x.flightStart>12)stopPath(x);continue;}
       if(t<x.cooldown)continue;
       switch(x.kind){
       case PASSIVE->{if(bed(x)&&near(x,6)){cue(x,"The wild Pokémon watches calmly.");x.cooldown=t+160;spent.put(x.site.slot(),x.cooldown);}}
       case SKITTISH->{if(bed(x)&&near(x,3)){cue(x,"The wild Pokémon startles and backs away.");x.cooldown=t+100;spent.put(x.site.slot(),x.cooldown);retreat(x,t);}}
       case DEFENSIVE->{} // actual direct nonlethal hits only
       case AGGRESSIVE->{
         if(!contact(x)){x.warning=-1;x.last=-1;continue;}
         if(x.warning<0||t-x.last!=1){x.warning=t;cue(x,"The wild Pokémon warns you away. Step back.");}
         boolean ready=warnedFor(t,x.warning,x.last);x.last=t;if(!ready)continue;
         if(!current(x,t)||!contact(x))continue;
         var source=world.method_48963().method_48812(x.target);
         if(!source.method_49708(class_8111.field_42360)||source.method_5526()!=x.target||source.method_5529()!=x.target)continue;
         x.cooldown=t+AGGRESSIVE_COOLDOWN;spent.put(x.site.slot(),x.cooldown);x.warning=-1;x.writing=true;
         try{x.actor.method_5643(source,1f);}finally{x.writing=false;} // at most 0.5 heart, actor >=4 hearts; no target/terrain effects
       }}
     }
   }catch(RuntimeException|LinkageError denied){/* no further native effect this tick */}finally{reading=false;}
 }
 @Override public void close(){if(!server.method_18854())throw new IllegalStateException("native thread required");closed=true;synchronized(FiftyTemperamentHost.class){if(ACTIVE.get(server)==this)ACTIVE.remove(server);}for(var a:active.values())stopPath(a);active.clear();}
}
