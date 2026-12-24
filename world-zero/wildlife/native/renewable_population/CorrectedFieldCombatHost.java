package origins.nativeproof;

import java.lang.reflect.Field;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;
import com.google.gson.*;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.pokemon.properties.UncatchableProperty;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.net.serverhandling.ChallengeHandler;
import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import com.cobblemon.mod.common.Cobblemon;
import net.fabricmc.fabric.api.event.lifecycle.v1.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.partybond.root.NativeFieldActionWitness;
import origins.partybond.root.NativeSupportFieldActionWitness;
import origins.partybond.root.NativeFieldEntryWitness;
import origins.partybond.root.CorrectedCombatRuntimeAssembly.ClassFieldAction;

/** OFF actual field-combat alternate on the existing Frostpine bed.
 * Independent signed shared-slot worker, no ordinary/capture conversions or rewards.
 */
public final class CorrectedFieldCombatHost implements AutoCloseable {
 public static final String MARKER=CorrectedFieldLootFence.MARKER,MODE="field-combat-review-v1",SLOT="frostpine-hollow/bed-01",POLICY="8f4afc50b32aa92a023cdea767f68288d2fd517941d2ccb58f1aeaf43dd6139e",CURVE="335597d75c02531130f2c3f94e0bef672f1b7fa9c1eca8a405c581a570ab58de";
 public static final String PREPARED="ORIGINS-CORRECTED-FIELD-COMBAT-NATIVE-PREPARED-V1",INSERT="ORIGINS-CORRECTED-FIELD-COMBAT-INSERT-PERMIT-V1",BOUND="ORIGINS-CORRECTED-FIELD-COMBAT-NATIVE-BOUND-V1",TICKET="ORIGINS-CORRECTED-FIELD-COMBAT-ONE-ACTION-PERMIT-V1",HIT="ORIGINS-CORRECTED-FIELD-COMBAT-NATIVE-HIT-V1",EXPIRED="ORIGINS-CORRECTED-FIELD-COMBAT-NATIVE-UNUSED-EXPIRED-V1",FLUSH="ORIGINS-CORRECTED-FIELD-COMBAT-NATIVE-FLUSH-V1",UNSTARTED_FLUSH="ORIGINS-CORRECTED-FIELD-COMBAT-NATIVE-UNSTARTED-FLUSH-V1";
 public static final String CLASS_MODE="class-field-combat-review-v2",CLASS_POLICY="67beddcc1f30f66e7a87abbed3ed432d4dd8d0f709cdde503f4c1f43245c19de";
 static String domain(boolean classMode,String old){return classMode?old.replace("CORRECTED-FIELD-","CORRECTED-CLASS-FIELD-").replace("-V1","-V2"):old;}
 static String supportDomain(String old){return old.contains("CORRECTED-FIELD-COMBAT-")?old.replace("CORRECTED-FIELD-COMBAT-","CORRECTED-SUPPORT-BOND-FIELD-"):old.replace("CORRECTED-FIELD-","CORRECTED-SUPPORT-BOND-FIELD-");}
 public interface DamageMounted{} public interface BattleMounted{} public interface SaveMounted{}
 public record Signed(byte[] raw,byte[] tag){public Signed{raw=raw.clone();tag=tag.clone();}public byte[] raw(){return raw.clone();}public byte[] tag(){return tag.clone();}}
 public record ActorGate(UUID lead,int characterLevel,int regionalMilestoneLevel,String profileSha,String authSha,String regionalSha,int classRole,String rootFamily,String rootSpecies,String rootAffinity){public ActorGate(UUID lead,int characterLevel,int regionalMilestoneLevel,String profileSha,String authSha,String regionalSha){this(lead,characterLevel,regionalMilestoneLevel,profileSha,authSha,regionalSha,0,null,null,null);}public ActorGate(UUID lead,int characterLevel,int regionalMilestoneLevel,String profileSha,String authSha,String regionalSha,int classRole){this(lead,characterLevel,regionalMilestoneLevel,profileSha,authSha,regionalSha,classRole,null,null,null);}}
 public record TerminalState(String boundSha,String lastHitSha,boolean verifiedLethal){}
 public interface Worker {
  boolean current(CorrectedOriginScope scope,String policy,String curve,long now);
  ActorGate actor(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,long now);
  boolean stillActor(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,ActorGate original,ActorGate current,long now);
  boolean mayPrepare(long generation,long now);
  Long nextGeneration(long now);
  boolean publish(String domain,Signed exact); // bounded immutable off-thread sink
  Signed insertion(long generation,String preparedSha,long now);
  Signed ticket(long generation,String boundSha,int ordinal,long now);
  TerminalState durableTerminal(long generation,String reason,long now);
  boolean durableRetired(long generation,long now);
  default boolean durableHit(long generation,String boundSha,String hitSha,long now){return false;}
 }
 public record Keys(SecretKey prepared,SecretKey bound,SecretKey insert,SecretKey ticket,SecretKey hit,SecretKey flush){
  boolean valid(){return ModeCaptureSpawnProof.distinct(prepared,bound,insert,ticket,hit,flush);}
 }
 private enum Phase{PREPARED,INSERTED,WAIT_TICKET,ACTIVE,TERMINAL,QUARANTINED}
 private record Pending(long generation,class_3222 actor,class_7822 session,class_3244 handler,class_2535 channel,ActorGate profile,PokemonEntity target,Pokemon pokemon,Signed prepared){}
 private record Hp(int field,int maximum,int absorption,int pokemon,int pokemonMax){}
 private record Ticket(UUID id,int ordinal,long issued,long expires,String sha){}
 private static final class WriteFrame{
  final Encounter encounter;final Ticket ticket;final NativeFieldActionWitness witness;final ClassFieldAction classAction;final NativeSupportFieldActionWitness supportAction;final class_1282 source;final float amount;final Hp before;final int writeTick;boolean entered,returned,accepted;Hp after;
  WriteFrame(Encounter encounter,Ticket ticket,NativeFieldActionWitness w,ClassFieldAction ca,NativeSupportFieldActionWitness sa,class_1282 src,float amount,Hp before,int writeTick){classAction=ca;supportAction=sa;this.encounter=encounter;this.ticket=ticket;witness=w;source=src;this.amount=amount;this.before=before;this.writeTick=writeTick;}
 }
 public static final class Permit{
  private final CorrectedFieldCombatHost host;private final WriteFrame frame;
  private Permit(CorrectedFieldCombatHost h,WriteFrame f){host=h;frame=f;}
 }
 private static final class Encounter{
  final Pending pending;Phase phase=Phase.PREPARED;long inserted=-1,preparedAt;String boundSha,lastHitSha,terminal;int ordinal;Ticket ticket;Hp last;WriteFrame frame;boolean flushed,insertionAttempted,groundContactAttempted,provoked;long lastFlushTick=-1;int lethalReceiptTick=-1;WriteFrame settledClassFrame;
  Encounter(Pending p,long now){pending=p;preparedAt=now;}
 }
 private static final Map<MinecraftServer,CorrectedFieldCombatHost> ACTIVE=new IdentityHashMap<>();
 private static final Map<MinecraftServer,Map<String,CorrectedFieldCombatHost>> MULTI=new IdentityHashMap<>();
 private static List<CorrectedFieldCombatHost> all(MinecraftServer s){var one=ACTIVE.get(s);if(one!=null)return List.of(one);var m=MULTI.get(s);return m==null?List.of():List.copyOf(m.values());}
 private static CorrectedFieldCombatHost byActor(MinecraftServer s,class_3222 p){CorrectedFieldCombatHost out=null;for(var h:all(s))if(h.encounter!=null&&h.encounter.pending.actor().method_5667().equals(p.method_5667())){if(out!=null)return null;out=h;}return out;}
 private static CorrectedFieldCombatHost byTarget(MinecraftServer s,PokemonEntity e){CorrectedFieldCombatHost out=null;for(var h:all(s))if(h.encounter!=null&&h.encounter.pending.target()==e){if(out!=null)return null;out=h;}return out;}
 private String multiKey(){return mode()+"|"+site.slot();}
 private boolean registered(){var m=MULTI.get(server);return v3==null&&support==null?ACTIVE.get(server)==this:m!=null&&m.get(multiKey())==this;}
 private static boolean hooks,poisoned;
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final CorrectedOrdinarySiteCatalog.Site site;private final CorrectedOrdinarySiteCatalog catalog;
 private final Woodland43NativeDeploymentPrerequisite.Permit runtimePermit;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedNativeSpeciesJarWitness.Witness jar;private final Worker worker;private final Keys keys;private final Field transport;private final boolean classMode;private final CorrectedFieldRetaliation.Permit defensive;private final CorrectedClassFieldV3Catalog.SiteReview v3;private final CorrectedSupportFieldCatalog.SiteReview support;private String domain(String old){return support!=null?supportDomain(old):v3==null?domain(classMode,old):domain(true,old).replace("-V2","-V3");}private String policy(){return support!=null?support.policy():v3!=null?v3.policy():classMode?CLASS_POLICY:POLICY;}private String mode(){return support!=null?CorrectedSupportFieldCatalog.MODE:v3!=null?CorrectedClassFieldV3Catalog.MODE:classMode?CLASS_MODE:MODE;}
 private Encounter encounter;private PokemonEntity loading;private boolean saw,duplicate,closed;
 private CorrectedFieldCombatHost(MinecraftServer s,class_3218 w,CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog c,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness cw,CorrectedNativeSpeciesJarWitness.Witness jar,Worker worker,Keys keys,Field f,boolean classMode,CorrectedFieldRetaliation.Permit defensive,CorrectedClassFieldV3Catalog.SiteReview v3,CorrectedSupportFieldCatalog.SiteReview support){this.classMode=classMode;this.defensive=defensive;this.v3=v3;this.support=support;server=s;world=w;scope=sc;catalog=c;site=support!=null?support.site():v3==null?c.site(SLOT):v3.site();runtimePermit=p;code=cw;this.jar=jar;this.worker=worker;this.keys=keys;transport=f;}
 public static boolean transformed(){return CorrectedFieldLootFence.transformed()&&DamageMounted.class.isAssignableFrom(PokemonEntity.class)&&BattleMounted.class.isAssignableFrom(ChallengeHandler.class)&&SaveMounted.class.isAssignableFrom(class_3218.class);}
 public static synchronized CorrectedFieldCombatHost candidateOnly(boolean explicit,MinecraftServer s,class_3218 w,CorrectedOrdinarySiteCatalog catalog,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness code,CorrectedNativeSpeciesJarWitness.Witness jar,Worker worker,Keys keys){
  return candidate(explicit,false,s,w,catalog,p,code,jar,worker,keys,null,null,null);
 }
 public static synchronized CorrectedFieldCombatHost classCandidateOnly(boolean explicit,MinecraftServer s,class_3218 w,CorrectedOrdinarySiteCatalog catalog,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness code,CorrectedNativeSpeciesJarWitness.Witness jar,Worker worker,Keys keys){
  return candidate(explicit,true,s,w,catalog,p,code,jar,worker,keys,null,null,null);
 }
 public static synchronized CorrectedFieldCombatHost defensiveClassCandidateOnly(boolean explicit,MinecraftServer s,class_3218 w,CorrectedOrdinarySiteCatalog catalog,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness code,CorrectedNativeSpeciesJarWitness.Witness jar,Worker worker,Keys keys,CorrectedFieldRetaliation.Permit defensive){
  return defensive==null?null:candidate(explicit,true,s,w,catalog,p,code,jar,worker,keys,defensive,null,null);
 }
 public static synchronized CorrectedFieldCombatHost multiClassCandidateOnly(boolean explicit,MinecraftServer s,class_3218 w,CorrectedOrdinarySiteCatalog catalog,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness code,CorrectedNativeSpeciesJarWitness.Witness jar,Worker worker,Keys keys,CorrectedClassFieldV3Catalog.SiteReview review){
  return review==null?null:candidate(explicit,true,s,w,catalog,p,code,jar,worker,keys,null,review,null);
 }
 public static synchronized CorrectedFieldCombatHost supportCandidateOnly(boolean explicit,MinecraftServer s,class_3218 w,CorrectedOrdinarySiteCatalog catalog,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness code,CorrectedNativeSpeciesJarWitness.Witness jar,Worker worker,Keys keys,CorrectedSupportFieldCatalog.SiteReview review){
  return review==null?null:candidate(explicit,true,s,w,catalog,p,code,jar,worker,keys,null,null,review);
 }
 private static CorrectedFieldCombatHost candidate(boolean explicit,boolean classMode,MinecraftServer s,class_3218 w,CorrectedOrdinarySiteCatalog catalog,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness code,CorrectedNativeSpeciesJarWitness.Witness jar,Worker worker,Keys keys,CorrectedFieldRetaliation.Permit defensive,CorrectedClassFieldV3Catalog.SiteReview v3,CorrectedSupportFieldCatalog.SiteReview support){
  if(!explicit||s==null||w==null||catalog==null||catalog.slots().size()!=40||catalog.site(SLOT)==null||p==null||code==null||jar==null||worker==null||keys==null||!keys.valid()||!transformed()||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||!code.matches(p)||!code.matchesActualClassOrigin(CorrectedFieldCombatHost.class)||!code.matchesActualClassOrigin(CorrectedFieldLootFence.class)||!code.matchesActualClassOrigin(CorrectedPopulationGroundContact.class)||!jar.matchesLoaded(catalog)||poisoned||ACTIVE.containsKey(s)||v3==null&&support==null&&MULTI.containsKey(s)||v3!=null&&(!v3.exact(catalog)||!code.matchesActualClassOrigin(CorrectedClassFieldV3Catalog.class)||MULTI.getOrDefault(s,Map.of()).containsKey(CorrectedClassFieldV3Catalog.MODE+"|"+v3.slot()))||support!=null&&(!support.exact(catalog)||!code.matchesActualClassOrigin(CorrectedSupportFieldCatalog.class)||MULTI.getOrDefault(s,Map.of()).containsKey(CorrectedSupportFieldCatalog.MODE+"|"+support.slot())))return null;
  try{var sc=CorrectedOriginScope.from(p.scope());if(defensive!=null&&(!classMode||!code.matchesActualClassOrigin(CorrectedFieldRetaliation.class)||!defensive.current(sc,p.boot(),p.candidateRuntimeSha(),w.method_8510())))return null;var site=support!=null?support.site():v3==null?catalog.site(SLOT):v3.site();if(sc==null||v3==null&&support==null&&(!site.species().equals("cobblemon:swinub")||site.level()!=3||!site.family().equals("F028")||!site.witness().equals("dcd02225da0dfc574cdfe58cb2594b5bae2cd6709c6f6bb0297a04889c9931b6"))||!worker.current(sc,support!=null?support.policy():v3!=null?v3.policy():classMode?CLASS_POLICY:POLICY,CURVE,w.method_8510()))return null;
   var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
   if(!hooks){poisoned=true;ServerEntityEvents.ENTITY_LOAD.register((e,q)->{for(var x:all(q.method_8503()))if(q==x.world&&e==x.loading){if(x.saw)x.duplicate=true;else x.saw=true;}});ServerTickEvents.END_WORLD_TICK.register(q->{for(var x:all(q.method_8503()))if(q==x.world)x.tick();});ServerLifecycleEvents.SERVER_STOPPING.register(server->{for(var x:all(server))x.close();});hooks=true;poisoned=false;}
   var h=new CorrectedFieldCombatHost(s,w,sc,catalog,p,code,jar,worker,keys,f,classMode,defensive,v3,support);if(v3==null&&support==null)ACTIVE.put(s,h);else MULTI.computeIfAbsent(s,ignored->new HashMap<>()).put(h.multiKey(),h);return h;
  }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return null;}
 }
 private boolean current(long now){return !closed&&registered()&&transformed()&&FiftyRegionalAdmission.runtime(server,world)&&FiftyRegionalAdmission.versions()&&world.method_8510()==now&&code.matches(runtimePermit)&&jar.matchesLoaded(catalog)&&worker.current(scope,policy(),CURVE,now)&&(defensive==null||defensive.current(scope,runtimePermit.boot(),runtimePermit.candidateRuntimeSha(),now));}
 private static String hex(UUID id){return FiftyRegionalAdmission.hex(id);}
 private static String sha(Signed x)throws GeneralSecurityException{return CorrectedOrdinarySiteCatalog.sha(x.raw());}
 static byte[] canonicalField(String domain,Map<String,Object> doc){return CorrectedCaptureBallFingerprint.canonical(new GsonBuilder().serializeNulls().create().toJsonTree(List.of(domain,doc))).getBytes(java.nio.charset.StandardCharsets.US_ASCII);}
 private Signed sign(String domain,Map<String,Object> doc,SecretKey key)throws GeneralSecurityException{byte[] raw=canonicalField(domain,doc);return new Signed(raw,ModeCaptureSpawnProof.mac(key,raw));}
 private boolean match(Signed s,String d,Map<String,Object> doc,SecretKey key)throws GeneralSecurityException{return s!=null&&Arrays.equals(s.raw(),canonicalField(d,doc))&&MessageDigest.isEqual(s.tag(),ModeCaptureSpawnProof.mac(key,s.raw()));}
 private static JsonObject json(Signed s,String domain,SecretKey key)throws GeneralSecurityException{
  if(s==null||s.raw().length<1||s.raw().length>32768||s.tag().length!=32||!MessageDigest.isEqual(s.tag(),ModeCaptureSpawnProof.mac(key,s.raw())))return null;var a=JsonParser.parseString(new String(s.raw(),java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray();return a.size()==2&&domain.equals(a.get(0).getAsString())?a.get(1).getAsJsonObject():null;
 }
 private Map<String,Object> base(long gen,class_3222 a,class_7822 session,ActorGate profile,PokemonEntity e,Pokemon mon){
  var m=new TreeMap<String,Object>();m.put("scope",scope.fields());m.put("mode",mode());m.put("policy",policy());m.put("slot",site.slot());m.put("generation",gen);if(classMode)m.put("encounterBoot",hex(runtimePermit.boot()));m.put("actor",hex(a.method_5667()));m.put("session",hex(session.comp_1085()));m.put("lead",hex(profile.lead()));m.put("entity",hex(e.method_5667()));m.put("pokemon",hex(mon.getUuid()));return m;
 }
 private Map<String,Object> base(Encounter x){var p=x.pending;return base(p.generation(),p.actor(),p.session(),p.profile(),p.target(),p.pokemon());}
 private boolean gate(ActorGate g){return g!=null&&(support!=null?g.classRole()==support.root().role()&&support.root().family().equals(g.rootFamily())&&support.root().species().equals(g.rootSpecies())&&support.root().affinity().equals(g.rootAffinity()):classMode?g.classRole()>=1&&g.classRole()<=4:g.classRole()==0)&&FiftyRegionalAdmission.real(g.lead())&&g.characterLevel()>=(v3==null&&support==null?3:site.level())&&g.characterLevel()<=10&&g.regionalMilestoneLevel()>=site.regionalFloor()&&Set.of(0,3,6,10).contains(g.regionalMilestoneLevel())&&FiftyRegionalAdmission.digest(g.profileSha())&&FiftyRegionalAdmission.digest(g.authSha())&&FiftyRegionalAdmission.digest(g.regionalSha())&&new HashSet<>(List.of(g.profileSha(),g.authSha(),g.regionalSha())).size()==3;}
 private boolean actor(Pending p,long now,boolean observer)throws ReflectiveOperationException{
  var a=p.actor();var g=worker.actor(scope,site,a,now);if(!gate(g)||!g.lead().equals(p.profile().lead())||g.characterLevel()!=p.profile().characterLevel()||g.regionalMilestoneLevel()!=p.profile().regionalMilestoneLevel()||a.field_13987!=p.handler()||a.method_45163()!=p.session()||transport.get(p.handler())!=p.channel()||!FiftyRegionalAdmission.actor(server,world,a,p.session(),p.channel())||!worker.stillActor(scope,site,a,p.profile(),g,now))return false;
  var party=Cobblemon.INSTANCE.getStorage().getParty(a);var root=party==null?null:party.get(g.lead());if(root==null||!a.method_5667().equals(party.getPlayerUUID())||!a.method_5667().equals(root.getOwnerUUID())||root.isBattleClone()||root.getCurrentHealth()<=0||root.getSpecies()==null||!classMode&&!"cobblemon:duskull".equals(root.getSpecies().getResourceIdentifier().toString())||support!=null&&!support.root().species().equals(root.getSpecies().getResourceIdentifier().toString())||PokemonSpecies.getByIdentifier(root.getSpecies().getResourceIdentifier())!=root.getSpecies()||root.getPreEvolution()!=null||root.getForm()!=root.getSpecies().getStandardForm())return false;
  if(observer)return observerNear(a);
  return Math.abs(a.method_23317()-site.bx()-.5)<=16&&Math.abs(a.method_23318()-site.by())<=8&&Math.abs(a.method_23321()-site.bz()-.5)<=16;
 }
 private boolean raw(){for(int x=(site.bx()-8)>>4;x<=(site.bx()+8)>>4;x++)for(int z=(site.bz()-8)>>4;z<=(site.bz()+8)>>4;z++)if(!world.method_8398().method_12123(x,z))return false;
  for(var list:List.of(site.floor(),site.air()))for(var c:list){var b=world.method_8320(new class_2338(c.x(),c.y(),c.z()));if(!b.method_26227().method_15769()||!c.material().equals(class_7923.field_41175.method_10221(b.method_26204()).toString()))return false;}return true;}
 private boolean shape(Pending p,boolean inserted,boolean linked){return shape(p,inserted,linked,false);}
 private boolean shape(Pending p,boolean inserted,boolean linked,boolean lethal){
  var e=p.target();var mon=p.pokemon();var associated=mon.getEntity();
  return e.getPokemon()==mon&&e.method_37908()==world&&(inserted?world.method_14190(e.method_5667())==e:world.method_14190(e.method_5667())==null)&&(linked?associated==e:associated==null||associated==e)&&(lethal?!e.method_5805()&&e.method_6032()==0f&&mon.getCurrentHealth()==0:e.method_5805()&&mon.getCurrentHealth()>0)&&!e.method_31481()&&e.getBattleId()==null&&!e.isBattling()&&!e.isBattleClone()&&!mon.isBattleClone()&&!mon.isPlayerOwned()&&!mon.isNPCOwned()&&mon.getOwnerUUID()==null&&mon.getOriginalTrainer()==null&&mon.getOriginalTrainerType()==OriginalTrainerType.NONE&&mon.getStoreCoordinates().get()==null&&mon.isUncatchable()&&e.isUncatchable()&&!mon.isAlpha()&&!mon.getShiny()&&Float.compare(mon.getScaleModifier(),1f)==0&&mon.getSpecies()!=null&&PokemonSpecies.getByIdentifier(mon.getSpecies().getResourceIdentifier())==mon.getSpecies()&&site.species().equals(mon.getSpecies().getResourceIdentifier().toString())&&mon.getForm()==mon.getSpecies().getStandardForm()&&mon.getLevel()==site.level()&&e.canWalk()&&!e.canFly()&&(defensive==null||CorrectedFieldRetaliation.current(e))&&e.method_5752().contains(MARKER)&&!e.method_5752().contains(CorrectedOrdinarySpawnHost.MARKER);
 }
 private boolean landing(Pending p,boolean inserted,boolean linked){
  var e=p.target();if(!shape(p,inserted,linked)||!raw()||Math.abs(e.method_23317()-site.bx()-.5)>.001||Math.abs(e.method_23318()-site.by())>.075||Math.abs(e.method_23321()-site.bz()-.5)>.001||!e.method_5987()||linked&&!e.method_24828())return false;
  var b=e.method_5829();if(b.field_1320-b.field_1323>site.width()+.001||b.field_1324-b.field_1321>site.width()+.001||b.field_1325-b.field_1322>site.height()+.001||!world.method_8587(e,b)||!world.method_8333(e,b,q->q instanceof class_1309&&q.method_5805()).isEmpty())return false;
  var nearby=new class_238(site.bx()-8,site.by()-8,site.bz()-8,site.bx()+9,site.by()+9,site.bz()+9);return world.method_8333(e,nearby,q->q instanceof PokemonEntity&&q.method_5805()).isEmpty()&&unique(p,inserted);
 }
 private boolean unique(Pending p,boolean present){int count=0,seen=0;for(var w:server.method_3738())for(var e:w.method_27909()){if(++count>8192)return false;if(e==p.target()){if(!present||++seen>1)return false;continue;}if(e.method_5667().equals(p.target().method_5667())||e.method_5667().equals(p.pokemon().getUuid()))return false;if(e instanceof PokemonEntity pe&&pe.getPokemon()!=null&&(pe.getPokemon().getUuid().equals(p.target().method_5667())||pe.getPokemon().getUuid().equals(p.pokemon().getUuid())))return false;}return seen==(present?1:0);}
 static boolean observerWithin(CorrectedOrdinarySiteCatalog.Site site,double x,double y,double z){return site!=null&&Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)&&Math.abs(x-site.ox()-.5)<=1.25&&Math.abs(y-site.oy())<=.5&&Math.abs(z-site.oz()-.5)<=1.25;}
 private boolean observerNear(class_3222 a){return a!=null&&a.method_37908()==world&&observerWithin(site,a.method_23317(),a.method_23318(),a.method_23321());}
 public static boolean enter(MinecraftServer s,class_3218 w,class_3222 actor,NativeFieldEntryWitness original,int t){
  if(s==null||w==null||actor==null||original==null||!s.method_18854()||s.method_3780()!=t)return false;CorrectedFieldCombatHost selected=null;
  for(var h:all(s)){if(h.encounter!=null&&h.encounter.pending.actor().method_5667().equals(actor.method_5667()))return false;if(h.world==w&&h.classMode==original.classMode()&&(h.support!=null)==original.supportMode()&&h.observerNear(actor)){if(selected!=null)return false;selected=h;}}
  if(selected==null||selected.encounter!=null||!original.consume(s,w,actor,t))return false;long now=w.method_8510();var g=selected.worker.nextGeneration(now);
  return g!=null&&selected.prepare(g,actor,original.specimen());
 }
 private boolean prepare(long generation,class_3222 actor,UUID selected){
  if(actor==null||!server.method_18854()||encounter!=null)return false;long now=world.method_8510();
  try{if(!current(now)||!worker.mayPrepare(generation,now)||generation<=0||!raw()||actor.field_13987==null||actor.method_45163()==null)return false;
   var g=worker.actor(scope,site,actor,now);if(!gate(g)||!Objects.equals(g.lead(),selected))return false;
   var props=new PokemonProperties();props.setSpecies(site.species());props.setLevel(site.level());props.setAlpha(false);props.setShiny(false);props.setScaleModifier(1f);props.setOriginalTrainerType(OriginalTrainerType.NONE);props.setCustomProperties(List.of(UncatchableProperty.INSTANCE.uncatchable()));
   var e=props.createEntity(world,null);var m=e.getPokemon();if(m==null)return false;m.setScaleModifier(1f);m.setAlpha(false);UncatchableProperty.INSTANCE.uncatchable().apply(e);e.method_5977(true);e.method_5971();e.method_5780(MARKER);if(defensive!=null&&!CorrectedFieldRetaliation.install(e))return false;e.method_5814(site.bx()+.5,site.by(),site.bz()+.5);
   var session=actor.method_45163();var channel=(class_2535)transport.get(actor.field_13987);var ids=List.of(actor.method_5667(),session.comp_1085(),g.lead(),e.method_5667(),m.getUuid(),scope.world(),scope.deployment());if(ids.stream().anyMatch(x->!FiftyRegionalAdmission.real(x))||new HashSet<>(ids).size()!=7)return false;
   var f=base(generation,actor,session,g,e,m);f.put("species",site.species());f.put("family",site.family());f.put("level",site.level());f.put("geometryWitness",site.witness());f.put("characterLevel",g.characterLevel());if(classMode)f.put("classRole",g.classRole());if(support!=null){f.put("rootFamily",g.rootFamily());f.put("rootSpecies",g.rootSpecies());f.put("rootAffinity",g.rootAffinity());}f.put("regionalMilestoneLevel",g.regionalMilestoneLevel());f.put("profileSha",g.profileSha());f.put("authSha",g.authSha());f.put("regionalSha",g.regionalSha());f.put("observed",now);f.put("actualNativePrepared",true);f.put("inserted",false);f.put("uncatchable",true);f.put("stockBattleBlocked",true);
   var receipt=sign(domain(PREPARED),f,keys.prepared());var pending=new Pending(generation,actor,session,actor.field_13987,channel,g,e,m,receipt);if(!actor(pending,now,true)||!landing(pending,false,false)||!current(now))return false;
   encounter=new Encounter(pending,now);if(!worker.publish(domain(PREPARED),receipt)){encounter.phase=Phase.QUARANTINED;return false;}return true;
  }catch(ReflectiveOperationException|GeneralSecurityException|RuntimeException|LinkageError denied){return false;}
 }
 private static Hp hp(Pending p){var e=p.target();var m=p.pokemon();float f=e.method_6032(),max=e.method_6063(),abs=e.method_6067();return Float.isFinite(f)&&f>=0&&Float.isFinite(max)&&max>=f&&max>0&&Float.isFinite(abs)&&abs>=0?new Hp(Float.floatToRawIntBits(f),Float.floatToRawIntBits(max),Float.floatToRawIntBits(abs),m.getCurrentHealth(),m.getMaxHealth()):null;}
 private static long bits(int bits){return Integer.toUnsignedLong(bits);}
 private void tick(){
  if(encounter==null||closed||!server.method_18854())return;long now=world.method_8510();var x=encounter;
  try{x.settledClassFrame=null;if(!current(now)){if(x.phase!=Phase.TERMINAL)quarantine(x);return;}var p=x.pending;
   if(x.phase==Phase.PREPARED){var signed=worker.insertion(p.generation(),sha(p.prepared()),now);if(signed==null){if(now-x.preparedAt>40)quarantine(x);return;}var doc=json(signed,domain(INSERT),keys.insert());if(doc==null){quarantine(x);return;}long due=doc.get("due").getAsLong();var expected=base(x);expected.put("preparedSha",sha(p.prepared()));expected.put("due",due);if(!match(signed,domain(INSERT),expected,keys.insert())||due<=x.preparedAt||now>due){quarantine(x);return;}if(now<due)return;
    if(!actor(p,now,true)||!landing(p,false,false)){quarantine(x);return;}x.phase=Phase.QUARANTINED;x.insertionAttempted=true;loading=p.target();saw=false;duplicate=false;boolean added=world.method_18768(p.target());loading=null;
    if(!added||!saw||duplicate||!landing(p,true,false)){quarantine(x);return;}x.inserted=now;x.phase=Phase.INSERTED;return;}
   if(x.phase==Phase.INSERTED){
    if(now<=x.inserted)return;
    // NoAI originals do not establish the stock onGround flag merely by
    // being inserted over a solid floor. Keep this exact inserted original
    // dormant while the native association is pending (strict 40t budget).
    // No bound receipt, ticket, movement activation or effect while unlinked.
    if(now-x.inserted>40||!actor(p,now,true)||!landing(p,true,false)){quarantine(x);return;}
    var originalAssociation=p.pokemon().getEntity();
    if(originalAssociation==null)return;
    if(originalAssociation!=p.target()||x.groundContactAttempted){quarantine(x);return;}
    // Single exact legal downward stock collision after complete loaded
    // geometry/identity/actor checks; never set the flag or teleport.
    x.groundContactAttempted=true;
    if(!CorrectedPopulationGroundContact.confirmField(p.target(),world,site.bx(),site.by(),site.bz())||!landing(p,true,true)){quarantine(x);return;}
    var state=hp(p);if(state==null||state.field()!=state.maximum()||state.absorption()!=0||state.pokemon()<=0||state.pokemon()!=state.pokemonMax()){quarantine(x);return;}
    var f=base(x);f.put("preparedSha",sha(p.prepared()));f.put("inserted",x.inserted);f.put("observed",now);f.put("fieldHpBits",bits(state.field()));f.put("fieldMaxHpBits",bits(state.maximum()));f.put("absorptionBits",bits(state.absorption()));f.put("pokemonHp",state.pokemon());f.put("pokemonMax",state.pokemonMax());f.put("actualNativeBound",true);f.put("actualEntityAssociation",true);f.put("uncatchable",true);f.put("stockBattleBlocked",true);
    var signed=sign(domain(BOUND),f,keys.bound());x.boundSha=sha(signed);x.last=state;x.phase=Phase.WAIT_TICKET;if(!worker.publish(domain(BOUND),signed))quarantine(x);return;}
   if(x.phase==Phase.WAIT_TICKET){if(x.ordinal>=64){quarantine(x);return;}if(!actor(p,now,false)||!shape(p,true,true)||!Objects.equals(x.last,hp(p))){quarantine(x);return;}var signed=worker.ticket(p.generation(),x.boundSha,x.ordinal+1,now);if(signed==null)return;var doc=json(signed,domain(TICKET),keys.ticket());if(doc==null){quarantine(x);return;}
    var action=UUID.fromString(doc.get("action").getAsString().replaceFirst("(.{8})(.{4})(.{4})(.{4})(.{12})","$1-$2-$3-$4-$5"));int ordinal=doc.get("ordinal").getAsInt();long issued=doc.get("issued").getAsLong(),expires=doc.get("expires").getAsLong();var expected=base(x);expected.put("action",hex(action));expected.put("ordinal",ordinal);expected.put("boundSha",x.boundSha);expected.put("issued",issued);expected.put("expires",expires);
    if(!FiftyRegionalAdmission.real(action)||!match(signed,domain(TICKET),expected,keys.ticket())||ordinal!=x.ordinal+1||ordinal>64||issued>now||expires<now||expires-issued>40){quarantine(x);return;}x.ticket=new Ticket(action,ordinal,issued,expires,sha(signed));x.ordinal=ordinal;x.phase=Phase.ACTIVE;p.target().method_5977(false);return;}
   if(x.phase==Phase.ACTIVE){if(x.frame!=null||x.ticket==null||!actor(p,now,false)||!shape(p,true,true)||!Objects.equals(x.last,hp(p))){quarantine(x);return;}
    if(now>x.ticket.expires()){var e=base(x);e.put("action",hex(x.ticket.id()));e.put("ticketSha",x.ticket.sha());e.put("boundSha",x.boundSha);e.put("observed",now);e.put("fieldHpBits",bits(x.last.field()));e.put("fieldMaxHpBits",bits(x.last.maximum()));e.put("absorptionBits",bits(x.last.absorption()));e.put("pokemonHp",x.last.pokemon());e.put("pokemonMax",x.last.pokemonMax());e.put("actualNativeReadback",true);e.put("noWriteFrame",true);e.put("noDamageEntered",true);e.put("fieldOnly",true);
     if(!worker.publish(domain(EXPIRED),sign(domain(EXPIRED),e,keys.hit()))){quarantine(x);return;}x.ticket=null;x.phase=Phase.WAIT_TICKET;return;}}
   if((x.phase==Phase.QUARANTINED||x.phase==Phase.TERMINAL)&&worker.durableRetired(p.generation(),now)&&unique(p,false)&&x.flushed)encounter=null;
  }catch(ReflectiveOperationException|GeneralSecurityException|RuntimeException|LinkageError denied){loading=null;quarantine(x);}
 }
 private void quarantine(Encounter x){
  x.phase=Phase.QUARANTINED;x.ticket=null;x.frame=null;x.settledClassFrame=null;x.lethalReceiptTick=-1;
  if("UNSTARTED".equals(x.terminal)||"DISCARDED".equals(x.terminal))return;
  if(!x.insertionAttempted&&x.inserted<0&&x.boundSha==null&&x.lastHitSha==null&&x.ordinal==0&&world.method_14190(x.pending.target().method_5667())==null&&unique(x.pending,false)){x.terminal="UNSTARTED";return;}
  if(world.method_14190(x.pending.target().method_5667())==x.pending.target()&&x.pending.target().getBattleId()==null&&!x.pending.target().isBattling()){x.pending.target().method_31472();x.terminal="DISCARDED";}
 }
 /** Physical-only identity read for character binding. Never calls the
  * profile-dependent worker.actor (which itself needs the character's room).
  * Before native BOUND the original exploration identity remains valid;
  * a retained but invalid bound encounter is unavailable, not a fallback. */
 /** Structural same-tick read-only window. No admission or write permission. */
 static boolean lethalBoundary(int writeTick,int callbackTick,boolean entered,boolean returned,boolean accepted,int beforeBits,int afterBits,int pokemonBefore,int pokemonAfter){
  return writeTick>=0&&callbackTick==writeTick&&entered&&returned&&accepted&&Float.isFinite(Float.intBitsToFloat(beforeBits))&&Float.intBitsToFloat(beforeBits)>0&&afterBits==0&&pokemonBefore>0&&pokemonAfter==0;
 }
 private boolean lethalRoom(Encounter x,int tick){
  if(x==null||x.last==null||!shape(x.pending,true,true,true))return false;
  if(x.phase==Phase.ACTIVE){
   var f=x.frame;return f!=null&&f.encounter==x&&x.ticket==f.ticket&&f.before!=null&&f.after!=null&&Objects.equals(f.before,x.last)&&Objects.equals(f.after,hp(x.pending))&&lethalBoundary(f.writeTick,tick,f.entered,f.returned,f.accepted,f.before.field(),f.after.field(),f.before.pokemon(),f.after.pokemon());
  }
  return x.phase==Phase.TERMINAL&&"KILLED".equals(x.terminal)&&x.lethalReceiptTick==tick&&x.frame==null&&x.ticket==null&&x.lastHitSha!=null&&x.last.field()==0&&x.last.pokemon()==0&&Objects.equals(x.last,hp(x.pending));
 }
 public record ProfileRoom(boolean retained,Object identity){}
 public static ProfileRoom profileRoom(MinecraftServer s,class_3222 p,int tick){
  if(s==null||p==null||!s.method_18854()||s.method_3780()!=tick)return new ProfileRoom(true,null);var h=byActor(s,p);if(h==null){return new ProfileRoom(all(s).stream().anyMatch(x->x.encounter!=null&&x.encounter.pending.actor().method_5667().equals(p.method_5667())),null);}if(h.encounter==null)return new ProfileRoom(false,null);var x=h.encounter;var a=x.pending;
  if(a.actor()!=p)return new ProfileRoom(true,null);if(x.boundSha==null)return new ProfileRoom(false,null);
  try{if(!h.current(h.world.method_8510())||x.phase==Phase.QUARANTINED||p.field_13987!=a.handler()||p.method_45163()!=a.session()||h.transport.get(a.handler())!=a.channel()||!FiftyRegionalAdmission.actor(s,h.world,p,a.session(),a.channel())||!(h.shape(a,true,true)&&x.phase!=Phase.TERMINAL||h.lethalRoom(x,tick))||Math.abs(p.method_23317()-h.site.bx()-.5)>16||Math.abs(p.method_23318()-h.site.by())>8||Math.abs(p.method_23321()-h.site.bz()-.5)>16)return new ProfileRoom(true,null);
   return new ProfileRoom(true,x);
  }catch(ReflectiveOperationException|RuntimeException|LinkageError refused){return new ProfileRoom(true,null);}
 }
 public record RoomGeometry(Object collider,double minX,double minY,double minZ,double maxX,double maxY,double maxZ){}
 /** Geometry paired only with exact original profileRoom; no worker.actor
  * call or target permission, avoiding circular unified profile/room assembly. */
 public static RoomGeometry profileGeometry(MinecraftServer s,class_3222 actor,int tick){
  var identity=profileRoom(s,actor,tick);if(identity==null||!identity.retained()||identity.identity()==null)return null;
  var h=byActor(s,actor);if(h==null||h.encounter!=identity.identity())return null;
  return new RoomGeometry(identity.identity(),h.site.bx()-16,h.site.by()-8,h.site.bz()-16,h.site.bx()+17,h.site.by()+9,h.site.bz()+17);
 }
 public static RoomGeometry room(MinecraftServer s,class_3222 actor,int t){if(s==null||actor==null||!s.method_18854()||s.method_3780()!=t)return null;var h=byActor(s,actor);if(h==null||h.encounter==null)return null;var x=h.encounter;
  try{if(!h.current(h.world.method_8510())||x.pending.actor()!=actor||x.boundSha==null||x.phase==Phase.QUARANTINED||!(h.shape(x.pending,true,true)&&x.phase!=Phase.TERMINAL||h.lethalRoom(x,t))||!h.actor(x.pending,h.world.method_8510(),false))return null;return new RoomGeometry(x,h.site.bx()-16,h.site.by()-8,h.site.bz()-16,h.site.bx()+17,h.site.by()+9,h.site.bz()+17);}catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return null;}}
 public static PokemonEntity controlled(MinecraftServer s,class_3222 actor,PokemonEntity e,int t){
  if(s==null||actor==null||e==null||!s.method_18854()||s.method_3780()!=t)return null;var h=byTarget(s,e);
  if(h==null||h.encounter==null)return null;var x=h.encounter;long now=h.world.method_8510();
  try{if(!h.current(now)||x.phase!=Phase.ACTIVE||x.ticket==null||now<x.ticket.issued()||now>x.ticket.expires()||x.pending.actor()!=actor||x.pending.target()!=e||!h.actor(x.pending,now,false)||!h.shape(x.pending,true,true)||Math.abs(e.method_23317()-h.site.bx()-.5)>8||Math.abs(e.method_23318()-h.site.by())>4||Math.abs(e.method_23321()-h.site.bz()-.5)>8||!Objects.equals(x.last,hp(x.pending)))return null;return e;}catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return null;}
 }
 /** Read-only original live class-field movement scope, explicitly Mage
  * only, no exploration/dungeon/Guardian/Priest or postlethal movement. */
 public static RoomGeometry classMovementRoom(MinecraftServer s,class_3222 actor,int t){
  if(s==null||actor==null||!s.method_18854()||s.method_3780()!=t)return null;var h=byActor(s,actor);if(h==null||!h.classMode||h.support!=null||h.encounter==null)return null;var x=h.encounter;
  if(x.pending.actor()!=actor||x.pending.profile().classRole()!=4||x.frame!=null||x.boundSha==null||x.last==null||!(x.phase==Phase.ACTIVE||x.phase==Phase.WAIT_TICKET)||!h.shape(x.pending,true,true)||!Objects.equals(x.last,hp(x.pending))||Math.abs(x.pending.target().method_23317()-h.site.bx()-.5)>8||Math.abs(x.pending.target().method_23318()-h.site.by())>4||Math.abs(x.pending.target().method_23321()-h.site.bz()-.5)>8)return null;
  return room(s,actor,t);
 }
 public static CorrectedSupportFieldCatalog.Root supportRoot(MinecraftServer s,class_3222 actor,int t){
  if(s==null||actor==null||!s.method_18854()||s.method_3780()!=t)return null;var h=byActor(s,actor);return h!=null&&h.support!=null&&room(s,actor,t)!=null?h.support.root():null;
 }
 /** Same original successful class receipt, surviving target only, read-only
  * for already accepted post-contact effects. Never a damage permit. */
 public static boolean observedClassTarget(MinecraftServer s,class_3222 actor,PokemonEntity target,int t){
  if(s==null||actor==null||target==null||!s.method_18854()||s.method_3780()!=t)return false;var h=byTarget(s,target);if(h==null||!h.classMode||h.encounter==null)return false;var x=h.encounter;var f=x.settledClassFrame;
  return x.phase==Phase.WAIT_TICKET&&f!=null&&f.classAction!=null&&f.classAction.actor()==actor&&f.classAction.target()==target&&f.accepted&&f.before!=null&&f.after!=null&&Float.intBitsToFloat(f.after.field())>0&&Float.intBitsToFloat(f.after.field())<Float.intBitsToFloat(f.before.field())&&h.shape(x.pending,true,true)&&retainedClass(new Permit(h,f),f.classAction);
 }
 public static boolean classEffectTarget(MinecraftServer s,class_3222 actor,PokemonEntity target,int t){
  if(s==null||actor==null||target==null||!s.method_18854()||s.method_3780()!=t)return false;var h=byTarget(s,target);if(h==null||!h.classMode||h.encounter==null)return false;var x=h.encounter;long now=h.world.method_8510();
  try{return (x.phase==Phase.WAIT_TICKET||x.phase==Phase.ACTIVE)&&x.boundSha!=null&&x.lastHitSha!=null&&x.pending.actor()==actor&&x.pending.target()==target&&h.current(now)&&h.actor(x.pending,now,false)&&h.shape(x.pending,true,true)&&Objects.equals(x.last,hp(x.pending))&&Math.abs(target.method_23317()-h.site.bx()-.5)<=8&&Math.abs(target.method_23318()-h.site.by())<=4&&Math.abs(target.method_23321()-h.site.bz()-.5)<=8;}catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return false;}
 }
 /** Admission must leave enough of the saved-clock permit for the whole native cast. */
 public static boolean availableFor(MinecraftServer s,class_3222 actor,PokemonEntity e,int tick,int duration){
  if(duration<1||duration>40||controlled(s,actor,e,tick)!=e)return false;var h=byTarget(s,e);return h!=null&&h.encounter.ticket.expires()-h.world.method_8510()>=duration;
 }
 public static Permit reserve(MinecraftServer s,class_3222 actor,PokemonEntity e,class_1282 source,float amount,NativeFieldActionWitness witness,int tick){
  if(controlled(s,actor,e,tick)!=e||witness==null||!witness.current(s,(class_3218)actor.method_37908(),actor,e,amount,tick)||source==null||source.method_5526()!=actor||source.method_5529()!=actor||!source.method_49708(class_8111.field_42320)||!Float.isFinite(amount)||amount<=0)return null;
  var h=byTarget(s,e);var x=h.encounter;if(h.classMode||x.frame!=null||!witness.specimen().equals(x.pending.profile().lead())||witness.level()!=x.pending.profile().characterLevel()||!CURVE.equals(witness.curve()))return null;
  var f=new WriteFrame(x,x.ticket,witness,null,null,source,amount,hp(x.pending),tick);x.frame=f;return new Permit(h,f);
 }
 public static boolean retained(Permit p,int tick){if(p==null)return false;var h=p.host;var f=p.frame;var x=f.encounter;return h.encounter==x&&x.frame==f&&f.writeTick==tick&&x.phase==Phase.ACTIVE&&x.ticket==f.ticket&&h.current(h.world.method_8510())&&(f.supportAction!=null?f.supportAction.current(h.server,h.world,x.pending.actor(),x.pending.target(),f.source,f.amount,tick):f.classAction!=null?f.classAction.retainedDispatch(h.server,h.world,tick):f.witness.current(h.server,h.world,x.pending.actor(),x.pending.target(),f.amount,tick));}
 public static Permit reserveClass(MinecraftServer s,class_3222 actor,ClassFieldAction original){
  if(s==null||actor==null||original==null||original.actor()!=actor||!(actor.method_37908() instanceof class_3218 w)||controlled(s,actor,original.target(),original.tick())!=original.target()||!original.current(s,w,original.tick()))return null;
  var h=byTarget(s,original.target());var x=h.encounter;var src=original.source();float amount=original.amount();double exact=original.nominalMilliDamage()/1000.0;float expected=(float)exact;if(expected>exact)expected=Math.nextDown(expected);
  if(!h.classMode||h.support!=null||x.frame!=null||x.pending.profile().classRole()!=original.role()||original.baseMilliB()!=1000+125*(x.pending.profile().characterLevel()-1)||original.gearPowerBps()<0||original.gearPowerBps()>1200||src==null||src.method_5526()!=actor||src.method_5529()!=actor||!src.method_49708(class_8111.field_42320)||!Float.isFinite(amount)||amount<=0||amount!=expected)return null;
  var f=new WriteFrame(x,x.ticket,null,original,null,src,amount,hp(x.pending),original.tick());x.frame=f;return new Permit(h,f);
 }
 public static boolean retainedClass(Permit p,ClassFieldAction original){
  if(p==null||original==null||p.frame.classAction!=original)return false;var h=p.host;var f=p.frame;var x=f.encounter;int t=original.tick();
  return h.classMode&&(retained(p,t)||h.encounter==x&&x.settledClassFrame==f&&f.writeTick==t&&h.current(h.world.method_8510())&&original.retainedDispatch(h.server,h.world,t)&&x.lastHitSha!=null&&Objects.equals(x.last,f.after)&&Objects.equals(x.last,hp(x.pending))&&(x.phase==Phase.WAIT_TICKET||x.phase==Phase.TERMINAL&&x.lethalReceiptTick==t));
 }
 public static boolean settleClass(Permit p,ClassFieldAction original,boolean accepted,float before,float after,float absBefore,float absAfter){
  if(p==null||original==null||p.frame.classAction!=original||!retained(p,original.tick()))return false;var h=p.host;var f=p.frame;var x=f.encounter;var a=f.after;var b=f.before;
  try{if(!h.classMode||!f.entered||!f.returned||a==null||b==null||accepted!=f.accepted||a.maximum()!=b.maximum()||a.pokemonMax()!=b.pokemonMax()||Float.floatToRawIntBits(before)!=b.field()||Float.floatToRawIntBits(after)!=a.field()||Float.floatToRawIntBits(absBefore)!=b.absorption()||Float.floatToRawIntBits(absAfter)!=a.absorption()||!Objects.equals(a,hp(x.pending))){h.quarantine(x);return false;}
   var doc=h.base(x);doc.put("action",hex(f.ticket.id()));doc.put("ticketSha",f.ticket.sha());doc.put("boundSha",x.boundSha);doc.put("fieldBeforeBits",bits(b.field()));doc.put("fieldAfterBits",bits(a.field()));doc.put("fieldMaxHpBits",bits(a.maximum()));doc.put("absBeforeBits",bits(b.absorption()));doc.put("absAfterBits",bits(a.absorption()));doc.put("operandBits",bits(Float.floatToRawIntBits(f.amount)));doc.put("pokemonBefore",b.pokemon());doc.put("pokemonAfter",a.pokemon());doc.put("pokemonMax",a.pokemonMax());doc.put("accepted",accepted);doc.put("observed",h.world.method_8510());doc.put("skill",original.skill());doc.put("baseCurve",CURVE);doc.put("baseMilliB",original.baseMilliB());doc.put("nominalMilliDamage",original.nominalMilliDamage());doc.put("bonusPct",original.bonusPct());doc.put("gearPowerBps",original.gearPowerBps());doc.put("source","player_attack");doc.put("actualNativeReadback",true);doc.put("fieldOnly",true);doc.put("battleHpProven",false);doc.put("captureWeakeningProven",false);doc.put("persistentPokemonHpProven",false);
   String domain=h.domain(HIT);var signed=h.sign(domain,doc,h.keys.hit());x.last=a;x.lastHitSha=sha(signed);x.frame=null;x.ticket=null;if(a.field()==0&&a.pokemon()==0){x.phase=Phase.TERMINAL;x.terminal="KILLED";}else x.phase=Phase.WAIT_TICKET;
   if(!h.worker.publish(domain,signed)){h.quarantine(x);return false;}x.settledClassFrame=f;if(accepted&&(Float.intBitsToFloat(a.field())<Float.intBitsToFloat(b.field())||Float.intBitsToFloat(a.absorption())<Float.intBitsToFloat(b.absorption())))x.provoked=true;if(x.phase==Phase.TERMINAL)x.lethalReceiptTick=original.tick();return true;
  }catch(GeneralSecurityException|RuntimeException|LinkageError denied){h.quarantine(x);return false;}
 }
 public static Permit reserveSupport(MinecraftServer s,NativeSupportFieldActionWitness original){
  if(s==null||original==null||original.actor()==null||!(original.actor().method_37908() instanceof class_3218 w)||controlled(s,original.actor(),original.target(),original.tick())!=original.target()||!original.current(s,w,original.actor(),original.target(),original.source(),original.amount(),original.tick()))return null;
  var h=byTarget(s,original.target());var x=h.encounter;var r=h.support==null?null:h.support.root();
  if(r==null||x.frame!=null||r.role()!=original.role()||!r.family().equals(original.family())||!r.species().equals(original.species())||!r.affinity().equals(original.affinity())||!r.skill().equals(original.skill())||!x.pending.profile().lead().equals(original.specimen())||x.pending.profile().characterLevel()!=original.level()||original.baseMilliB()!=1000+125*(original.level()-1)||original.nominalMilliDamage()!=original.baseMilliB()*r.percent()/100)return null;
  var f=new WriteFrame(x,x.ticket,null,null,original,original.source(),original.amount(),hp(x.pending),original.tick());x.frame=f;return new Permit(h,f);
 }
 public static boolean retainedSupport(Permit p,NativeSupportFieldActionWitness original){return p!=null&&original!=null&&p.frame.supportAction==original&&retained(p,original.tick());}
 public static boolean settleSupport(Permit p,NativeSupportFieldActionWitness original,NativeSupportFieldActionWitness.Readback evidence,boolean accepted){
  if(evidence==null||!retainedSupport(p,original))return false;var h=p.host;var f=p.frame;var x=f.encounter;var a=f.after;var b=f.before;
  try{if(h.support==null||!f.entered||!f.returned||a==null||b==null||accepted!=f.accepted||a.maximum()!=b.maximum()||a.pokemonMax()!=b.pokemonMax()||!evidence.same(original,x.pending.target(),h.world,original.tick(),Float.intBitsToFloat(b.field()),Float.intBitsToFloat(a.field()),Float.intBitsToFloat(b.absorption()),Float.intBitsToFloat(a.absorption()),b.pokemon(),a.pokemon())||!Objects.equals(a,hp(x.pending))){h.quarantine(x);return false;}
   var doc=h.base(x);doc.put("action",hex(f.ticket.id()));doc.put("ticketSha",f.ticket.sha());doc.put("boundSha",x.boundSha);doc.put("fieldBeforeBits",bits(b.field()));doc.put("fieldAfterBits",bits(a.field()));doc.put("fieldMaxHpBits",bits(a.maximum()));doc.put("absBeforeBits",bits(b.absorption()));doc.put("absAfterBits",bits(a.absorption()));doc.put("operandBits",bits(Float.floatToRawIntBits(f.amount)));doc.put("pokemonBefore",b.pokemon());doc.put("pokemonAfter",a.pokemon());doc.put("pokemonMax",a.pokemonMax());doc.put("accepted",accepted);doc.put("observed",h.world.method_8510());doc.put("skill",original.skill());doc.put("baseCurve",CURVE);doc.put("baseMilliB",original.baseMilliB());doc.put("nominalMilliDamage",original.nominalMilliDamage());doc.put("source","player_attack");doc.put("actualNativeReadback",true);doc.put("fieldOnly",true);doc.put("battleHpProven",false);doc.put("captureWeakeningProven",false);doc.put("persistentPokemonHpProven",false);
   String domain=h.domain(HIT);var signed=h.sign(domain,doc,h.keys.hit());x.last=a;x.lastHitSha=sha(signed);x.frame=null;x.ticket=null;if(a.field()==0&&a.pokemon()==0){x.phase=Phase.TERMINAL;x.terminal="KILLED";}else x.phase=Phase.WAIT_TICKET;
   if(!h.worker.publish(domain,signed)){h.quarantine(x);return false;}if(x.phase==Phase.TERMINAL)x.lethalReceiptTick=original.tick();return true;
  }catch(GeneralSecurityException|RuntimeException|LinkageError denied){h.quarantine(x);return false;}
 }
 /** Called at real PokemonEntity.damage HEAD. Marker-only orphans fail closed even if the field host isn't mounted. */
 public static boolean allowDamage(PokemonEntity e,class_1282 source,float amount){
  if(e==null||!e.method_5752().contains(MARKER))return true;if(!(e.method_37908() instanceof class_3218 w))return false;var s=w.method_8503();var h=byTarget(s,e);if(h==null||h.encounter==null||!s.method_18854())return false;
  var x=h.encounter;var f=x.frame;int tick=s.method_3780();if(f==null||f.entered||f.returned||f.source!=source||f.amount!=amount||x.pending.target()!=e||!retained(new Permit(h,f),tick)||!Objects.equals(f.before,hp(x.pending)))return false;
  f.entered=true;return true;
 }
 public static void damageReturned(PokemonEntity e,class_1282 source,float amount,boolean accepted){
  if(e==null||!e.method_5752().contains(MARKER)||!(e.method_37908() instanceof class_3218 w))return;var h=byTarget(w.method_8503(),e);if(h==null||h.encounter==null)return;
  var x=h.encounter;var f=x.frame;if(f==null||!f.entered||f.returned||f.source!=source||f.amount!=amount||x.pending.target()!=e)return;f.after=hp(x.pending);f.accepted=accepted;f.returned=true;
 }
 public static boolean settle(Permit p,NativeFieldActionWitness.FieldProof evidence,boolean accepted,int tick){
  if(p==null||p.frame.classAction!=null||p.frame.supportAction!=null||evidence==null||!retained(p,tick))return false;var h=p.host;var f=p.frame;var x=f.encounter;var a=f.after;var b=f.before;
  try{if(!f.entered||!f.returned||a==null||b==null||accepted!=f.accepted||a.maximum()!=b.maximum()||a.pokemonMax()!=b.pokemonMax()||!evidence.same(f.witness,x.pending.target(),h.world,tick,Float.intBitsToFloat(b.field()),Float.intBitsToFloat(a.field()),Float.intBitsToFloat(b.absorption()),Float.intBitsToFloat(a.absorption()),b.pokemon(),a.pokemon())){h.quarantine(x);return false;}
   var doc=h.base(x);doc.put("action",hex(f.ticket.id()));doc.put("ticketSha",f.ticket.sha());doc.put("boundSha",x.boundSha);doc.put("fieldBeforeBits",bits(b.field()));doc.put("fieldAfterBits",bits(a.field()));doc.put("fieldMaxHpBits",bits(a.maximum()));doc.put("absBeforeBits",bits(b.absorption()));doc.put("absAfterBits",bits(a.absorption()));doc.put("operandBits",bits(Float.floatToRawIntBits(f.amount)));doc.put("pokemonBefore",b.pokemon());doc.put("pokemonAfter",a.pokemon());doc.put("pokemonMax",a.pokemonMax());doc.put("accepted",accepted);doc.put("observed",h.world.method_8510());doc.put("skill",f.witness.skill());doc.put("baseCurve",f.witness.curve());doc.put("baseMilliB",f.witness.baseMilliB());doc.put("nominalMilliDamage",f.witness.nominalMilliDamage());doc.put("source","player_attack");doc.put("actualNativeReadback",true);doc.put("fieldOnly",true);doc.put("battleHpProven",false);doc.put("captureWeakeningProven",false);doc.put("persistentPokemonHpProven",false);
   var signed=h.sign(HIT,doc,h.keys.hit());x.last=a;x.lastHitSha=sha(signed);x.frame=null;x.ticket=null;if(a.field()==0&&a.pokemon()==0){x.phase=Phase.TERMINAL;x.terminal="KILLED";}else x.phase=Phase.WAIT_TICKET;
   if(!h.worker.publish(HIT,signed)){h.quarantine(x);return false;}if(x.phase==Phase.TERMINAL)x.lethalReceiptTick=tick;return true;
  }catch(GeneralSecurityException|RuntimeException|LinkageError denied){h.quarantine(x);return false;}
 }
 /** Exact stock Cobblemon retaliation only; orphan marked entities may not
  * attack a foreign player, mob, pet or NPC. Independent worker ack is
  * required before the first native defensive melee. */
 public static boolean allowMelee(PokemonEntity original,class_1297 target){
  if(original==null||!original.method_5752().contains(MARKER))return true;if(!(target instanceof class_3222 actor)||!CorrectedFieldRetaliation.originalStockMelee())return false;
  return exactRetaliation(original,actor);
 }
 /** Same original signed defensive entity's actual native stock melee damage
  * call stack; read-only proof, no activation or permission. */
 public static boolean retaliationDamageWitness(PokemonEntity original,class_3222 actor){return original!=null&&original.method_5752().contains(MARKER)&&actor!=null&&CorrectedFieldRetaliation.originalStockMeleeDamage()&&exactRetaliation(original,actor);}
 private static boolean exactRetaliation(PokemonEntity original,class_3222 actor){
  if(!(original.method_37908() instanceof class_3218 w)||actor.method_37908()!=w)return false;var s=w.method_8503();var h=byTarget(s,original);if(h==null||!h.classMode||h.defensive==null||h.encounter==null||!s.method_18854())return false;var x=h.encounter;int t=s.method_3780();long now=w.method_8510();
  return x.provoked&&x.lastHitSha!=null&&x.pending.actor()==actor&&x.pending.target()==original&&CorrectedFieldRetaliation.current(original)&&classEffectTarget(s,actor,original,t)&&h.worker.durableHit(x.pending.generation(),x.boundSha,x.lastHitSha,now)&&original.method_18868().method_18904(class_4140.field_22355).orElse(null)==actor;
 }
 public static boolean blockBattle(BattleChallengePacket packet,MinecraftServer s,class_3222 a){if(packet==null||s==null||a==null||!s.method_18854())return false;var e=a.method_37908().method_8469(packet.getTargetedEntityId());return e instanceof PokemonEntity p&&p.method_5752().contains(MARKER);}
 public static void flushed(class_3218 w,boolean flush,boolean disabled){
  if(w==null||!flush||disabled||!nativeFlushPath())return;for(var h:all(w.method_8503()))if(h.world==w&&h.encounter!=null&&h.server.method_18854())flushOne(h,w);
 }
 private static void flushOne(CorrectedFieldCombatHost h,class_3218 w){var x=h.encounter;long now=w.method_8510();
  try{if(!h.current(now)||x.lastFlushTick==now||x.terminal==null||!h.unique(x.pending,false))return;
   boolean unstarted="UNSTARTED".equals(x.terminal);if(unstarted?(x.insertionAttempted||x.inserted>=0||x.boundSha!=null||x.lastHitSha!=null||x.ordinal!=0):!x.pending.target().method_31481())return;
   var durable=h.worker.durableTerminal(x.pending.generation(),x.terminal,now);
   if(durable==null||"KILLED".equals(x.terminal)!=durable.verifiedLethal()||durable.verifiedLethal()&&(!Objects.equals(x.boundSha,durable.boundSha())||!Objects.equals(x.lastHitSha,durable.lastHitSha()))||unstarted&&(durable.boundSha()!=null||durable.lastHitSha()!=null))return;
   var f=h.base(x);if(unstarted){f.put("preparedSha",sha(x.pending.prepared()));f.put("nativeInsertionNeverAttempted",true);}else{f.put("boundSha",durable.boundSha());f.put("lastHitSha",durable.lastHitSha());}
   f.put("reason",x.terminal);f.put("observed",now);f.put("flushTick",now);f.put("boot",hex(h.runtimePermit.boot()));f.put("actualRemoval",!unstarted);f.put("explicitFlush",true);f.put("loadedAbsence",true);
   String domain=h.domain(unstarted?UNSTARTED_FLUSH:FLUSH);if(h.worker.publish(domain,h.sign(domain,f,h.keys.flush()))){x.flushed=true;x.lastFlushTick=now;}
  }catch(GeneralSecurityException|RuntimeException|LinkageError ignored){}
 }
 private static boolean nativeFlushPath(){return StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE).walk(s->{var f=s.limit(24).toList();for(int i=0;i<f.size();i++)if(f.get(i).getDeclaringClass()==class_3218.class&&f.get(i).getMethodName().equals("method_14176")&&f.get(i).getDescriptor().equals("(Lnet/minecraft/class_3536;ZZ)V"))return i+1<f.size()&&f.get(i+1).getDeclaringClass()==MinecraftServer.class&&f.get(i+1).getMethodName().equals("method_3723")&&f.get(i+1).getDescriptor().equals("(ZZZ)Z");return false;});}
 @Override public void close(){if(server.method_18854()){closed=true;if(v3==null&&support==null)ACTIVE.remove(server,this);else{var m=MULTI.get(server);if(m!=null){m.remove(multiKey(),this);if(m.isEmpty())MULTI.remove(server,m);}}if(encounter!=null&&encounter.phase!=Phase.TERMINAL)quarantine(encounter);}}
}
