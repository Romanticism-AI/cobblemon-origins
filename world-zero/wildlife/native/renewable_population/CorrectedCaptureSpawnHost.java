package origins.nativeproof;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.*;
import com.cobblemon.mod.common.pokemon.properties.UncatchableProperty;
import java.security.*;
import java.lang.reflect.Field;
import java.util.*;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Corrected only exact forty physical capture-only candidate spawn producer. No mount
 * by default, no historical generation adoption, one real ENTITY_LOAD attempt,
 * wait for real stock active association before independently durable bound. */
public final class CorrectedCaptureSpawnHost implements AutoCloseable{
 public static final String MARKER="origins_corrected_capture_only_v1";
 static final String PREPARED="ORIGINS-STAGE33-CORRECTED-CAPTURE-PREPARED-V1",GEN="ORIGINS-STAGE33-CORRECTED-CAPTURE-GENERATION-V1";
 public record Gate(int characterLevel,int regionalMilestoneLevel,String profileProofSha,String authProofSha,String regionalProofSha){}
 public record PaidReservation(CorrectedOriginScope scope,String slot,long generation,UUID actor,UUID session,UUID reservation,String paidBallProofSha,String unitFingerprint,String ballItem,long observed,long expires,byte[] tag){
  public PaidReservation{tag=tag==null?null:tag.clone();}public byte[] tag(){return tag==null?null:tag.clone();}
  public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-CAPTURE-PAID-RESERVATION-V1",Map.ofEntries(Map.entry("scope",CorrectedCaptureNativeObserver.modeScope(scope)),Map.entry("slot",slot),Map.entry("generation",generation),Map.entry("actor",hex(actor)),Map.entry("session",hex(session)),Map.entry("ballReservation",hex(reservation)),Map.entry("paidBallProofSha",paidBallProofSha),Map.entry("unitFingerprint",unitFingerprint),Map.entry("ballItem",ballItem),Map.entry("observed",observed),Map.entry("expires",expires))));}
  boolean exact(CorrectedOriginScope s,String slot,long gen,UUID owner,UUID session,long now,SecretKey key){try{return scope!=null&&scope.exact()&&scope.equals(s)&&this.slot.equals(slot)&&generation==gen&&gen>0&&actor.equals(owner)&&this.session.equals(session)&&FiftyRegionalAdmission.real(reservation)&&new HashSet<>(List.of(actor,session,reservation,scope.world(),scope.deployment())).size()==5&&FiftyRegionalAdmission.digest(paidBallProofSha)&&FiftyRegionalAdmission.digest(unitFingerprint)&&"cobblemon:poke_ball".equals(ballItem)&&observed<=now&&now<=expires&&expires-observed<=1200&&ModeCaptureSpawnProof.authentic(key,payload(),tag);}catch(Exception denied){return false;}}
 }
 public interface Host{
  default boolean current(CorrectedOriginScope scope,MinecraftServer s,class_3218 w,long now){return false;}
  /** Independent current selected character and exact selected milestone evidence. */
  default Gate gate(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,class_3222 a,long now){return null;}
  default boolean stillGate(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,Gate original,Gate current,long now){return false;}
  default boolean persistentCustody(){return false;}
  /** Shared corrected physical slot fence with capture-only lane; no old alias. */
  default boolean canPrepare(CorrectedOriginScope scope,String slot,long generation,long now){return false;}
  default PaidReservation paidReservation(CorrectedOriginScope scope,String slot,long generation,class_3222 actor,long now){return null;}
  default boolean selectedPaidBall(PaidReservation paid,class_3222 actor,int selected,class_1799 stack,long now){return false;}
  default CorrectedCaptureNativeObserver.Seat currentPaidSeat(Bound bound,class_3222 actor,long now){return null;}
  default byte[] witnessTag(CorrectedCaptureNativeObserver.Seat seat){return null;}
  default boolean exactModeScope(CorrectedOriginScope scope,CorrectedCaptureNativeObserver.Seat seat,long now){return false;}
  default boolean paidThrowPlanExact(CorrectedCaptureNativeObserver.Seat q,class_3222 actor,CorrectedOwnerPermit.Plan expected,int selected,class_1799 stack,String unit,long tick){return false;}
  default boolean paidReturnPlanExact(CorrectedCaptureNativeObserver.Seat q,class_3222 actor,class_1542 actual,CorrectedOwnerPermit.Plan expected,String unit,long tick){return false;}
  default CorrectedNativeOwnerFence.WriteToken claimNativeThrow(CorrectedCaptureNativeObserver.Seat q,class_3222 actor,int selected,class_1799 stack,long tick){return null;}
  default boolean retainsNativeThrow(CorrectedCaptureNativeObserver.Seat q,class_3222 actor,CorrectedNativeOwnerFence.WriteToken token,long tick){return false;}
  default void quarantineNativeClaim(CorrectedNativeOwnerFence.WriteToken token){}
  default CorrectedCaptureOwnedRoster pendingOwnedRoster(CorrectedOriginScope scope,long now){return null;}
  default void paidDebit(CorrectedCaptureNativeObserver.PaidDebitToken token,CorrectedNativeOwnerFence.WriteToken claim){}
  default void outcome(CorrectedCaptureNativeObserver.Token token){}
  default CorrectedNativeOwnerFence.WriteToken claimNativeReturn(CorrectedCaptureNativeObserver.Seat q,class_3222 actor,class_1542 actual,long tick){return null;}
  default boolean retainsNativeReturn(CorrectedCaptureNativeObserver.Seat q,class_3222 actor,CorrectedNativeOwnerFence.WriteToken token,long tick){return false;}
  default void missedPickup(CorrectedCaptureNativeObserver.MissToken token,CorrectedNativeOwnerFence.WriteToken claim){}
  default void missedDropOffer(CorrectedCaptureNativeObserver.DropOffer token){}
  default void failedRemoval(CorrectedCaptureNativeObserver.RemovalToken token){}
  default void missRemoval(CorrectedCaptureNativeObserver.MissRemovalToken token){}
  default void onlineStore(CorrectedCaptureOnlineStoreWitness.Token token){}
  default void prepared(Prepared p){}
  default boolean durablePrepared(Prepared p,long now){return false;}
  default CorrectedCaptureInsertionPermit insertionPermit(Prepared p,long now){return null;}
  default void bound(Bound b){}
  default boolean durableBound(Bound b,long now){return false;}
  default boolean durableRetired(Bound b,long now){return false;}
  default void uncertain(Prepared p){}
 }
 public static final class Prepared{
  private final CorrectedOriginScope scope;private final CorrectedOrdinarySiteCatalog.Site site;private final long generation,tick,day;private final UUID entity,pokemon,actor,session;private final Gate gate;private final PaidReservation paid;private final String keyPin;private final byte[] raw;
  private Prepared(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site h,long gen,long tick,long day,UUID e,UUID p,UUID a,UUID s,Gate gate,PaidReservation paid,String keyPin){scope=sc;site=h;generation=gen;this.tick=tick;this.day=day;entity=e;pokemon=p;actor=a;session=s;this.gate=gate;this.paid=paid;this.keyPin=keyPin;var f=base(this);f.put("observed",tick);f.put("dayTime",day);f.put("actor",hex(actor));f.put("session",hex(session));f.put("characterLevel",gate.characterLevel());f.put("regionalMilestoneLevel",gate.regionalMilestoneLevel());f.put("profileProofSha",gate.profileProofSha());f.put("authProofSha",gate.authProofSha());f.put("regionalProofSha",gate.regionalProofSha());raw=FiftyRegionalAdmission.canonical(List.of(PREPARED,f));}
  public String slot(){return site.slot();}public PaidReservation paid(){return paid;}public UUID entity(){return entity;}public UUID pokemon(){return pokemon;}public UUID actor(){return actor;}public UUID session(){return session;}public long generation(){return generation;}public long tick(){return tick;}public byte[] payload(){return raw.clone();}
  public String sha()throws GeneralSecurityException{return CorrectedOrdinarySiteCatalog.sha(raw);}
  public byte[] seal(SecretKey key)throws GeneralSecurityException{return sealRaw(raw,key,keyPin);}
 }
 public static final class Bound{
  private final Prepared p;private final long inserted,tick;private final String keyPin;private final byte[] raw;
  private Bound(Prepared p,long inserted,long tick,String keyPin)throws GeneralSecurityException{this.p=p;this.inserted=inserted;this.tick=tick;this.keyPin=keyPin;var f=base(p);f.put("observed",tick);f.put("preparedSha",p.sha());f.put("insertedTick",inserted);f.put("insertionProofSha",CorrectedOrdinarySiteCatalog.sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-CORRECTED-ACTUAL-ENTITY-LOAD-LATER-STOCK-TICK-V1",p.sha(),inserted,tick,hex(p.entity),hex(p.pokemon)))));raw=FiftyRegionalAdmission.canonical(List.of(GEN,f));}
  public Prepared prepared(){return p;}public long inserted(){return inserted;}public long tick(){return tick;}public byte[] payload(){return raw.clone();}
  public String sha()throws GeneralSecurityException{return CorrectedOrdinarySiteCatalog.sha(raw);}
  public byte[] seal(SecretKey key)throws GeneralSecurityException{return sealRaw(raw,key,keyPin);}
 }
 private static TreeMap<String,Object> base(Prepared p){var f=new TreeMap<String,Object>();f.put("scope",CorrectedCaptureNativeObserver.modeScope(p.scope));f.put("slot",p.site.slot());f.put("generation",p.generation);f.put("entity",hex(p.entity));f.put("pokemon",hex(p.pokemon));f.put("species",p.site.species());f.put("family",p.site.family());f.put("realm",p.site.realm());f.put("level",p.site.level());f.put("region",p.site.region());f.put("witness",p.site.witness());f.put("mode","capture-only-v2");f.put("retentionProofSha",p.site.retention());f.put("ballReservation",hex(p.paid.reservation()));f.put("paidBallProofSha",p.paid.paidBallProofSha());f.put("unitFingerprint",p.paid.unitFingerprint());f.put("ballItem",p.paid.ballItem());return f;}
 private static String hex(UUID u){return FiftyRegionalAdmission.hex(u);}
 private static byte[] sealRaw(byte[] raw,SecretKey key,String pin)throws GeneralSecurityException{if(!ModeCaptureSpawnProof.key(key)||!CorrectedOrdinarySiteCatalog.sha(key.getEncoded()).equals(pin))throw new GeneralSecurityException("independent corrected native signer required");return ModeCaptureSpawnProof.mac(key,raw);}
 private record Pending(Prepared p,PokemonEntity entity,Pokemon pokemon,class_3222 actor,class_7822 session,class_3244 handler,class_2535 channel){}
 private record Inserted(Pending pending,long tick){}
 private record Retained(Pending pending,Bound bound){}
 public record Original(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,long generation,PokemonEntity entity,Pokemon pokemon,Bound bound){}
 private static final Map<MinecraftServer,CorrectedCaptureSpawnHost> ACTIVE=new IdentityHashMap<>();private static final Map<MinecraftServer,CorrectedCaptureOwnedRoster> LAST_CUSTODY=new IdentityHashMap<>();private static boolean hooks,hooksPoisoned;
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final CorrectedOrdinarySiteCatalog catalog;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43RuntimeCodeWitness.Witness code;private final Full43NativeInventory.Witness files;private final CorrectedNativeSpeciesJarWitness.Witness jar;private final Host host;private final String preparedPin,generationPin;private final Field transport;private final SecretKey stageKey,witnessKey,ballKey;private final Map<String,CorrectedCaptureNativeObserver> observers=new HashMap<>();
 private final Map<String,Pending> prepared=new HashMap<>();private final Map<String,Inserted> inserted=new HashMap<>();private final Map<String,Retained> awaiting=new HashMap<>(),active=new HashMap<>();private final Map<String,Long> consumed=new HashMap<>();
 private PokemonEntity loading;private boolean saw,duplicate,closed;
 private CorrectedCaptureSpawnHost(MinecraftServer s,class_3218 w,CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog c,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness cw,Full43NativeInventory.Witness files,CorrectedNativeSpeciesJarWitness.Witness jar,Host h,String pp,String gp,Field f,SecretKey stage,SecretKey witness,SecretKey ball){server=s;world=w;this.scope=scope;catalog=c;permit=p;code=cw;this.files=files;this.jar=jar;host=h;preparedPin=pp;generationPin=gp;transport=f;stageKey=stage;witnessKey=witness;ballKey=ball;}
 public static synchronized CorrectedCaptureSpawnHost armPrivate(boolean explicit,MinecraftServer s,class_3218 w,CorrectedOrdinarySiteCatalog catalog,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness code,Full43NativeInventory.Witness files,CorrectedNativeSpeciesJarWitness.Witness jar,Host h,String preparedPin,String generationPin,SecretKey stageKey,SecretKey witnessKey,SecretKey ballKey){
  if(!CorrectedPopulationTemperament.transformed()||!explicit||s==null||w==null||catalog==null||catalog.slots().size()!=40||p==null||code==null||files==null||jar==null||h==null||!code.matches(p)||!code.matchesActualClassOrigin(CorrectedCaptureSpawnHost.class)||!code.matchesActualClassOrigin(CorrectedPopulationGroundContact.class)||!code.matchesActualClassOrigin(CorrectedPopulationTemperament.class)||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||!FiftyRegionalAdmission.digest(preparedPin)||!FiftyRegionalAdmission.digest(generationPin)||preparedPin.equals(generationPin)||!ModeCaptureSpawnHost.transformed()||!CorrectedCaptureOnlineStoreWitness.transformed()||!ModeCaptureSpawnProof.distinct(stageKey,witnessKey,ballKey)||ACTIVE.containsKey(s)||hooksPoisoned||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,p)==null)return null;
  try{
   if(!jar.matchesLoaded(catalog)||new HashSet<>(List.of(preparedPin,generationPin,ModeCaptureSpawnProof.serial(stageKey.getEncoded()),ModeCaptureSpawnProof.serial(witnessKey.getEncoded()),ModeCaptureSpawnProof.serial(ballKey.getEncoded()))).size()!=5)return null;var scope=CorrectedOriginScope.from(p.scope());if(scope==null||!h.current(scope,s,w,w.method_8510()))return null;var roster=h.pendingOwnedRoster(scope,w.method_8510());if(roster==null||!roster.current(scope,w.method_8510()))return null;
   var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
   if(!hooks){hooksPoisoned=true;ServerEntityEvents.ENTITY_LOAD.register((e,world)->{var b=ACTIVE.get(world.method_8503());if(b!=null&&b.world==world&&e==b.loading){if(b.saw)b.duplicate=true;else b.saw=true;}});ServerTickEvents.END_WORLD_TICK.register(world->{var b=ACTIVE.get(world.method_8503());if(b!=null&&b.world==world)b.tick();});ServerLifecycleEvents.SERVER_STOPPING.register(server->{var b=ACTIVE.get(server);if(b!=null)b.close();});hooks=true;hooksPoisoned=false;}
   var x=new CorrectedCaptureSpawnHost(s,w,scope,catalog,p,code,files,jar,h,preparedPin,generationPin,f,stageKey,witnessKey,ballKey);ACTIVE.put(s,x);LAST_CUSTODY.put(s,roster);return x;
  }catch(Exception|LinkageError denied){return null;}
 }
 private boolean custodyCurrent(long t){try{var r=host.pendingOwnedRoster(scope,t);if(r==null||!r.current(scope,t))return false;LAST_CUSTODY.put(server,r);return true;}catch(RuntimeException|LinkageError denied){return false;}}
 private boolean structural(long t){return !closed&&ACTIVE.get(server)==this&&FiftyRegionalAdmission.runtime(server,world)&&FiftyRegionalAdmission.versions()&&world.method_8510()==t&&code.matches(permit)&&jar.matchesLoaded(catalog)&&Full43NativeInventory.currentWoodlandRuntimeReadOnly(server,world,files,permit)&&host.current(scope,server,world,t);}
 boolean structurallyReady(){return server.method_18854()&&structural(world.method_8510());}
 private boolean current(long t){return structural(t)&&custodyCurrent(t);}
 private static boolean gate(Gate g,CorrectedOrdinarySiteCatalog.Site s){
  return g!=null&&g.characterLevel()>=s.level()&&g.characterLevel()<=10&&g.regionalMilestoneLevel()>=s.regionalFloor()&&Set.of(0,3,6,10).contains(g.regionalMilestoneLevel())&&FiftyRegionalAdmission.digest(g.profileProofSha())&&FiftyRegionalAdmission.digest(g.authProofSha())&&FiftyRegionalAdmission.digest(g.regionalProofSha())&&new HashSet<>(List.of(g.profileProofSha(),g.authProofSha(),g.regionalProofSha())).size()==3;
 }
 private boolean actor(Pending p,long t)throws ReflectiveOperationException{
  var a=p.actor();var h=p.p().site;var g=host.gate(scope,h,a,t);
  return p.handler()==a.field_13987&&p.session()==a.method_45163()&&transport.get(p.handler())==p.channel()&&FiftyRegionalAdmission.actor(server,world,a,p.session(),p.channel())&&Math.abs(a.method_23317()-h.ox()-.5)<=1.25&&Math.abs(a.method_23318()-h.oy())<=.5&&Math.abs(a.method_23321()-h.oz()-.5)<=1.25&&gate(g,h)&&p.p().gate.characterLevel()==g.characterLevel()&&p.p().gate.regionalMilestoneLevel()==g.regionalMilestoneLevel()&&p.p().gate.regionalProofSha().equals(g.regionalProofSha())&&host.stillGate(scope,h,a,p.p().gate,g,t);
 }
 private boolean paidExact(Pending p,long now){
   var q=host.paidReservation(scope,p.p().slot(),p.p().generation(),p.actor(),now);var original=p.p().paid;var inv=p.actor().method_31548();int selected=inv.field_7545;if(selected<0||selected>8)return false;var stack=inv.method_5438(selected);
   return q!=null&&Arrays.equals(q.payload(),original.payload())&&MessageDigest.isEqual(q.tag(),original.tag())&&q.exact(scope,p.p().slot(),p.p().generation(),p.p().actor,p.p().session,now,ballKey)&&stack==p.actor().method_5998(class_1268.field_5808)&&q.unitFingerprint().equals(CorrectedCaptureBallFingerprint.fingerprint(stack,world.method_30349()))&&host.selectedPaidBall(q,p.actor(),selected,stack,now);
 }
 private boolean temperamentCurrent(Retained r){
  try{long now=world.method_8510();var p=r.pending();var a=p.actor();var h=p.p().site;var g=host.gate(scope,h,a,now);
   return current(now)&&active.get(h.slot())==r&&shape(p,true,true,false)&&host.durableBound(r.bound(),now)&&p.handler()==a.field_13987&&p.session()==a.method_45163()&&transport.get(p.handler())==p.channel()&&FiftyRegionalAdmission.actor(server,world,a,p.session(),p.channel())&&gate(g,h)&&p.p().gate.characterLevel()==g.characterLevel()&&p.p().gate.regionalMilestoneLevel()==g.regionalMilestoneLevel()&&p.p().gate.regionalProofSha().equals(g.regionalProofSha())&&host.stillGate(scope,h,a,p.p().gate,g,now)&&seatExact(r,host.currentPaidSeat(r.bound(),a,now),now);
  }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return false;}
 }
 private boolean raw(CorrectedOrdinarySiteCatalog.Site h){
  for(int x=(h.bx()-8)>>4;x<=(h.bx()+8)>>4;x++)for(int z=(h.bz()-8)>>4;z<=(h.bz()+8)>>4;z++)if(!world.method_8398().method_12123(x,z))return false;
  for(var list:List.of(h.floor(),h.air()))for(var c:list){var b=world.method_8320(new class_2338(c.x(),c.y(),c.z()));if(!b.method_26227().method_15771()||!c.material().equals(class_7923.field_41175.method_10221(b.method_26204()).toString()))return false;}
  return true;
 }
 private boolean shape(Pending p,boolean inWorld,boolean linked,boolean allowBattle){
  var e=p.entity();var m=p.pokemon();var h=p.p().site;var association=m.getEntity();
  if(host.persistentCustody()&&!CorrectedCaptureCustodyMarker.matches(p.p(),m))return false;
  if(e.getPokemon()!=m||e.method_37908()!=world||!p.p().entity.equals(e.method_5667())||!p.p().pokemon.equals(m.getUuid())||(inWorld?world.method_14190(e.method_5667())!=e:world.method_14190(e.method_5667())!=null)||linked&&association!=e||!linked&&association!=null&&association!=e||!e.method_5805()||e.method_31481()||!allowBattle&&(e.isBattling()||e.getBattleId()!=null)||m.getCurrentHealth()<=0||m.getOwnerUUID()!=null||m.getOriginalTrainer()!=null||m.getOriginalTrainerType()!=OriginalTrainerType.NONE||m.getStoreCoordinates().get()!=null||m.isBattleClone()||e.isBattleClone()||!m.isUncatchable()||!e.isUncatchable()||m.isAlpha()||m.getShiny()||Float.compare(m.getScaleModifier(),1f)!=0||m.getSpecies()==null||PokemonSpecies.getByIdentifier(m.getSpecies().getResourceIdentifier())!=m.getSpecies()||!h.species().equals(m.getSpecies().getResourceIdentifier().toString())||m.getForm()!=m.getSpecies().getStandardForm()||m.getLevel()!=h.level()||!e.canWalk()||e.canFly()||!e.method_5752().contains(MARKER))return false;
  var b=e.method_5829();return b.field_1320-b.field_1323<=h.width()+.001&&b.field_1324-b.field_1321<=h.width()+.001&&b.field_1325-b.field_1322<=h.height()+.001;
 }
 private boolean landing(Pending p,boolean inWorld,boolean linked){
  var h=p.p().site;var e=p.entity();if(!shape(p,inWorld,linked,false)||!raw(h)||Math.abs(e.method_23317()-h.bx()-.5)>.001||Math.abs(e.method_23318()-h.by())>.075||Math.abs(e.method_23321()-h.bz()-.5)>.001||!e.method_5987()||linked&&!e.method_24828())return false;
  var b=e.method_5829();if(!world.method_8587(e,b)||!world.method_8333(e,b,x->x instanceof class_1309&&x.method_5805()).isEmpty())return false;
  var nearby=new class_238(h.bx()-8,h.by()-8,h.bz()-8,h.bx()+9,h.by()+9,h.bz()+9);
  if(!world.method_8333(e,nearby,x->x instanceof PokemonEntity&&x.method_5805()).isEmpty())return false;
  int count=0,seen=0;for(var w:server.method_3738())for(var x:w.method_27909()){if(++count>8192)return false;if(x==e){if(!inWorld||++seen>1)return false;continue;}if(p.p().entity.equals(x.method_5667())||p.p().pokemon.equals(x.method_5667()))return false;if(x instanceof PokemonEntity pe&&pe.getPokemon()!=null&&(p.p().entity.equals(pe.getPokemon().getUuid())||p.p().pokemon.equals(pe.getPokemon().getUuid())))return false;}
  return seen==(inWorld?1:0);
 }
 public Prepared prepare(String slot,long generation,class_3222 a){
  if(a==null||!server.method_18854())return null;long now=world.method_8510();var h=catalog.site(slot);
  try{
   if(!current(now)||knownActor(server,a)||!CorrectedCaptureNativeSaveBoundary.ready(server,scope)||h==null||generation<=0||generation<=consumed.getOrDefault(slot,0L)||prepared.containsKey(slot)||inserted.containsKey(slot)||awaiting.containsKey(slot)||active.containsKey(slot)||!h.day(Math.floorMod(world.method_8532(),24000))||!host.canPrepare(scope,slot,generation,now)||a.field_13987==null||a.method_45163()==null)return null;
   var g=host.gate(scope,h,a,now);var paid=host.paidReservation(scope,slot,generation,a,now);if(!gate(g,h)||!raw(h)||paid==null||!paid.exact(scope,slot,generation,a.method_5667(),a.method_45163().comp_1085(),now,ballKey))return null;
   var props=new PokemonProperties();props.setSpecies(h.species());props.setLevel(h.level());props.setAlpha(false);props.setShiny(false);props.setScaleModifier(1f);props.setOriginalTrainerType(OriginalTrainerType.NONE);props.setCustomProperties(List.of(UncatchableProperty.INSTANCE.uncatchable()));
   var e=props.createEntity(world,null);var m=e.getPokemon();if(m==null)return null;m.setScaleModifier(1f);m.setAlpha(false);UncatchableProperty.INSTANCE.uncatchable().apply(e);e.method_5977(true);e.method_5971();e.method_5780(MARKER);e.method_5814(h.bx()+.5,h.by(),h.bz()+.5);
   var sess=a.method_45163();var handler=a.field_13987;var ids=Arrays.asList(e.method_5667(),m.getUuid(),a.method_5667(),sess.comp_1085(),scope.world(),scope.deployment());if(ids.stream().anyMatch(x->!FiftyRegionalAdmission.real(x))||new HashSet<>(ids).size()!=6)return null;
   var p=new Prepared(scope,h,generation,now,Math.floorMod(world.method_8532(),24000),ids.get(0),ids.get(1),ids.get(2),ids.get(3),g,paid,preparedPin);if(host.persistentCustody()&&!CorrectedCaptureCustodyMarker.mark(p,m))return null;var x=new Pending(p,e,m,a,sess,handler,(class_2535)transport.get(handler));
   if(!actor(x,now)||!landing(x,false,false)||!paidExact(x,now)||!current(now))return null;
   prepared.put(slot,x);try{host.prepared(p);}catch(RuntimeException|LinkageError denied){prepared.remove(slot);consumed.put(slot,generation);host.uncertain(p);return null;}return p;
  }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return null;}
 }
 private void fail(Pending p){
  CorrectedPopulationTemperament.retire(p.entity());
  consumed.put(p.p().slot(),p.p().generation());try{if(world.method_14190(p.entity().method_5667())==p.entity()&&!p.entity().isBattling())p.entity().method_31472();}catch(RuntimeException|LinkageError denied){}
  host.uncertain(p.p());
 }
 private void tick(){
  if(closed||!server.method_18854())return;long now=world.method_8510();if(!structural(now)){close();return;}
  // Worker lease temporarily stale: no spawn/insertion/removal/stock claim,
  // no original discard. All opaque native custody stays retained, and
  // pending-owned checks remain conservative until a fresh signed frame.
  if(!custodyCurrent(now))return;
  for(var q:List.copyOf(prepared.entrySet())){
   var x=q.getValue();try{
    if(now-x.p().tick()>40){prepared.remove(q.getKey(),x);fail(x);continue;}
    if(!host.durablePrepared(x.p(),now))continue;
    if(!actor(x,now)||!landing(x,false,false)||!paidExact(x,now)||!x.p().site.day(Math.floorMod(world.method_8532(),24000)))continue;var insertionPermit=host.insertionPermit(x.p(),now);if(insertionPermit==null||!insertionPermit.exact(x.p(),now,witnessKey))continue;
    prepared.remove(q.getKey(),x);consumed.put(q.getKey(),x.p().generation());loading=x.entity();saw=false;duplicate=false;boolean added=world.method_18768(x.entity());loading=null;
    if(!added||!saw||duplicate||!landing(x,true,false)||world.method_8510()!=now){fail(x);continue;}inserted.put(q.getKey(),new Inserted(x,now));
   }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){loading=null;prepared.remove(q.getKey(),x);fail(x);}
  }
  for(var q:List.copyOf(inserted.entrySet())){
   var i=q.getValue();var x=i.pending();try{
    if(now-i.tick()>40){inserted.remove(q.getKey(),i);fail(x);continue;}
    // Wait for the actual original entity association. NoAI stock entities
    // remain ungrounded on a solid floor until stock collision is observed.
    // Exact existing actor, durable insertion, body, raw and alias rules
    // precede the single physical move. A failed attempt is held, never retried.
    if(now<=i.tick()||!actor(x,now)||!paidExact(x,now)||!landing(x,true,false)||x.pokemon().getEntity()!=x.entity())continue;
    var site=x.p().site;if(!CorrectedPopulationGroundContact.confirm(x.entity(),world,site.bx(),site.by(),site.bz())||!landing(x,true,true)){inserted.remove(q.getKey(),i);fail(x);continue;}
    var b=new Bound(x.p(),i.tick(),now,generationPin);inserted.remove(q.getKey(),i);awaiting.put(q.getKey(),new Retained(x,b));host.bound(b);
   }catch(ReflectiveOperationException|GeneralSecurityException|RuntimeException|LinkageError denied){inserted.remove(q.getKey(),i);awaiting.remove(q.getKey());fail(x);}
  }
  for(var q:List.copyOf(awaiting.entrySet())){
   var r=q.getValue();var x=r.pending();try{
    if(now-r.bound().tick()>40){awaiting.remove(q.getKey(),r);fail(x);continue;}
    if(!host.durableBound(r.bound(),now))continue;
    if(!landing(x,true,true)||!paidExact(x,now)){awaiting.remove(q.getKey(),r);fail(x);continue;}
    var seat=host.currentPaidSeat(r.bound(),x.actor(),now);
    if(!seatExact(r,seat,now))continue;awaiting.remove(q.getKey(),r);active.put(q.getKey(),r);
    var observer=CorrectedCaptureNativeObserver.arm(true,server,world,x.actor(),x.entity(),seat,stageKey,witnessKey,x.p().site,observerHost(r));
    if(observer==null){active.remove(q.getKey(),r);fail(x);continue;}observers.put(q.getKey(),observer);
    if(!CorrectedPopulationTemperament.install(x.entity(),x.actor(),x.p().site,()->temperamentCurrent(r))){observer.stopFence();active.remove(q.getKey(),r);observers.remove(q.getKey());fail(x);continue;}
    x.entity().method_5977(false);if(x.entity().method_5987()){observer.stopFence();active.remove(q.getKey(),r);observers.remove(q.getKey());fail(x);continue;}
   }catch(RuntimeException|LinkageError denied){awaiting.remove(q.getKey(),r);fail(x);}
  }
  if(now%5==0)for(var o:List.copyOf(observers.values()))o.reofferMissDrop();
  for(var entry:List.copyOf(active.values()))CorrectedPopulationTemperament.tick(entry.pending().entity());
  for(var entry:List.copyOf(active.entrySet()))if(host.durableRetired(entry.getValue().bound(),now))release(entry.getKey(),entry.getValue().pending().p().generation());
 }
 public static String seatWitness(Bound b){try{if(b==null)return null;var p=b.prepared();return CorrectedOrdinarySiteCatalog.sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-CAPTURE-SEAT-BINDING-V1",p.sha(),b.sha(),hex(p.entity()),hex(p.pokemon()),hex(p.actor()),hex(p.session()),hex(p.paid().reservation()))));}catch(GeneralSecurityException|RuntimeException e){return null;}}
 private boolean seatIdentity(Retained r,CorrectedCaptureNativeObserver.Seat q){
  var p=r.pending().p();return q!=null&&q.valid()&&scope.equals(q.scope())&&p.slot().equals(q.slot())&&p.generation()==q.generation()&&p.actor.equals(q.actor())&&p.session.equals(q.session())&&p.entity.equals(q.entity())&&p.pokemon.equals(q.pokemon())&&p.paid.reservation().equals(q.ballReservation())&&p.paid.paidBallProofSha().equals(q.paidBallProofSha())&&p.paid.unitFingerprint().equals(q.unitFingerprint())&&Objects.equals(seatWitness(r.bound()),q.witness());
 }
 private boolean seatExact(Retained r,CorrectedCaptureNativeObserver.Seat q,long now){return seatIdentity(r,q)&&host.exactModeScope(scope,q,now)&&CorrectedCaptureNativeObserver.witness(q,host.witnessTag(q),witnessKey);}
 private CorrectedCaptureNativeObserver.Host observerHost(Retained r){return new CorrectedCaptureNativeObserver.Host(){
   public boolean independentModeScope(MinecraftServer s,class_3218 w,CorrectedCaptureNativeObserver.Seat q,long t){return s==server&&w==world&&current(t)&&seatExact(r,q,t);}
   public CorrectedCaptureNativeObserver.Seat currentPaidSeat(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity target,long t){return s==server&&w==world&&actor==r.pending().actor()&&target==r.pending().entity()?host.currentPaidSeat(r.bound(),actor,t):null;}
   public byte[] witnessTag(CorrectedCaptureNativeObserver.Seat q){return host.witnessTag(q);}
   public boolean exactCorrectedRuntime(MinecraftServer s,class_3218 w,CorrectedOriginScope sc,long t){return s==server&&w==world&&scope.equals(sc)&&current(t);}
   public boolean exactRetainedBoundObject(CorrectedCaptureNativeObserver.Seat q,PokemonEntity target){return target==r.pending().entity()&&exactBound(server,target,q);}
   public boolean selectedPaidBall(CorrectedCaptureNativeObserver.Seat q,class_3222 actor,int selected,class_1799 stack,long t){return actor==r.pending().actor()&&host.selectedPaidBall(r.pending().p().paid,actor,selected,stack,t);}
   public boolean paidThrowPlanExact(CorrectedCaptureNativeObserver.Seat q,class_3222 a,CorrectedOwnerPermit.Plan expected,int selected,class_1799 stack,String unit,long t){return a==r.pending().actor()&&seatExact(r,q,t)&&host.paidThrowPlanExact(q,a,expected,selected,stack,unit,t);}
   public boolean paidReturnPlanExact(CorrectedCaptureNativeObserver.Seat q,class_3222 a,class_1542 actual,CorrectedOwnerPermit.Plan expected,String unit,long t){return a==r.pending().actor()&&seatExact(r,q,t)&&host.paidReturnPlanExact(q,a,actual,expected,unit,t);}
   public CorrectedNativeOwnerFence.WriteToken claimNativeThrow(CorrectedCaptureNativeObserver.Seat q,class_3222 a,int selected,class_1799 stack,long t){return a==r.pending().actor()&&seatExact(r,q,t)?host.claimNativeThrow(q,a,selected,stack,t):null;}
   public boolean retainsNativeThrow(CorrectedCaptureNativeObserver.Seat q,class_3222 a,CorrectedNativeOwnerFence.WriteToken token,long t){return a==r.pending().actor()&&seatExact(r,q,t)&&host.retainsNativeThrow(q,a,token,t);}
   public void outcome(CorrectedCaptureNativeObserver.Token t){host.outcome(t);}public void quarantineNativeClaim(CorrectedNativeOwnerFence.WriteToken claim){host.quarantineNativeClaim(claim);}
   public void observedPaidDebit(CorrectedCaptureNativeObserver.PaidDebitToken t,CorrectedNativeOwnerFence.WriteToken claim){host.paidDebit(t,claim);}public CorrectedNativeOwnerFence.WriteToken claimNativeReturn(CorrectedCaptureNativeObserver.Seat q,class_3222 a,class_1542 actual,long t){return a==r.pending().actor()&&seatExact(r,q,t)?host.claimNativeReturn(q,a,actual,t):null;}public boolean retainsNativeReturn(CorrectedCaptureNativeObserver.Seat q,class_3222 a,CorrectedNativeOwnerFence.WriteToken token,long t){return a==r.pending().actor()&&seatExact(r,q,t)&&host.retainsNativeReturn(q,a,token,t);}public void missedPickup(CorrectedCaptureNativeObserver.MissToken t,CorrectedNativeOwnerFence.WriteToken claim){host.missedPickup(t,claim);}public void missedDropOffer(CorrectedCaptureNativeObserver.DropOffer t){host.missedDropOffer(t);}
   public boolean independentlyRetired(CorrectedCaptureNativeObserver.Seat q,long t){return seatIdentity(r,q)&&host.durableRetired(r.bound(),t);}
   public void observedFailedRemoval(CorrectedCaptureNativeObserver.RemovalToken t){host.failedRemoval(t);}public void observedMissRemoval(CorrectedCaptureNativeObserver.MissRemovalToken t){host.missRemoval(t);}public void observedOnlineStore(CorrectedCaptureOnlineStoreWitness.Token t){host.onlineStore(t);}
  };}
 public static boolean knownNative(MinecraftServer s,PokemonEntity e){return known(s,e);}
 public static boolean knownActor(MinecraftServer s,class_3222 actor){var x=ACTIVE.get(s);if(x==null||actor==null)return false;return x.prepared.values().stream().anyMatch(p->p.p().actor().equals(actor.method_5667()))||x.inserted.values().stream().anyMatch(p->p.pending().p().actor().equals(actor.method_5667()))||x.awaiting.values().stream().anyMatch(p->p.pending().p().actor().equals(actor.method_5667()))||x.active.values().stream().anyMatch(p->p.pending().p().actor().equals(actor.method_5667()));}
 public static boolean exactBound(MinecraftServer s,PokemonEntity e,CorrectedCaptureNativeObserver.Seat q){var x=ACTIVE.get(s);if(x==null||e==null||q==null||!x.current(x.world.method_8510()))return false;var r=x.active.get(q.slot());return r!=null&&r.pending().entity()==e&&r.pending().pokemon()==e.getPokemon()&&x.seatExact(r,q,x.world.method_8510())&&x.host.durableBound(r.bound(),x.world.method_8510());}
 public static CorrectedOrdinarySiteCatalog.Site site(MinecraftServer s,String slot){var x=ACTIVE.get(s);return x==null?null:x.catalog.site(slot);}
 static CorrectedCaptureNativeObserver observer(MinecraftServer s,String slot){var x=ACTIVE.get(s);return x==null?null:x.observers.get(slot);}
 static boolean pendingOwned(MinecraftServer s,UUID actor,UUID pokemon){
  if(s==null||actor==null||pokemon==null||!s.method_18854())return false;var x=ACTIVE.get(s);var saved=LAST_CUSTODY.get(s);
  if(x!=null){long now=x.world.method_8510();if(x.custodyCurrent(now)){var exact=LAST_CUSTODY.get(s);if(exact.pending(x.scope,pokemon,now))return true;}else if(saved!=null){return true;}else return true;
    for(var r:x.active.values()){var p=r.pending();if(p.p().actor.equals(actor)&&p.p().pokemon.equals(pokemon)&&(actor.equals(p.pokemon().getOwnerUUID())||x.observers.get(p.p().slot())!=null&&x.observers.get(p.p().slot()).pendingOwned()))return true;}return false;}
  // Retired adapter still has a witnessed unresolved roster. No new native
  // authoritative input after retirement: fail closed for owned custody until
  // the private deployment is deliberately restarted/requalified.
  return saved!=null;
 }
 static synchronized boolean pendingOwned(Pokemon pokemon){
  if(pokemon==null||pokemon.getUuid()==null||pokemon.getOwnerUUID()==null)return false;
  if(CorrectedCaptureCustodyMarker.present(pokemon))return true;
  for(var s:LAST_CUSTODY.keySet())if(s.method_18854()&&pendingOwned(s,pokemon.getOwnerUUID(),pokemon.getUuid()))return true;
  return false;
 }
 public boolean removeFailed(String slot,long generation,CorrectedCaptureNativeObserver.RemovalPermit permit,SecretKey ledger)throws Exception{var r=active.get(slot);var o=observers.get(slot);if(!server.method_18854()||r==null||o==null||r.pending().p().generation()!=generation)return false;o.removeFailed(permit,ledger);return o.failedRemoval()!=null;}
 public boolean removeMiss(String slot,long generation,CorrectedCaptureNativeObserver.MissRemovalPermit permit,SecretKey ledger)throws Exception{var r=active.get(slot);var o=observers.get(slot);if(!server.method_18854()||r==null||o==null||r.pending().p().generation()!=generation)return false;o.removeMiss(permit,ledger);return o.missedRemoval()!=null;}
 public boolean reoffer(String slot,long generation){var r=active.get(slot);var o=observers.get(slot);if(!server.method_18854()||r==null||o==null||r.pending().p().generation()!=generation)return false;o.reofferPaidDebit();o.reofferTerminal();o.reofferMiss();o.reofferMissDrop();return true;}
 static boolean known(MinecraftServer s,PokemonEntity e){if(e==null)return false;var x=ACTIVE.get(s);return e.method_5752().contains(MARKER)||x!=null&&(x.active.values().stream().anyMatch(r->r.pending().entity()==e)||x.awaiting.values().stream().anyMatch(r->r.pending().entity()==e));}
 static boolean retainedIdentity(MinecraftServer server,CorrectedOriginScope scope,String slot,long generation,UUID entity,UUID pokemon){
  var x=ACTIVE.get(server);if(x==null||!x.scope.equals(scope)||!x.current(x.world.method_8510()))return false;
  var r=x.active.get(slot);return r!=null&&r.pending().p().generation()==generation&&r.pending().p().entity.equals(entity)&&r.pending().p().pokemon.equals(pokemon)&&r.pending().entity().getPokemon()==r.pending().pokemon();
 }
 static Original original(MinecraftServer s,PokemonEntity e,long now){
  var x=ACTIVE.get(s);if(x==null||e==null||!x.current(now))return null;
  for(var z:x.active.values()){var p=z.pending();if(p.entity()==e&&p.pokemon()==e.getPokemon()&&x.shape(p,true,true,true)&&!e.method_5987()&&x.host.durableBound(z.bound(),now))return new Original(x.scope,p.p().site,p.p().generation,e,p.pokemon(),z.bound());}
  return null;
 }
 /** Actual saved absence authority must independently release the exact generation;
  * no elapsed time or vanished entity is itself a retirement proof. */
 public boolean release(String slot,long generation){
  if(!server.method_18854())return false;var r=active.get(slot);long now=world.method_8510();
  if(r==null||r.pending().p().generation()!=generation||!current(now)||!host.durableRetired(r.bound(),now))return false;
  var p=r.pending();int count=0;for(var w:server.method_3738())for(var e:w.method_27909()){
   if(++count>8192)return false;if(e==p.entity()||p.p().entity.equals(e.method_5667())||p.p().pokemon.equals(e.method_5667()))return false;
   if(e instanceof PokemonEntity pe&&pe.getPokemon()!=null&&(p.p().entity.equals(pe.getPokemon().getUuid())||p.p().pokemon.equals(pe.getPokemon().getUuid())))return false;
  }
  if(!current(now)||!host.durableRetired(r.bound(),now))return false;var observer=observers.get(slot);if(observer!=null){observer.close();if(!observer.closed())return false;observers.remove(slot);}CorrectedPopulationTemperament.retire(r.pending().entity());return active.remove(slot,r);
 }
 @Override public void close(){if(!server.method_18854())throw new IllegalStateException("native thread");closed=true;ACTIVE.remove(server,this);for(var p:prepared.values())host.uncertain(p.p());for(var p:inserted.values())host.uncertain(p.pending().p());for(var p:awaiting.values())host.uncertain(p.pending().p());for(var x:observers.values())x.stopFence();observers.clear();prepared.clear();inserted.clear();awaiting.clear();for(var r:active.values())CorrectedPopulationTemperament.retire(r.pending().entity());active.clear();}
}
