package origins.nativeproof;

import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.properties.UncatchableProperty;
import com.google.gson.*;
import net.fabricmc.fabric.api.event.lifecycle.v1.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;

/** OFF native pilot lifecycle. One exact original pending -> actual spawn
 * association -> signed future due -> controlled motion -> separate signed
 * removal -> actual flush. No stock battle/capture/field damage/reward lane.
 * Worker calls below must be bounded immutable cached reads or enqueue only. */
public final class CorrectedFlightLifecycleHost implements AutoCloseable{
 public static final String MODE="controlled-flight-review-v1",SLOT="rushwater-flats/bed-01",POLICY="743f5ff0d85d161023c8fb6a860bd8b7084f9efdd19885e3233cea1734fa6dda";
 static final String PREPARED="ORIGINS-CORRECTED-FLIGHT-NATIVE-PREPARED-V1",INSERT="ORIGINS-CORRECTED-FLIGHT-INSERT-PERMIT-V1",BOUND="ORIGINS-CORRECTED-FLIGHT-NATIVE-BOUND-V1",DUE="ORIGINS-CORRECTED-FLIGHT-FUTURE-DUE-PERMIT-V1",ARM="ORIGINS-CORRECTED-FLIGHT-NATIVE-ARM-V1",END="ORIGINS-CORRECTED-FLIGHT-NATIVE-TERMINAL-V1",REMOVE="ORIGINS-CORRECTED-FLIGHT-REMOVE-PERMIT-V1",FLUSH="ORIGINS-CORRECTED-FLIGHT-NATIVE-FLUSH-V1";
 public record Signed(byte[] raw,byte[] tag){public Signed{raw=raw.clone();tag=tag.clone();}public byte[] raw(){return raw.clone();}public byte[] tag(){return tag.clone();}}
 public record Keys(SecretKey extension,SecretKey prepared,SecretKey bound,SecretKey arm,SecretKey terminal,SecretKey flush){boolean valid(){return ModeCaptureSpawnProof.distinct(extension,prepared,bound,arm,terminal,flush);}}
 public record Durable(String boundSha,String dueSha,String armSha,String endSha){boolean exact(Object b,Object d,Object a,Object e){return Objects.equals(boundSha,b)&&Objects.equals(dueSha,d)&&Objects.equals(armSha,a)&&Objects.equals(endSha,e);}}
 public interface Worker{
  boolean current(CorrectedOriginScope scope,String policy,long tick);
  boolean boot(UUID boot);
  Long nextGeneration(long tick); // only one durable reviewed next generation
  boolean publish(String domain,Signed exact);
  Signed insertion(long generation,String preparedSha,long tick);
  Signed due(long generation,String boundSha,long tick);
  Signed removal(long generation,long tick);
  Signed recoveryRemoval(long tick); // exact already durable independent removal, never movement
  Durable durable(long generation,long tick);
  boolean retired(long generation,long tick);
 }
 private enum Phase{PREPARED,INSERTED,BOUND,MOVING,STOPPED,QUARANTINED,FLUSHED}
 private static final Map<MinecraftServer,CorrectedFlightLifecycleHost> ACTIVE=new IdentityHashMap<>();
 private static boolean hooks,poisoned;
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final CorrectedNativeOwnerFence fence;private final CorrectedWoodlandRuntimeComposition.Token token;
 private final Woodland43NativeDeploymentPrerequisite.Permit runtimePermit;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedNativeSpeciesJarWitness.Witness jar;private final CorrectedOrdinarySiteCatalog catalog;
 private final Worker worker;private final Keys keys;private final CorrectedNativeFlightMotion.Route route;
 private Pending pending;private boolean closed,loadSeen,duplicate;private PokemonEntity loading;
 private static final class Pending{
  final long generation,created;final PokemonEntity e;final UUID nativeEntity,nativePokemon;final Signed prepared;Phase phase=Phase.PREPARED;
  long inserted,insertExpires,dueTick,validThrough;String insertSha,boundSha,dueSha,armSha,endSha,removeSha,status;
  CorrectedNativeFlightMotion motion;boolean attemptedDue;
  Pending(long g,long t,PokemonEntity e,Signed p){generation=g;created=t;this.e=e;nativeEntity=e.method_5667();nativePokemon=e.getPokemon().getUuid();prepared=p;}
 }
 private CorrectedFlightLifecycleHost(MinecraftServer s,class_3218 w,CorrectedOriginScope sc,CorrectedNativeOwnerFence f,CorrectedWoodlandRuntimeComposition.Token t,Woodland43NativeDeploymentPrerequisite.Permit rp,Full43RuntimeCodeWitness.Witness c,CorrectedNativeSpeciesJarWitness.Witness j,CorrectedOrdinarySiteCatalog cat,Worker worker,Keys keys,CorrectedNativeFlightMotion.Route r){server=s;world=w;scope=sc;fence=f;token=t;runtimePermit=rp;code=c;jar=j;catalog=cat;this.worker=worker;this.keys=keys;route=r;}
 public static synchronized CorrectedFlightLifecycleHost candidateOnly(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedWoodlandRuntimeComposition.Token t,Woodland43NativeDeploymentPrerequisite.Permit rp,Full43RuntimeCodeWitness.Witness c,CorrectedNativeSpeciesJarWitness.Witness jar,CorrectedOrdinarySiteCatalog cat,Worker worker,Keys keys,byte[] raw){
  if(!explicit||s==null||w==null||f==null||t==null||rp==null||c==null||jar==null||cat==null||worker==null||keys==null||!keys.valid()||!CorrectedNativeFlightMotion.guardMounted()||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||!c.matches(rp)||!c.matchesActualClassOrigin(CorrectedFlightLifecycleHost.class)||!jar.matchesLoaded(cat)||cat.site(SLOT)!=null||poisoned||ACTIVE.containsKey(s)||!t.current(s,f.scope())||!worker.boot(rp.boot()))return null;
  try{
   var sc=CorrectedOriginScope.from(rp.scope());var r=CorrectedNativeFlightMotion.readExact(raw,SLOT);
   if(sc==null||!sc.exact()||!"cobblemon:spearow".equals(r.species())||r.level()!=2||r.fixture()||r.hover()||!worker.current(sc,POLICY,w.method_8510()))return null;
   if(!hooks){poisoned=true;
    ServerEntityEvents.ENTITY_LOAD.register((e,q)->{var h=ACTIVE.get(q.method_8503());if(h!=null&&q==h.world&&e==h.loading){if(h.loadSeen)h.duplicate=true;else h.loadSeen=true;}});
    ServerTickEvents.END_WORLD_TICK.register(q->{var h=ACTIVE.get(q.method_8503());if(h!=null&&q==h.world)h.tick();});
    ServerLifecycleEvents.SERVER_STOPPING.register(q->{var h=ACTIVE.get(q);if(h!=null)h.close();});hooks=true;poisoned=false;
   }
   var h=new CorrectedFlightLifecycleHost(s,w,sc,f,t,rp,c,jar,cat,worker,keys,r);ACTIVE.put(s,h);return h;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 private boolean current(long now){return !closed&&ACTIVE.get(server)==this&&server.method_18854()&&world.method_8510()==now&&CorrectedNativeFlightMotion.guardMounted()&&token.current(server,fence.scope())&&FiftyRegionalAdmission.runtime(server,world)&&FiftyRegionalAdmission.versions()&&code.matches(runtimePermit)&&jar.matchesLoaded(catalog)&&worker.boot(runtimePermit.boot())&&worker.current(scope,POLICY,now);}
 private static String hex(UUID x){return FiftyRegionalAdmission.hex(x);}
 private static String hash(Signed x){return CorrectedNativeFlightMotion.sha(x.raw());}
 private static byte[] canonical(String domain,Map<String,Object> v){return CorrectedCaptureBallFingerprint.canonical(new GsonBuilder().serializeNulls().create().toJsonTree(List.of(domain,v))).getBytes(StandardCharsets.US_ASCII);}
 private Signed sign(String d,Map<String,Object> v,SecretKey k)throws GeneralSecurityException{byte[] raw=canonical(d,v);return new Signed(raw,ModeCaptureSpawnProof.mac(k,raw));}
 private JsonObject json(Signed p,String d)throws GeneralSecurityException{
  if(p==null||p.raw().length<1||p.raw().length>16384||p.tag().length!=32||!MessageDigest.isEqual(p.tag(),ModeCaptureSpawnProof.mac(keys.extension(),p.raw())))return null;
  var a=JsonParser.parseString(new String(p.raw(),StandardCharsets.US_ASCII)).getAsJsonArray();if(a.size()!=2||!d.equals(a.get(0).getAsString())||!Arrays.equals(p.raw(),CorrectedCaptureBallFingerprint.canonical(a).getBytes(StandardCharsets.US_ASCII)))return null;return a.get(1).getAsJsonObject();
 }
 private static Long exactLong(JsonObject j,String k){if(j==null||!j.has(k)||!j.get(k).isJsonPrimitive()||!j.get(k).getAsJsonPrimitive().isNumber())return null;try{long n=j.get(k).getAsLong();return n>=0&&Long.toString(n).equals(j.get(k).getAsString())?n:null;}catch(RuntimeException e){return null;}}
 private boolean match(Signed p,String d,Map<String,Object> v)throws GeneralSecurityException{return p!=null&&Arrays.equals(p.raw(),canonical(d,v))&&MessageDigest.isEqual(p.tag(),ModeCaptureSpawnProof.mac(keys.extension(),p.raw()));}
 private Map<String,Object> base(long gen,PokemonEntity e){var v=new TreeMap<String,Object>();v.put("scope",scope.fields());v.put("mode",MODE);v.put("slot",SLOT);v.put("policy",POLICY);v.put("generation",gen);v.put("entity",hex(e.method_5667()));v.put("pokemon",hex(e.getPokemon().getUuid()));return v;}
 private Map<String,Object> base(Pending p){var d=base(p.generation,p.e);d.put("entity",hex(p.nativeEntity));d.put("pokemon",hex(p.nativePokemon));return d;}
 private static List<Long> point(PokemonEntity e){return List.of(Math.round(e.method_23317()*1000),Math.round(e.method_23318()*1000),Math.round(e.method_23321()*1000));}
 private static final List<Long> START=List.of(933500L,70000L,569500L);
 private boolean exactStart(PokemonEntity e){var p=route.points().getFirst();return p.distance(new CorrectedNativeFlightMotion.Point(e.method_23317(),e.method_23318(),e.method_23321()))<=CorrectedNativeFlightMotion.EPS;}
 private boolean preparedShape(PokemonEntity e){
  if(e==null||!exactStart(e)||e.method_37908()!=world||e.method_31481()||!e.method_5805()||e.field_5960||!e.canFly()||e.hasRider()||!e.method_5685().isEmpty()||e.isBattling()||e.getBattleId()!=null||e.isBattleClone()||!e.isUncatchable())return false;
  var p=e.getPokemon();if(p==null||p.getUuid().equals(e.method_5667())||p.getOwnerUUID()!=null||p.isPlayerOwned()||p.isNPCOwned()||p.getOriginalTrainer()!=null||p.getOriginalTrainerType()!=OriginalTrainerType.NONE||p.getStoreCoordinates().get()!=null||!p.isUncatchable()||p.isAlpha()||p.getShiny()||Float.compare(p.getScaleModifier(),1f)!=0||p.isBattleClone()||p.getSpecies()==null||!route.species().equals(p.getSpecies().getResourceIdentifier().toString())||p.getLevel()!=route.level()||p.getForm()!=p.getSpecies().getStandardForm()||p.getCurrentHealth()<=0||!e.getBehaviour().getMoving().getWalk().getCanWalk()||e.getBehaviour().getMoving().getWalk().getAvoidsLand())return false;
  var box=e.method_5829();if(box.field_1320-box.field_1323>route.width()+.001||box.field_1324-box.field_1321>route.width()+.001||box.field_1325-box.field_1322>route.height()+.001)return false;
  var pt=route.points().getFirst();var pos=new class_2338((int)Math.floor(pt.x()),(int)Math.floor(pt.y())-1,(int)Math.floor(pt.z()));if(!world.method_8398().method_12123(pos.method_10263()>>4,pos.method_10260()>>4))return false;
  var floor=world.method_8320(pos);if(!route.support().equals(class_7923.field_41175.method_10221(floor.method_26204()).toString())||!floor.method_26227().method_15769()||!CorrectedNativeFlightMotion.realAir(world,route.air()))return false;
  var m=route.width()/2+.12;var envelope=new class_238(pt.x()-m,pt.y(),pt.z()-m,pt.x()+m,pt.y()+route.height()+.12,pt.z()+m);
  return world.method_8587(e,envelope)&&world.method_8333(e,envelope,z->z instanceof class_1309&&z.method_5805()).isEmpty();
 }
 private boolean unique(PokemonEntity e,boolean present){int seen=0,count=0;UUID eid=e.method_5667(),pid=e.getPokemon().getUuid();for(var w:server.method_3738())for(var x:w.method_27909()){
   if(++count>8192)return false;if(x==e){if(!present||++seen>1)return false;continue;}
   if(x.method_5667().equals(eid)||x.method_5667().equals(pid))return false;
   if(x instanceof PokemonEntity q&&(CorrectedNativeFlightMotion.marked(q)||CorrectedNativeFlightMotion.pending(q)||q.getPokemon()!=null&&(q.getPokemon().getUuid().equals(eid)||q.getPokemon().getUuid().equals(pid))))return false;
  }return seen==(present?1:0);}
 private boolean retained(Pending p){return pending==p&&p.nativeEntity.equals(p.e.method_5667())&&p.nativePokemon.equals(p.e.getPokemon().getUuid())&&CorrectedNativeFlightMotion.original(world,p.e,route,p.nativeEntity,p.nativePokemon)&&unique(p.e,true);}
 private void quarantine(Pending p){p.phase=Phase.QUARANTINED;if(p.motion!=null)p.motion.close();}
 private void prepare(long now)throws GeneralSecurityException{
  var gen=worker.nextGeneration(now);if(gen==null||gen<1)return;
  var props=new PokemonProperties();props.setSpecies(route.species());props.setLevel(route.level());props.setAlpha(false);props.setShiny(false);props.setScaleModifier(1f);props.setOriginalTrainerType(OriginalTrainerType.NONE);props.setCustomProperties(List.of(UncatchableProperty.INSTANCE.uncatchable()));
  var e=props.createEntity(world,null);var pt=route.points().getFirst();e.method_5977(true);e.method_5814(pt.x(),pt.y(),pt.z());UncatchableProperty.INSTANCE.uncatchable().apply(e);
  if(!preparedShape(e)||!unique(e,false))return;
  var doc=base(gen,e);doc.put("species",route.species());doc.put("level",route.level());doc.put("positionMilli",START);doc.put("originalUnowned",true);doc.put("markerPresent",false);doc.put("observed",now);
  var signed=sign(PREPARED,doc,keys.prepared());var p=new Pending(gen,now,e,signed);pending=p;
  if(!worker.publish(PREPARED,signed))quarantine(p);
 }
 private void insert(Pending p,long now)throws GeneralSecurityException{
  var permit=worker.insertion(p.generation,hash(p.prepared),now);var j=json(permit,INSERT);var issued=exactLong(j,"issued");var expires=exactLong(j,"expires");
  if(issued==null||expires==null)return;
  var d=base(p);d.put("preparedSha",hash(p.prepared));d.put("issued",issued);d.put("expires",expires);d.put("insertOnce",true);
  if(issued<p.created||issued>now||expires!=issued+20||now>expires||!match(permit,INSERT,d)||!unique(p.e,false)||!preparedShape(p.e)||!p.e.method_5780(CorrectedNativeFlightMotion.PENDING_MARKER)){quarantine(p);return;}
  p.insertSha=hash(permit);p.insertExpires=expires;p.phase=Phase.INSERTED;p.inserted=now;loading=p.e;loadSeen=false;duplicate=false;
  boolean inserted;try{inserted=world.method_18768(p.e);}finally{loading=null;}
  if(!inserted||!loadSeen||duplicate||world.method_14190(p.nativeEntity)!=p.e||!unique(p.e,true)){quarantine(p);}
 }
 private void bound(Pending p,long now)throws GeneralSecurityException{
  if(now<=p.inserted)return;if(now>p.insertExpires||!CorrectedNativeFlightMotion.pending(p.e)||!exactStart(p.e)){quarantine(p);return;}
  if(!retained(p))return; // actual stock association may take a tick, bounded by insert expiry
  var d=base(p);d.put("preparedSha",hash(p.prepared));d.put("insertSha",p.insertSha);d.put("species",route.species());d.put("level",route.level());d.put("positionMilli",START);d.put("stockAssociation",true);d.put("markerPresent",false);d.put("originalUnowned",true);d.put("observed",now);
  var s=sign(BOUND,d,keys.bound());p.boundSha=hash(s);p.phase=Phase.BOUND;if(!worker.publish(BOUND,s))quarantine(p);
 }
 private void due(Pending p,long now)throws GeneralSecurityException{
  var permit=worker.due(p.generation,p.boundSha,now);var j=json(permit,DUE);var issued=exactLong(j,"issued");var due=exactLong(j,"due");var through=exactLong(j,"validThrough");
  if(issued==null||due==null||through==null)return;
  var d=base(p);d.put("boundSha",p.boundSha);d.put("corridor",CorrectedNativeFlightMotion.PIN);d.put("issued",issued);d.put("due",due);d.put("validThrough",through);d.put("positionMilli",START);d.put("oneUse",true);
  if(due<issued+2||due>issued+20||through!=due+107||now>due||!match(permit,DUE,d)||p.attemptedDue){quarantine(p);return;}
  if(now<due)return;
  var q=worker.durable(p.generation,now);if(q==null||!q.exact(p.boundSha,hash(permit),null,null)||!retained(p)||!exactStart(p.e)||!CorrectedNativeFlightMotion.pending(p.e)){quarantine(p);return;}
  p.attemptedDue=true;p.dueSha=hash(permit);p.dueTick=due;p.validThrough=through;
  var auth=new CorrectedNativeFlightMotion.Authority(){
   public boolean current(class_3218 w,PokemonEntity e,CorrectedNativeFlightMotion.Route r,long tick){return w==world&&e==p.e&&r==route&&CorrectedFlightLifecycleHost.this.current(tick)&&retained(p)&&p.attemptedDue&&tick>=p.dueTick&&tick<=p.validThrough;}
   public boolean moved(class_3218 w,PokemonEntity e,CorrectedNativeFlightMotion.Route r,CorrectedNativeFlightMotion.Point from,CorrectedNativeFlightMotion.Point to,long tick){return current(w,e,r,tick)&&from.distance(to)<=CorrectedNativeFlightMotion.STEP+1e-6;}
   public void held(class_3218 w,PokemonEntity e,CorrectedNativeFlightMotion.Route r,String cause,long tick){}
  };
  var m=CorrectedNativeFlightMotion.handoffPending(true,world,p.e,route,auth,now,false);
  if(m==null){quarantine(p);return;}
  p.motion=m;p.phase=Phase.MOVING;
  var a=base(p);a.put("boundSha",p.boundSha);a.put("dueSha",p.dueSha);a.put("due",p.dueTick);a.put("observed",now);a.put("positionMilli",START);a.put("stockAssociation",true);a.put("markerPresent",CorrectedNativeFlightMotion.marked(p.e));a.put("nativeGuardMounted",CorrectedNativeFlightMotion.guardMounted());a.put("noGravity",p.e.method_5740());a.put("flyPose",p.e.isFlying());var arm=sign(ARM,a,keys.arm());p.armSha=hash(arm);
  if(!worker.publish(ARM,arm))quarantine(p);
 }
 private void move(Pending p,long now)throws GeneralSecurityException{
  if(now<=p.dueTick)return;var result=p.motion.advance(now);if(result==CorrectedNativeFlightMotion.Result.ADVANCED)return;
  if(result!=CorrectedNativeFlightMotion.Result.LANDED&&result!=CorrectedNativeFlightMotion.Result.HELD){quarantine(p);return;}
  p.status=result==CorrectedNativeFlightMotion.Result.LANDED?"LANDED":"HELD";p.phase=Phase.STOPPED;
  var d=base(p);d.put("armSha",p.armSha);d.put("dueSha",p.dueSha);d.put("status",p.status);d.put("moves",p.motion.steps());d.put("positionMilli",point(p.e));d.put("markerPresent",CorrectedNativeFlightMotion.marked(p.e));d.put("nativeGuardMounted",CorrectedNativeFlightMotion.guardMounted());d.put("landingPose",p.motion.landed());d.put("noGravity",p.e.method_5740());d.put("observed",now);
  var t=sign(END,d,keys.terminal());p.endSha=hash(t);p.motion.close();if(!worker.publish(END,t))quarantine(p);
 }
 private void remove(Pending p,long now)throws GeneralSecurityException{remove(p,now,worker.removal(p.generation,now));}
 private void remove(Pending p,long now,Signed permit)throws GeneralSecurityException{
  if(p.removeSha!=null)return;var j=json(permit,REMOVE);var issued=exactLong(j,"issued");var expires=exactLong(j,"expires");if(issued==null||expires==null)return;
  var durable=worker.durable(p.generation,now);if(durable==null||!durable.exact(p.boundSha,p.dueSha,p.armSha,p.endSha))return;
  var d=base(p);d.put("boundSha",p.boundSha);d.put("dueSha",p.dueSha);d.put("armSha",p.armSha);d.put("endSha",p.endSha);d.put("reason","LANDED".equals(p.status)?"CIRCUIT_COMPLETED":"HELD_OR_UNCERTAIN");d.put("issued",issued);d.put("expires",expires);d.put("removeOnce",true);
  if(now<issued||now>expires||expires!=issued+20||!match(permit,REMOVE,d)||!retained(p)||(!CorrectedNativeFlightMotion.pending(p.e)&&!CorrectedNativeFlightMotion.marked(p.e)))return;
  p.removeSha=hash(permit);if(p.motion!=null)p.motion.close();p.e.method_31472();
  if(!p.e.method_31481()||!unique(p.e,false)||!server.method_3723(false,true,true)||!unique(p.e,false)||world.method_8510()!=now){quarantine(p);return;}
  var f=base(p);f.put("boundSha",p.boundSha);f.put("dueSha",p.dueSha);f.put("armSha",p.armSha);f.put("endSha",p.endSha);f.put("removeSha",p.removeSha);f.put("observed",now);f.put("flushTick",now);f.put("boot",hex(runtimePermit.boot()));f.put("actualRemoval",true);f.put("explicitFlush",true);f.put("loadedAbsence",true);
  if(worker.publish(FLUSH,sign(FLUSH,f,keys.flush())))p.phase=Phase.FLUSHED;else quarantine(p);
 }
 private static UUID uuidHex(String s){if(s==null||!s.matches("[a-f0-9]{32}")||s.equals("0".repeat(32)))return null;return UUID.fromString(s.substring(0,8)+"-"+s.substring(8,12)+"-"+s.substring(12,16)+"-"+s.substring(16,20)+"-"+s.substring(20));}
 /** A persisted marker may be removed after restart only via a separate
  * independently signed exact removal permit and the actual loaded original.
  * This path never adopts it for movement, makes a replacement, or creates a
  * new bound/arm/terminal. Unloaded or missing originals remain unresolved. */
 private boolean recover(long now)throws GeneralSecurityException{
  var permit=worker.recoveryRemoval(now);if(permit==null)return false;var j=json(permit,REMOVE);var gen=exactLong(j,"generation");var issued=exactLong(j,"issued");var expires=exactLong(j,"expires");
  if(gen==null||gen<1||issued==null||expires==null||issued>now||now>expires||expires!=issued+20)return true;
  var eid=uuidHex(j.get("entity").getAsString());var pid=uuidHex(j.get("pokemon").getAsString());if(eid==null||pid==null||eid.equals(pid))return true;
  var loaded=world.method_14190(eid);if(!(loaded instanceof PokemonEntity e)||e.getPokemon()==null||!pid.equals(e.getPokemon().getUuid())||(!CorrectedNativeFlightMotion.marked(e)&&!CorrectedNativeFlightMotion.pending(e))||!CorrectedNativeFlightMotion.original(world,e,route,eid,pid)||!unique(e,true))return true;
  var durable=worker.durable(gen,now);if(durable==null)return true;
  var p=new Pending(gen,now,e,null);p.phase=Phase.QUARANTINED;p.boundSha=durable.boundSha();p.dueSha=durable.dueSha();p.armSha=durable.armSha();p.endSha=durable.endSha();
  p.status="CIRCUIT_COMPLETED".equals(j.get("reason").getAsString())?"LANDED":null;
  var d=base(p);d.put("boundSha",p.boundSha);d.put("dueSha",p.dueSha);d.put("armSha",p.armSha);d.put("endSha",p.endSha);d.put("reason","LANDED".equals(p.status)?"CIRCUIT_COMPLETED":"HELD_OR_UNCERTAIN");d.put("issued",issued);d.put("expires",expires);d.put("removeOnce",true);
  if(!match(permit,REMOVE,d))return true;pending=p;remove(p,now,permit);return true;
 }
 private void tick(){
  long now=world.method_8510();if(!current(now)){if(pending!=null)quarantine(pending);return;}
  try{if(pending==null){if(!recover(now))prepare(now);return;}var p=pending;
   if(p.phase!=Phase.FLUSHED&&p.phase!=Phase.PREPARED&&p.removeSha==null){var removal=worker.removal(p.generation,now);if(removal!=null){remove(p,now,removal);return;}}
   switch(p.phase){case PREPARED->insert(p,now);case INSERTED->bound(p,now);case BOUND->due(p,now);case MOVING->move(p,now);case STOPPED,QUARANTINED->remove(p,now);case FLUSHED->{if(worker.retired(p.generation,now)&&unique(p.e,false))pending=null;}}
  }catch(GeneralSecurityException|RuntimeException|LinkageError denied){if(pending!=null)quarantine(pending);}
 }
 @Override public void close(){if(server.method_18854()){closed=true;if(pending!=null)quarantine(pending);ACTIVE.remove(server,this);}}
}
