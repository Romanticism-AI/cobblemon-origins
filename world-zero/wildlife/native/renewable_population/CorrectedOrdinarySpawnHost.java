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
/** Corrected only exact forty native ordinary candidate spawn producer. No mount
 * by default, no historical generation adoption, one real ENTITY_LOAD attempt,
 * wait for real stock active association before independently durable bound. */
public final class CorrectedOrdinarySpawnHost implements AutoCloseable{
 public static final String MARKER="origins_corrected_ordinary_v1";
 static final String PREPARED="ORIGINS-STAGE33-CORRECTED-ORDINARY-PREPARED-V1",GEN="ORIGINS-STAGE33-CORRECTED-ORDINARY-GENERATION-V1";
 public record Gate(int characterLevel,int regionalMilestoneLevel,String profileProofSha,String authProofSha,String regionalProofSha){}
 public interface Host{
  default boolean current(CorrectedOriginScope scope,MinecraftServer s,class_3218 w,long now){return false;}
  /** Independent current selected character and exact selected milestone evidence. */
  default Gate gate(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,class_3222 a,long now){return null;}
  default boolean stillGate(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,Gate original,Gate current,long now){return false;}
  /** Shared corrected physical slot fence with capture-only lane; no old alias. */
  default boolean canPrepare(CorrectedOriginScope scope,String slot,long generation,long now){return false;}
  default void prepared(Prepared p){}
  default boolean durablePrepared(Prepared p,long now){return false;}
  default boolean beginInsertion(Prepared p,long now){return false;}
  default void bound(Bound b){}
  default boolean durableBound(Bound b,long now){return false;}
  default boolean durableRetired(Bound b,long now){return false;}
  default void uncertain(Prepared p){}
 }
 public static final class Prepared{
  private final CorrectedOriginScope scope;private final CorrectedOrdinarySiteCatalog.Site site;private final long generation,tick,day;private final UUID entity,pokemon,actor,session;private final Gate gate;private final String keyPin;private final byte[] raw;
  private Prepared(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site h,long gen,long tick,long day,UUID e,UUID p,UUID a,UUID s,Gate gate,String keyPin){scope=sc;site=h;generation=gen;this.tick=tick;this.day=day;entity=e;pokemon=p;actor=a;session=s;this.gate=gate;this.keyPin=keyPin;var f=base(this);f.put("observed",tick);f.put("dayTime",day);f.put("actor",hex(actor));f.put("session",hex(session));f.put("characterLevel",gate.characterLevel());f.put("regionalMilestoneLevel",gate.regionalMilestoneLevel());f.put("profileProofSha",gate.profileProofSha());f.put("authProofSha",gate.authProofSha());f.put("regionalProofSha",gate.regionalProofSha());raw=FiftyRegionalAdmission.canonical(List.of(PREPARED,f));}
  public String slot(){return site.slot();}public long generation(){return generation;}public long tick(){return tick;}public byte[] payload(){return raw.clone();}
  public String sha()throws GeneralSecurityException{return CorrectedOrdinarySiteCatalog.sha(raw);}
  public byte[] seal(SecretKey key)throws GeneralSecurityException{return sealRaw(raw,key,keyPin);}
 }
 public static final class Bound{
  private final Prepared p;private final long inserted,tick;private final String keyPin;private final byte[] raw;
  private Bound(Prepared p,long inserted,long tick,String keyPin)throws GeneralSecurityException{this.p=p;this.inserted=inserted;this.tick=tick;this.keyPin=keyPin;var f=base(p);f.put("observed",tick);f.put("insertionProofSha",CorrectedOrdinarySiteCatalog.sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-CORRECTED-ACTUAL-ENTITY-LOAD-LATER-STOCK-TICK-V1",p.sha(),inserted,tick,hex(p.entity),hex(p.pokemon)))));raw=FiftyRegionalAdmission.canonical(List.of(GEN,f));}
  public Prepared prepared(){return p;}public long inserted(){return inserted;}public long tick(){return tick;}public byte[] payload(){return raw.clone();}
  public String sha()throws GeneralSecurityException{return CorrectedOrdinarySiteCatalog.sha(raw);}
  public byte[] seal(SecretKey key)throws GeneralSecurityException{return sealRaw(raw,key,keyPin);}
 }
 private static TreeMap<String,Object> base(Prepared p){var f=new TreeMap<String,Object>();f.put("scope",p.scope.fields());f.put("slot",p.site.slot());f.put("generation",p.generation);f.put("entity",hex(p.entity));f.put("pokemon",hex(p.pokemon));f.put("species",p.site.species());f.put("family",p.site.family());f.put("realm",p.site.realm());f.put("level",p.site.level());f.put("region",p.site.region());f.put("witness",p.site.witness());f.put("mode","ordinary-battle-v2");f.put("retentionProofSha",p.site.retention());return f;}
 private static String hex(UUID u){return FiftyRegionalAdmission.hex(u);}
 private static byte[] sealRaw(byte[] raw,SecretKey key,String pin)throws GeneralSecurityException{if(!ModeCaptureSpawnProof.key(key)||!CorrectedOrdinarySiteCatalog.sha(key.getEncoded()).equals(pin))throw new GeneralSecurityException("independent corrected native signer required");return ModeCaptureSpawnProof.mac(key,raw);}
 private record Pending(Prepared p,PokemonEntity entity,Pokemon pokemon,class_3222 actor,class_7822 session,class_3244 handler,class_2535 channel){}
 private record Inserted(Pending pending,long tick){}
 private record Retained(Pending pending,Bound bound){}
 public record Original(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,long generation,PokemonEntity entity,Pokemon pokemon,Bound bound){}
 private static final Map<MinecraftServer,CorrectedOrdinarySpawnHost> ACTIVE=new IdentityHashMap<>();private static boolean hooks,hooksPoisoned;
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final CorrectedOrdinarySiteCatalog catalog;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedNativeSpeciesJarWitness.Witness jar;private final Host host;private final String preparedPin,generationPin;private final Field transport;
 private final Map<String,Pending> prepared=new HashMap<>();private final Map<String,Inserted> inserted=new HashMap<>();private final Map<String,Retained> awaiting=new HashMap<>(),active=new HashMap<>();private final Map<String,Long> consumed=new HashMap<>();
 private PokemonEntity loading;private boolean saw,duplicate,closed;
 private CorrectedOrdinarySpawnHost(MinecraftServer s,class_3218 w,CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog c,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness cw,CorrectedNativeSpeciesJarWitness.Witness jar,Host h,String pp,String gp,Field f){server=s;world=w;this.scope=scope;catalog=c;permit=p;code=cw;this.jar=jar;host=h;preparedPin=pp;generationPin=gp;transport=f;}
 public static synchronized CorrectedOrdinarySpawnHost armPrivate(boolean explicit,MinecraftServer s,class_3218 w,CorrectedOrdinarySiteCatalog catalog,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness code,CorrectedNativeSpeciesJarWitness.Witness jar,Host h,String preparedPin,String generationPin){
  if(!CorrectedPopulationTemperament.transformed()||!explicit||s==null||w==null||catalog==null||catalog.slots().size()!=40||p==null||code==null||h==null||!code.matches(p)||!code.matchesActualClassOrigin(CorrectedOrdinarySpawnHost.class)||!code.matchesActualClassOrigin(CorrectedPopulationGroundContact.class)||!code.matchesActualClassOrigin(CorrectedPopulationTemperament.class)||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||!FiftyRegionalAdmission.digest(preparedPin)||!FiftyRegionalAdmission.digest(generationPin)||preparedPin.equals(generationPin)||!CorrectedOrdinaryFirstEngagementHost.transformed()||!CorrectedOrdinarySaveBoundary.SaveMounted.class.isAssignableFrom(class_3218.class)||ACTIVE.containsKey(s)||hooksPoisoned)return null;
  try{
   if(jar==null||!jar.matchesLoaded(catalog))return null;var scope=CorrectedOriginScope.from(p.scope());if(scope==null||!h.current(scope,s,w,w.method_8510()))return null;
   var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
   if(!hooks){hooksPoisoned=true;ServerEntityEvents.ENTITY_LOAD.register((e,world)->{var b=ACTIVE.get(world.method_8503());if(b!=null&&b.world==world&&e==b.loading){if(b.saw)b.duplicate=true;else b.saw=true;}});ServerTickEvents.END_WORLD_TICK.register(world->{var b=ACTIVE.get(world.method_8503());if(b!=null&&b.world==world)b.tick();});ServerLifecycleEvents.SERVER_STOPPING.register(server->{var b=ACTIVE.get(server);if(b!=null)b.close();});hooks=true;hooksPoisoned=false;}
   var x=new CorrectedOrdinarySpawnHost(s,w,scope,catalog,p,code,jar,h,preparedPin,generationPin,f);ACTIVE.put(s,x);return x;
  }catch(Exception|LinkageError denied){return null;}
 }
 private boolean current(long t){return !closed&&ACTIVE.get(server)==this&&FiftyRegionalAdmission.runtime(server,world)&&FiftyRegionalAdmission.versions()&&world.method_8510()==t&&code.matches(permit)&&jar.matchesLoaded(catalog)&&host.current(scope,server,world,t);}
 private static boolean gate(Gate g,CorrectedOrdinarySiteCatalog.Site s){
  return g!=null&&g.characterLevel()>=s.level()&&g.characterLevel()<=10&&g.regionalMilestoneLevel()>=s.regionalFloor()&&Set.of(0,3,6,10).contains(g.regionalMilestoneLevel())&&FiftyRegionalAdmission.digest(g.profileProofSha())&&FiftyRegionalAdmission.digest(g.authProofSha())&&FiftyRegionalAdmission.digest(g.regionalProofSha())&&new HashSet<>(List.of(g.profileProofSha(),g.authProofSha(),g.regionalProofSha())).size()==3;
 }
 private boolean actor(Pending p,long t)throws ReflectiveOperationException{
  var a=p.actor();var h=p.p().site;var g=host.gate(scope,h,a,t);
  return p.handler()==a.field_13987&&p.session()==a.method_45163()&&transport.get(p.handler())==p.channel()&&FiftyRegionalAdmission.actor(server,world,a,p.session(),p.channel())&&Math.abs(a.method_23317()-h.ox()-.5)<=1.25&&Math.abs(a.method_23318()-h.oy())<=.5&&Math.abs(a.method_23321()-h.oz()-.5)<=1.25&&gate(g,h)&&p.p().gate.characterLevel()==g.characterLevel()&&p.p().gate.regionalMilestoneLevel()==g.regionalMilestoneLevel()&&p.p().gate.regionalProofSha().equals(g.regionalProofSha())&&host.stillGate(scope,h,a,p.p().gate,g,t);
 }
 private boolean temperamentCurrent(Retained r){
  try{long now=world.method_8510();var p=r.pending();var a=p.actor();var h=p.p().site;var g=host.gate(scope,h,a,now);
   return current(now)&&active.get(h.slot())==r&&shape(p,true,true,false)&&host.durableBound(r.bound(),now)&&p.handler()==a.field_13987&&p.session()==a.method_45163()&&transport.get(p.handler())==p.channel()&&FiftyRegionalAdmission.actor(server,world,a,p.session(),p.channel())&&gate(g,h)&&p.p().gate.characterLevel()==g.characterLevel()&&p.p().gate.regionalMilestoneLevel()==g.regionalMilestoneLevel()&&p.p().gate.regionalProofSha().equals(g.regionalProofSha())&&host.stillGate(scope,h,a,p.p().gate,g,now);
  }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return false;}
 }
 private boolean raw(CorrectedOrdinarySiteCatalog.Site h){
  for(int x=(h.bx()-8)>>4;x<=(h.bx()+8)>>4;x++)for(int z=(h.bz()-8)>>4;z<=(h.bz()+8)>>4;z++)if(!world.method_8398().method_12123(x,z))return false;
  for(var list:List.of(h.floor(),h.air()))for(var c:list){var b=world.method_8320(new class_2338(c.x(),c.y(),c.z()));if(!b.method_26227().method_15771()||!c.material().equals(class_7923.field_41175.method_10221(b.method_26204()).toString()))return false;}
  return true;
 }
 private boolean shape(Pending p,boolean inWorld,boolean linked,boolean allowBattle){
  var e=p.entity();var m=p.pokemon();var h=p.p().site;var association=m.getEntity();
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
   if(!current(now)||!CorrectedOrdinaryFirstEngagementHost.ready(server,scope)||!SelectedOrdinaryHuntObserver.ready(server,scope)||!CorrectedOrdinarySaveBoundary.ready(server,scope)||h==null||generation<=0||generation<=consumed.getOrDefault(slot,0L)||prepared.containsKey(slot)||inserted.containsKey(slot)||awaiting.containsKey(slot)||active.containsKey(slot)||!h.day(Math.floorMod(world.method_8532(),24000))||!host.canPrepare(scope,slot,generation,now)||a.field_13987==null||a.method_45163()==null)return null;
   var g=host.gate(scope,h,a,now);if(!gate(g,h)||!raw(h))return null;
   var props=new PokemonProperties();props.setSpecies(h.species());props.setLevel(h.level());props.setAlpha(false);props.setShiny(false);props.setScaleModifier(1f);props.setOriginalTrainerType(OriginalTrainerType.NONE);props.setCustomProperties(List.of(UncatchableProperty.INSTANCE.uncatchable()));
   var e=props.createEntity(world,null);var m=e.getPokemon();if(m==null)return null;m.setScaleModifier(1f);m.setAlpha(false);UncatchableProperty.INSTANCE.uncatchable().apply(e);e.method_5977(true);e.method_5971();e.method_5780(MARKER);e.method_5814(h.bx()+.5,h.by(),h.bz()+.5);
   var sess=a.method_45163();var handler=a.field_13987;var ids=Arrays.asList(e.method_5667(),m.getUuid(),a.method_5667(),sess.comp_1085(),scope.world(),scope.deployment());if(ids.stream().anyMatch(x->!FiftyRegionalAdmission.real(x))||new HashSet<>(ids).size()!=6)return null;
   var p=new Prepared(scope,h,generation,now,Math.floorMod(world.method_8532(),24000),ids.get(0),ids.get(1),ids.get(2),ids.get(3),g,preparedPin);var x=new Pending(p,e,m,a,sess,handler,(class_2535)transport.get(handler));
   if(!actor(x,now)||!landing(x,false,false)||!current(now))return null;
   prepared.put(slot,x);try{host.prepared(p);}catch(RuntimeException|LinkageError denied){prepared.remove(slot);consumed.put(slot,generation);host.uncertain(p);return null;}return p;
  }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return null;}
 }
 private void fail(Pending p){
  CorrectedPopulationTemperament.retire(p.entity());
  consumed.put(p.p().slot(),p.p().generation());try{if(world.method_14190(p.entity().method_5667())==p.entity()&&!p.entity().isBattling())p.entity().method_31472();}catch(RuntimeException|LinkageError denied){}
  host.uncertain(p.p());
 }
 private void tick(){
  if(closed||!server.method_18854())return;long now=world.method_8510();if(!current(now)){close();return;}
  for(var q:List.copyOf(prepared.entrySet())){
   var x=q.getValue();try{
    if(now-x.p().tick()>40){prepared.remove(q.getKey(),x);fail(x);continue;}
    if(!host.durablePrepared(x.p(),now))continue;
    if(!actor(x,now)||!landing(x,false,false)||!x.p().site.day(Math.floorMod(world.method_8532(),24000))||!host.beginInsertion(x.p(),now))continue;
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
    if(now<=i.tick()||!actor(x,now)||!landing(x,true,false)||x.pokemon().getEntity()!=x.entity())continue;
    var site=x.p().site;if(!CorrectedPopulationGroundContact.confirm(x.entity(),world,site.bx(),site.by(),site.bz())||!landing(x,true,true)){inserted.remove(q.getKey(),i);fail(x);continue;}
    var b=new Bound(x.p(),i.tick(),now,generationPin);inserted.remove(q.getKey(),i);awaiting.put(q.getKey(),new Retained(x,b));host.bound(b);
   }catch(ReflectiveOperationException|GeneralSecurityException|RuntimeException|LinkageError denied){inserted.remove(q.getKey(),i);awaiting.remove(q.getKey());fail(x);}
  }
  for(var q:List.copyOf(awaiting.entrySet())){
   var r=q.getValue();var x=r.pending();try{
    if(now-r.bound().tick()>40){awaiting.remove(q.getKey(),r);fail(x);continue;}
    if(!host.durableBound(r.bound(),now))continue;
    if(!landing(x,true,true)){awaiting.remove(q.getKey(),r);fail(x);continue;}
    if(!CorrectedPopulationTemperament.install(x.entity(),x.actor(),x.p().site,()->temperamentCurrent(r))){awaiting.remove(q.getKey(),r);fail(x);continue;}
    x.entity().method_5977(false);if(x.entity().method_5987()){awaiting.remove(q.getKey(),r);fail(x);continue;}
    awaiting.remove(q.getKey(),r);active.put(q.getKey(),r);
   }catch(RuntimeException|LinkageError denied){awaiting.remove(q.getKey(),r);fail(x);}
  }
  for(var entry:List.copyOf(active.values()))CorrectedPopulationTemperament.tick(entry.pending().entity());
  for(var entry:List.copyOf(active.entrySet()))if(host.durableRetired(entry.getValue().bound(),now))release(entry.getKey(),entry.getValue().pending().p().generation());
 }
 static boolean ready(MinecraftServer s,CorrectedOriginScope scope){var x=ACTIVE.get(s);return x!=null&&scope.equals(x.scope)&&x.current(x.world.method_8510());}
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
  if(!current(now)||!host.durableRetired(r.bound(),now))return false;CorrectedPopulationTemperament.retire(r.pending().entity());return active.remove(slot,r);
 }
 @Override public void close(){if(!server.method_18854())throw new IllegalStateException("native thread");closed=true;ACTIVE.remove(server,this);for(var p:prepared.values())host.uncertain(p.p());for(var p:inserted.values())host.uncertain(p.pending().p());for(var p:awaiting.values())host.uncertain(p.pending().p());prepared.clear();inserted.clear();awaiting.clear();for(var r:active.values())CorrectedPopulationTemperament.retire(r.pending().entity());active.clear();}
}
