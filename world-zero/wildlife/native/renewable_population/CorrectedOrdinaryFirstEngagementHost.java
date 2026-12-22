package origins.nativeproof;
import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.util.PlayerExtensionsKt;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import java.lang.reflect.Field;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
/** Distinct actual corrected stock first-packet reservation and one actual
 * later challenge. Tagged originals deny on missing/restart authority. */
public final class CorrectedOrdinaryFirstEngagementHost implements AutoCloseable{
 public interface GateMounted{}
 static final String RESERVE="ORIGINS-STAGE33-CORRECTED-ORDINARY-FIRST-ENGAGEMENT-V1",ENG="ORIGINS-STAGE33-CORRECTED-ORDINARY-ENGAGEMENT-V1",RELEASE="ORIGINS-STAGE33-CORRECTED-ORDINARY-RESERVATION-RELEASE-V1";
 public interface Host {
  default boolean current(CorrectedOriginScope scope,MinecraftServer s,class_3218 w,long now){return false;}
  default CorrectedOrdinarySpawnHost.Gate gate(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,long now){return null;}
  default boolean sameCurrentGate(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,CorrectedOrdinarySpawnHost.Gate original,CorrectedOrdinarySpawnHost.Gate current,long now){return false;}
  default void observedReservation(Claim claim){}
  default boolean durableReservation(Claim claim,long now){return false;}
  default void observedEngagement(Engagement engagement){}
  default boolean durableEngagement(Engagement engagement,long now){return false;}
  default void observedRelease(Release release){}
  default boolean durableRelease(Release release,long now){return false;}
  default void uncertain(Claim claim){}
 }
 public static final class Claim{
  private final CorrectedOrdinarySpawnHost.Original original;private final UUID actor,session,lead;private final CorrectedOrdinarySpawnHost.Gate gate;private final long tick,expires;private final byte[] raw;private final String pin;
  private Claim(CorrectedOrdinarySpawnHost.Original o,UUID a,UUID s,UUID l,CorrectedOrdinarySpawnHost.Gate g,long t,String pin)throws GeneralSecurityException{original=o;actor=a;session=s;lead=l;gate=g;tick=t;expires=Math.addExact(t,80);this.pin=pin;var v=base(this);v.put("observed",t);v.put("expires",expires);v.put("characterLevel",g.characterLevel());v.put("regionalMilestoneLevel",g.regionalMilestoneLevel());v.put("profileProofSha",g.profileProofSha());v.put("authProofSha",g.authProofSha());v.put("regionalProofSha",g.regionalProofSha());raw=FiftyRegionalAdmission.canonical(List.of(RESERVE,v));}
  public byte[] payload(){return raw.clone();}public String sha()throws GeneralSecurityException{return CorrectedOrdinarySiteCatalog.sha(raw);}public byte[] seal(SecretKey k)throws GeneralSecurityException{return sign(raw,k,pin);}
 }
 public static final class Engagement{
  private final Claim claim;private final UUID battle;private final long tick;private final byte[] raw;private final String pin;
  private Engagement(Claim c,UUID b,long t,String pin)throws GeneralSecurityException{claim=c;battle=b;tick=t;this.pin=pin;var v=base(c);v.put("battle",hex(b));v.put("observed",t);v.put("authProofSha",c.gate.authProofSha());v.put("regionalProofSha",c.gate.regionalProofSha());v.put("reservationProofSha",c.sha());raw=FiftyRegionalAdmission.canonical(List.of(ENG,v));}
  public byte[] payload(){return raw.clone();}public String sha()throws GeneralSecurityException{return CorrectedOrdinarySiteCatalog.sha(raw);}public byte[] seal(SecretKey k)throws GeneralSecurityException{return sign(raw,k,pin);}
  SelectedOrdinaryHuntObserver.Seat seat()throws GeneralSecurityException{var o=claim.original;return new SelectedOrdinaryHuntObserver.Seat(o.site().slot(),o.generation(),o.entity().method_5667(),o.pokemon().getUuid(),claim.actor,claim.session,claim.lead,battle,o.bound().sha(),sha());}
 }
 public static final class Release{
  private final Claim claim;private final byte[] raw;private final String pin;
  private Release(Claim c,long now,String reason,String pin)throws GeneralSecurityException{claim=c;this.pin=pin;var o=c.original;var v=new TreeMap<String,Object>();v.put("scope",o.scope().fields());v.put("slot",o.site().slot());v.put("generation",o.generation());v.put("entity",hex(o.entity().method_5667()));v.put("pokemon",hex(o.pokemon().getUuid()));v.put("reservationSha",c.sha());v.put("observed",now);v.put("reason",reason);v.put("nativeIdleProofSha",CorrectedOrdinarySiteCatalog.sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-CORRECTED-ACTUAL-IDLE-V1",c.sha(),now,reason))));raw=FiftyRegionalAdmission.canonical(List.of(RELEASE,v));}
  public byte[] payload(){return raw.clone();}public byte[] seal(SecretKey k)throws GeneralSecurityException{return sign(raw,k,pin);}
 }
 private static String hex(UUID u){return FiftyRegionalAdmission.hex(u);}
 private static byte[] sign(byte[] raw,SecretKey key,String pin)throws GeneralSecurityException{if(!ModeCaptureSpawnProof.key(key)||!CorrectedOrdinarySiteCatalog.sha(key.getEncoded()).equals(pin))throw new GeneralSecurityException("independent corrected native signer required");return ModeCaptureSpawnProof.mac(key,raw);}
 private static TreeMap<String,Object> base(Claim c)throws GeneralSecurityException{var o=c.original;var v=new TreeMap<String,Object>();v.put("scope",o.scope().fields());v.put("slot",o.site().slot());v.put("generation",o.generation());v.put("entity",hex(o.entity().method_5667()));v.put("pokemon",hex(o.pokemon().getUuid()));v.put("actor",hex(c.actor));v.put("session",hex(c.session));v.put("lead",hex(c.lead));v.put("generationSha",o.bound().sha());return v;}
 private record Wait(Claim claim,BattleChallengePacket permitted,long permittedTick,boolean rejected,boolean notified,Engagement engagement,Release release){}
 private static final Map<MinecraftServer,CorrectedOrdinaryFirstEngagementHost> ACTIVE=new IdentityHashMap<>();private static boolean hooks,poisoned;
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43RuntimeCodeWitness.Witness code;private final Host host;private final String reservationPin,engagementPin;private final Field transport;private final Map<String,Wait> pending=new HashMap<>();private boolean closed,reading;
 private CorrectedOrdinaryFirstEngagementHost(MinecraftServer s,class_3218 w,CorrectedOriginScope sc,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness cw,Host h,String rp,String ep,Field f){server=s;world=w;scope=sc;permit=p;code=cw;host=h;reservationPin=rp;engagementPin=ep;transport=f;}
 static boolean transformed(){return GateMounted.class.isAssignableFrom(com.cobblemon.mod.common.net.serverhandling.ChallengeHandler.class);}
 public static synchronized CorrectedOrdinaryFirstEngagementHost armPrivate(boolean explicit,MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness code,Host h,String rp,String ep){
  if(!explicit||s==null||w==null||p==null||code==null||h==null||!transformed()||!code.matches(p)||!code.matchesActualClassOrigin(CorrectedOrdinaryFirstEngagementHost.class)||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||!FiftyRegionalAdmission.digest(rp)||!FiftyRegionalAdmission.digest(ep)||rp.equals(ep)||ACTIVE.containsKey(s)||poisoned)return null;
  try{
   var sc=CorrectedOriginScope.from(p.scope());if(sc==null||!h.current(sc,s,w,w.method_8510()))return null;var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
   if(!hooks){poisoned=true;ServerTickEvents.END_WORLD_TICK.register(world->{var a=ACTIVE.get(world.method_8503());if(a!=null&&a.world==world)a.tick();});ServerLifecycleEvents.SERVER_STOPPING.register(server->{var a=ACTIVE.get(server);if(a!=null)a.close();});hooks=true;poisoned=false;}
   var x=new CorrectedOrdinaryFirstEngagementHost(s,w,sc,p,code,h,rp,ep,f);ACTIVE.put(s,x);return x;
  }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return null;}
 }
 private boolean current(long now){return !closed&&ACTIVE.get(server)==this&&transformed()&&FiftyRegionalAdmission.runtime(server,world)&&FiftyRegionalAdmission.versions()&&world.method_8510()==now&&code.matches(permit)&&host.current(scope,server,world,now);}
 static boolean ready(MinecraftServer s,CorrectedOriginScope sc){var x=ACTIVE.get(s);return x!=null&&x.scope.equals(sc)&&x.current(x.world.method_8510());}
 static boolean actorBusy(MinecraftServer s,class_3222 a){var x=ACTIVE.get(s);return x!=null&&a!=null&&x.pending.values().stream().anyMatch(p->p.claim().actor.equals(a.method_5667()));}
 private static boolean exactGate(CorrectedOrdinarySpawnHost.Gate g,CorrectedOrdinarySiteCatalog.Site h){
  return g!=null&&g.characterLevel()>=h.level()&&g.characterLevel()<=10&&g.regionalMilestoneLevel()>=h.regionalFloor()&&Set.of(0,3,6,10).contains(g.regionalMilestoneLevel())&&FiftyRegionalAdmission.digest(g.profileProofSha())&&FiftyRegionalAdmission.digest(g.authProofSha())&&FiftyRegionalAdmission.digest(g.regionalProofSha())&&new HashSet<>(List.of(g.profileProofSha(),g.authProofSha(),g.regionalProofSha())).size()==3;
 }
 private boolean idle(CorrectedOrdinarySpawnHost.Original o,long now){var e=o.entity();return CorrectedOrdinarySpawnHost.original(server,e,now)!=null&&world.method_14190(e.method_5667())==e&&e.method_5805()&&!e.method_31481()&&e.getBattleId()==null&&!e.isBattling()&&e.getPokemon()==o.pokemon()&&o.pokemon().getCurrentHealth()>0;}
 public static boolean withhold(BattleChallengePacket packet,MinecraftServer s,class_3222 a){
  if(packet==null||s==null||a==null||!s.method_18854())return false;
  var raw=a.method_37908().method_8469(packet.getTargetedEntityId());if(!(raw instanceof PokemonEntity e)||!CorrectedOrdinarySpawnHost.known(s,e))return false;
  var x=ACTIVE.get(s);return x==null||!FiftyPreChallengeIngress.nativeStack()||x.challenge(packet,a,e);
 }
 private boolean challenge(BattleChallengePacket packet,class_3222 a,PokemonEntity e){
  if(closed||reading||a.method_37908()!=world)return true;reading=true;
  try{
   long now=world.method_8510();var o=CorrectedOrdinarySpawnHost.original(server,e,now);if(o==null||!scope.equals(o.scope())||!current(now)||!SelectedOrdinaryHuntObserver.ready(server,scope)||!idle(o,now)||origins.qa.lifecycle.Stage33OwnerFreezeHooks.frozen(a)||ModeCaptureSpawnHost.knownActor(server,a)||a.field_13987==null||a.method_45163()==null)return true;
   var session=a.method_45163();var channel=(class_2535)transport.get(a.field_13987);if(!FiftyRegionalAdmission.actor(server,world,a,session,channel)||BattleRegistry.getBattleByParticipatingPlayer(a)!=null)return true;
   var lead=PlayerExtensionsKt.party(a).get(packet.getSelectedPokemonId());if(lead==null||lead.isBattleClone()||lead.getCurrentHealth()<1||!a.method_5667().equals(lead.getOwnerUUID()))return true;
   float distance=Cobblemon.INSTANCE.getConfig().getBattleWildMaxDistance();if(!Float.isFinite(distance)||distance<=0||distance>12||!PlayerExtensionsKt.canInteractWith(a,e,distance)||!e.canBattle(a)||e.method_35057()!=null)return true;
   var g=host.gate(scope,o.site(),a,now);if(!exactGate(g,o.site())||Math.abs(e.method_23317()-o.site().bx()-.5)>8||Math.abs(e.method_23318()-o.site().by())>4||Math.abs(e.method_23321()-o.site().bz()-.5)>8)return true;
   for(int x=(o.site().bx()-8)>>4;x<=(o.site().bx()+8)>>4;x++)for(int z=(o.site().bz()-8)>>4;z<=(o.site().bz()+8)>>4;z++)if(!world.method_8398().method_12123(x,z))return true;
   var old=pending.get(o.site().slot());if(old!=null){
    var c=old.claim();if(old.permitted()!=null||old.release()!=null||c.original.entity()!=e||c.original.pokemon()!=e.getPokemon()||c.original.generation()!=o.generation()||!c.actor.equals(a.method_5667())||!c.session.equals(session.comp_1085())||!c.lead.equals(lead.getUuid())||now<=c.tick||now>=c.expires||!host.sameCurrentGate(scope,o.site(),a,c.gate,g,now)||!host.durableReservation(c,now))return true;
    pending.put(o.site().slot(),new Wait(c,packet,now,false,old.notified(),null,null));return false;
   }
   if(pending.size()>=40||pending.values().stream().anyMatch(x->x.claim().actor.equals(a.method_5667())||x.claim().session.equals(session.comp_1085())))return true;
   var c=new Claim(o,a.method_5667(),session.comp_1085(),lead.getUuid(),g,now,reservationPin);pending.put(o.site().slot(),new Wait(c,null,-1,false,false,null,null));try{host.observedReservation(c);}catch(RuntimeException|LinkageError denied){host.uncertain(c);}return true;
  }catch(ReflectiveOperationException|GeneralSecurityException|RuntimeException|LinkageError denied){return true;}finally{reading=false;}
 }
 /** Only actual stock challenge post, same one-permitted actual packet and native
  * registry battle. No guessed event ID or caller-generated reserve conversion. */
 static Engagement acceptNative(MinecraftServer s,class_3222 a,PokemonEntity e,Pokemon lead,PokemonBattle battle,long now){
  var x=ACTIVE.get(s);if(x==null||a==null||e==null||lead==null||battle==null||!RenewableBattleStartIngress.nativeStack()||!x.current(now))return null;
  try{
   for(var q:List.copyOf(x.pending.entrySet())){
    var w=q.getValue();var c=w.claim();if(w.permitted()==null||w.permittedTick()!=now||w.rejected()||w.engagement()!=null||c.original.entity()!=e||c.original.pokemon()!=e.getPokemon()||!c.actor.equals(a.method_5667())||a.method_45163()==null||!c.session.equals(a.method_45163().comp_1085())||!c.lead.equals(lead.getUuid())||!c.lead.equals(w.permitted().getSelectedPokemonId())||BattleRegistry.getBattle(battle.getBattleId())!=battle||!battle.getBattleId().equals(e.getBattleId())||!x.host.durableReservation(c,now))continue;
    var en=new Engagement(c,battle.getBattleId(),now,x.engagementPin);x.pending.put(q.getKey(),new Wait(c,w.permitted(),now,false,w.notified(),en,null));x.host.observedEngagement(en);return en;
   }
  }catch(GeneralSecurityException|RuntimeException|LinkageError denied){}
  return null;
 }
 public static void rejected(BattleChallengePacket packet,MinecraftServer s,class_3222 a,ErroredBattleStart result){
  var x=ACTIVE.get(s);if(x==null||packet==null||a==null||result==null||result.getClass()!=ErroredBattleStart.class||!FiftyPreChallengeIngress.nativeStack())return;
  long now=x.world.method_8510();for(var q:List.copyOf(x.pending.entrySet())){var w=q.getValue();var c=w.claim();if(w.permitted()==packet&&w.permittedTick()==now&&w.engagement()==null&&c.actor.equals(a.method_5667())&&a.method_45163()!=null&&c.session.equals(a.method_45163().comp_1085())&&x.idle(c.original,now)&&BattleRegistry.getBattleByParticipatingPlayer(a)==null)x.pending.put(q.getKey(),new Wait(c,packet,now,true,w.notified(),null,null));}
 }
 private void tick(){
  if(closed||reading||!server.method_18854())return;reading=true;
  try{
   long now=world.method_8510();if(!current(now)){close();return;}
   for(var q:List.copyOf(pending.entrySet())){
    var w=q.getValue();var c=w.claim();if(w.engagement()!=null){if(host.durableEngagement(w.engagement(),now))pending.remove(q.getKey(),w);continue;}
    if(w.release()!=null){if(host.durableRelease(w.release(),now))pending.remove(q.getKey(),w);else host.observedRelease(w.release());continue;}
    if(w.permitted()==null&&now<c.expires){
     if(!w.notified()&&host.durableReservation(c,now)){var a=server.method_3760().method_14602(c.actor);if(a!=null&&a.method_45163()!=null&&c.session.equals(a.method_45163().comp_1085())){a.method_7353(class_2561.method_43470("Hunt reserved. Challenge again."),true);pending.put(q.getKey(),new Wait(c,null,-1,false,true,null,null));}}
     continue;
    }
    if(w.permitted()!=null&&!w.rejected())continue; // real uncertain attempt never releases from absence alone
    if(!host.durableReservation(c,now)||!idle(c.original,now))continue;
    var release=new Release(c,now,w.rejected()?"ACTUAL_NATIVE_REJECTION_IDLE":"EXPIRED_IDLE",reservationPin);pending.put(q.getKey(),new Wait(c,w.permitted(),w.permittedTick(),w.rejected(),w.notified(),null,release));host.observedRelease(release);
   }
  }catch(GeneralSecurityException|RuntimeException|LinkageError denied){}finally{reading=false;}
 }
 @Override public void close(){if(!server.method_18854())throw new IllegalStateException("native thread");closed=true;ACTIVE.remove(server,this);for(var p:pending.values())host.uncertain(p.claim());pending.clear();}
}
