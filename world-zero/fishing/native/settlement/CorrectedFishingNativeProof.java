package origins.fishing;
import com.google.gson.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.util.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.nio.channels.FileChannel;
import java.nio.file.attribute.BasicFileAttributes;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Opaque exact native READY and actual post-discard F005 spawn proofs. OFF. */
final class CorrectedFishingNativeProof{
 static final String STAGE=CorrectedMeltwaterPhysicalReview.STAGE,GEOMETRY=CorrectedMeltwaterPhysicalReview.GEOMETRY,PACKSET=CorrectedMeltwaterPhysicalReview.PACKSET,PHYSICAL=CorrectedMeltwaterPhysicalReview.SOURCE,SITE="lower-meltwater-pocket",READY="origins/corrected-woodland-native-fishing-ready/1",SPAWN="origins/corrected-woodland-native-fishing-spawn/1",ENTITY="origins/corrected-woodland-native-fishing-entity-save/1",EMPTY="origins/corrected-woodland-native-fishing-known-empty/1";
 record Seat(UUID owner,UUID world,UUID deployment,UUID session,UUID nonce,UUID bobber,String leaseSha,String cueSha,String runtime){}
 interface Host extends CorrectedMeltwaterPhysicalReview.Custody{
  Seat exactCurrentReady(class_3218 w,class_3222 p,class_1536 hook);
  boolean exactDurableReadyLease(class_3218 w,Seat seat);
  boolean exactGlobalPreparedIdentity(class_3218 w,Seat seat,PokemonEntity entity);
  boolean exactActorSeat(class_3218 w,class_3222 p,Seat seat);
  default boolean exactLegacyFishingOff(class_3218 w){return false;}
 }
 static boolean uuid(UUID id){return id!=null&&(id.getMostSignificantBits()!=0||id.getLeastSignificantBits()!=0);}
 static boolean sh(String s){return s!=null&&s.matches("[0-9a-f]{64}")&&!s.equals("0".repeat(64));}
 static String sha(byte[] data){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(data));}catch(Exception e){throw new IllegalStateException(e);}}
 static byte[] json(Map<String,Object> map){return new GsonBuilder().disableHtmlEscaping().serializeNulls().create().toJson(new TreeMap<>(map)).getBytes(StandardCharsets.US_ASCII);}
 static byte[] sign(String schema,byte[] raw,byte[] key)throws Exception{if(key==null||key.length!=32||Arrays.equals(key,new byte[32]))throw new IllegalArgumentException("independent native fishing proof key");var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(key,"HmacSHA256"));mac.update((schema+"\0").getBytes(StandardCharsets.US_ASCII));return mac.doFinal(raw);}
 static String rod(class_1799 item,class_5455 reg){if(item==null||item.method_7960()||item.method_7947()!=1||!item.method_31574(class_1802.field_8378))return null;try{var tag=class_1799.field_24671.encodeStart(reg.method_57093(class_2509.field_11560),item.method_46651(1)).getOrThrow();return sha(("origins/iceglass-native-unit/1\n"+tag.toString()).getBytes(StandardCharsets.UTF_8));}catch(RuntimeException|LinkageError failure){return null;}}
 static final class ReadyToken{
  private final Seat seat;private final long worldTick;private final int callbackTick,selected,readyLeft;private final List<Integer> bank;private final String rod;private final class_3222 actor;private final class_1536 hook;private final class_3218 world;
  private ReadyToken(Seat s,long t,int c,String rod,int selected,int readyLeft,List<Integer> bank,class_3222 p,class_1536 hook,class_3218 world){seat=s;worldTick=t;callbackTick=c;this.rod=rod;this.selected=selected;this.readyLeft=readyLeft;this.bank=List.copyOf(bank);actor=p;this.hook=hook;this.world=world;}
  Map<String,Object> identity(String schema){return CorrectedFishingPhysicalWire.identity(seat,schema);}
  byte[] canonical(){return CorrectedFishingPhysicalWire.ready(seat,worldTick,callbackTick,rod);}
  String proofSha(){return sha(canonical());}byte[] seal(byte[] key)throws Exception{return sign(READY,canonical(),key);}
  static final String ACTOR="origins/corrected-woodland-fishing-actor-site/1";
  byte[] actorSite(){return CorrectedFishingPhysicalWire.actor(seat,proofSha(),worldTick,callbackTick,rod,selected,bank,readyLeft);}
  byte[] sealActor(byte[] key)throws Exception{return sign(ACTOR,actorSite(),key);}String actorSha(){return sha(actorSite());}long deadline(){return worldTick+readyLeft-1;}
  Seat seat(){return seat;}class_3222 player(){return actor;}class_1536 original(){return hook;}class_3218 world(){return world;}long worldTick(){return worldTick;}int callbackTick(){return callbackTick;}
 }
 static ReadyToken observe(Host host,CorrectedNativeOwnerFence fence,class_3218 w,class_3222 p,class_1536 hook){
  if(host==null||fence==null||w==null||p==null||hook==null)return null;
  try{var server=w.method_8503();var fs=fence.scope();if(!STAGE.equals(fs.stage())||!GEOMETRY.equals(fs.geometry())||!PACKSET.equals(fs.packset())||!fence.accepts(server,fs)||!server.method_18854()||server.method_30002()!=w||p.method_37908()!=w||hook.method_37908()!=w||p.field_7513!=hook||hook.method_6947()!=p||hook.method_31481()||hook.method_26957()!=null||!FrostpineNativeBite.actualWaterCell(p,hook)||!p.method_5805()||!p.method_24828()||!FabricFrostpineReel.onAuthenticatedAdventure(FabricFrostpineReel.exactConnectionField(),p,w)||!CorrectedMeltwaterPhysicalReview.inspect(w,host))return null;
   long tick=w.method_8510();int callback=server.method_3780(),left=FrostpineNativeBite.readyFromNative(p,hook);if(tick<0||tick>Long.MAX_VALUE-680||callback<0||left<1||left>40||!host.exactLegacyFishingOff(w))return null;
   var s=host.exactCurrentReady(w,p,hook);if(s==null||!s.owner.equals(p.method_5667())||!s.bobber.equals(hook.method_5667())||!s.deployment.equals(fs.deployment())||!s.world.equals(fs.world())||p.method_45163()==null||!s.session.equals(p.method_45163().comp_1085())||!Arrays.asList(s.owner,s.world,s.deployment,s.session,s.nonce,s.bobber).stream().allMatch(CorrectedFishingNativeProof::uuid)||new HashSet<>(List.of(s.owner,s.world,s.deployment,s.session,s.nonce,s.bobber)).size()!=6||!sh(s.leaseSha)||!sh(s.cueSha)||!fs.runtime().equals(s.runtime)||!host.exactActorSeat(w,p,s)||!host.exactDurableReadyLease(w,s)||!s.equals(host.exactCurrentReady(w,p,hook)))return null;
   var cell=new FrostpineReelGate.Cell((int)Math.floor(hook.method_23317()),(int)Math.floor(hook.method_23318()),(int)Math.floor(hook.method_23321()));var bank=bank(p);if(!FrostpineReelGate.POOL.contains(cell)||bank==null)return null;int selected=p.method_31548().field_7545;if(selected<0||selected>8)return null;String rod=rod(p.method_31548().method_5438(selected),w.method_30349());if(!sh(rod))return null;return new ReadyToken(s,tick,callback,rod,selected,left,bank,p,hook,w);
  }catch(ReflectiveOperationException|RuntimeException|LinkageError refusal){return null;}
 }
 static List<Integer> bank(class_3222 p){
  for(int[] pos:new int[][]{{-1289,105,-441},{-1287,105,-440}})if((int)Math.floor(p.method_23317())==pos[0]&&(int)Math.floor(p.method_23318())==pos[1]&&(int)Math.floor(p.method_23321())==pos[2])return List.of(pos[0],pos[1],pos[2]);return null;
 }
 static boolean currentBeforeDiscard(Host host,ReadyToken r){
  if(host==null||r==null)return false;
  try{var w=r.world;var p=r.actor;var h=r.hook;var srv=w.method_8503();var cell=new FrostpineReelGate.Cell((int)Math.floor(h.method_23317()),(int)Math.floor(h.method_23318()),(int)Math.floor(h.method_23321()));
   return srv.method_18854()&&p.method_37908()==w&&p.method_5805()&&p.method_24828()&&p.field_7513==h&&p.method_45163()!=null&&r.seat.session.equals(p.method_45163().comp_1085())&&h.method_37908()==w&&!h.method_31481()&&h.method_6947()==p&&h.method_26957()==null&&FrostpineNativeBite.actualWaterCell(p,h)&&FrostpineNativeBite.readyFromNative(p,h)>0&&FrostpineNativeBite.readyFromNative(p,h)<=r.readyLeft&&FrostpineReelGate.POOL.contains(cell)&&r.bank.equals(bank(p))&&p.method_31548().field_7545==r.selected&&host.exactLegacyFishingOff(w)&&w.method_8510()>=r.worldTick&&w.method_8510()<=r.deadline()&&srv.method_3780()>=r.callbackTick&&srv.method_3780()-r.callbackTick<=40&&w.method_8510()-r.worldTick==srv.method_3780()-r.callbackTick&&r.rod.equals(rod(p.method_31548().method_5438(p.method_31548().field_7545),w.method_30349()))&&CorrectedMeltwaterPhysicalReview.inspect(w,host)&&host.exactActorSeat(w,p,r.seat)&&host.exactDurableReadyLease(w,r.seat);
  }catch(RuntimeException|LinkageError refused){return false;}
 }
 static String planSha(CorrectedOwnerPermit.Plan p){
  var o=new TreeMap<String,Object>();o.put("schema","origins/corrected-owner-fence/1");o.put("stage",p.stage());o.put("geometry",p.geometry());o.put("packset",p.packset());o.put("world",p.world().toString());o.put("deployment",p.deployment().toString());o.put("owner",p.owner().toString());o.put("session",p.session().toString());o.put("nonce",p.nonce().toString());o.put("lane",p.lane());o.put("revision",p.revision());o.put("observed",p.observed());o.put("expires",p.expires());o.put("intent",p.intent());return sha(json(o));
 }
 static boolean exactPlan(ReadyToken r,CorrectedOwnerPermit.Plan p){
  return r!=null&&p!=null&&p.revision()>0&&sh(p.intent())&&p.observed()>=0&&p.expires()>=p.observed()&&p.expires()-p.observed()<=80&&"FISHING".equals(p.lane())&&STAGE.equals(p.stage())&&GEOMETRY.equals(p.geometry())&&PACKSET.equals(p.packset())&&p.owner().equals(r.seat.owner)&&p.world().equals(r.seat.world)&&p.deployment().equals(r.seat.deployment)&&p.session().equals(r.seat.session)&&p.nonce().equals(r.seat.nonce)&&p.observed()<=r.worldTick&&r.worldTick<=p.expires();
 }
 static boolean sameReady(ReadyToken r,CorrectedNativeOwnerFence.WriteToken token){
  if(r==null||token==null||!exactPlan(r,token.plan()))return false;
  return r.world.method_8510()>=r.worldTick&&r.world.method_8510()<=r.deadline()&&r.world.method_8503().method_3780()>=r.callbackTick&&r.world.method_8503().method_3780()-r.callbackTick<=40&&r.world.method_8510()-r.worldTick==r.world.method_8503().method_3780()-r.callbackTick&&r.hook.method_31481()&&r.hook.method_35049()==class_1297.class_5529.field_26999&&r.hook.method_6947()==r.actor&&r.actor.field_7513==null;
 }
 static final class SpawnToken{
  private final ReadyToken ready;private final PokemonEntity entity;private final UUID entityId,pokemonId;private final long worldTick;private final int callbackTick;
  private SpawnToken(ReadyToken r,PokemonEntity e){ready=r;entity=e;entityId=e.method_5667();pokemonId=e.getPokemon().getUuid();worldTick=r.world.method_8510();callbackTick=r.world.method_8503().method_3780();}
  byte[] canonical(){return CorrectedFishingPhysicalWire.spawn(ready.seat,ready.proofSha(),entityId,pokemonId,worldTick,callbackTick);}
  String proofSha(){return sha(canonical());}byte[] seal(byte[] key)throws Exception{return sign(SPAWN,canonical(),key);}
  PokemonEntity entity(){return entity;}UUID entityId(){return entityId;}UUID pokemonId(){return pokemonId;}ReadyToken ready(){return ready;}long worldTick(){return worldTick;}
 }
 static boolean exactSpecimen(class_3218 w,PokemonEntity e){try{var p=e.getPokemon();var species=p.getSpecies();return !e.method_31481()&&e.method_37908()==w&&w.method_14190(e.method_5667())==e&&species!=null&&"cobblemon:psyduck".equals(species.getResourceIdentifier().toString())&&e.getForm()==species.getStandardForm()&&p.getLevel()==3&&e.isUncatchable()&&!e.isBattleClone()&&e.getBattleId()==null&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getStoreCoordinates().get()==null&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getEntity()==e&&uuid(p.getUuid());}catch(RuntimeException|LinkageError refusal){return false;}}
 static SpawnToken afterActualInsertion(Host host,ReadyToken r,CorrectedNativeOwnerFence.WriteToken token,PokemonEntity e){
  if(host==null||e==null||!sameReady(r,token)||!r.world.method_8503().method_18854()||!CorrectedMeltwaterPhysicalReview.inspect(r.world,host)||!exactSpecimen(r.world,e)||e.method_23317()!=FrostpinePsyduckReadiness.X||e.method_23318()!=FrostpinePsyduckReadiness.Y||e.method_23321()!=FrostpinePsyduckReadiness.Z||!MeltwaterF005Spawn.contained(e.method_5829())||!host.exactGlobalPreparedIdentity(r.world,r.seat,e))return null;
  if(new HashSet<>(List.of(r.seat.owner,r.seat.world,r.seat.deployment,r.seat.session,r.seat.nonce,r.seat.bobber,e.method_5667(),e.getPokemon().getUuid())).size()!=8)return null;return new SpawnToken(r,e);
 }
 static final class SavedToken{
  private final SpawnToken spawn;private final long flushTick;private final String file,nbt;
  private SavedToken(SpawnToken s,long tick,String file,String nbt){spawn=s;flushTick=tick;this.file=file;this.nbt=nbt;}
  byte[] canonical(){return CorrectedFishingPhysicalWire.saved(spawn.ready.seat,spawn.proofSha(),spawn.entityId,spawn.pokemonId,flushTick,file,nbt);}
  String proofSha(){return sha(canonical());}byte[] seal(byte[] key)throws Exception{return sign(ENTITY,canonical(),key);}
  SpawnToken spawn(){return spawn;}long flushTick(){return flushTick;}
 }
 interface SaveHost{
  boolean exactNativeEntityStillFrozen(class_3218 world,SpawnToken spawn);
  Path exactEntityDirectory(class_3218 world);
  boolean stillFrozen(SaveTicket ticket);
 }
 static final class SaveTicket{
  private final SpawnToken spawn;private final long tick;private final int cx,cz;private final Path directory;private final class_2487 pokemon;private final Thread nativeThread;
  private SaveTicket(SpawnToken s,long tick,int cx,int cz,Path directory,class_2487 pokemon){spawn=s;this.tick=tick;this.cx=cx;this.cz=cz;this.directory=directory;this.pokemon=pokemon.method_10553();nativeThread=Thread.currentThread();}
 }
 static SaveTicket flushExact(SpawnToken spawn,SaveHost host){
  if(spawn==null||host==null)return null;var w=spawn.ready.world;var e=spawn.entity;
  try{
   if(!w.method_8503().method_18854()||!exactSpecimen(w,e)||!spawn.entityId.equals(e.method_5667())||!spawn.pokemonId.equals(e.getPokemon().getUuid())||!host.exactNativeEntityStillFrozen(w,spawn))return null;
   long tick=w.method_8510();if(tick<spawn.worldTick||tick>spawn.ready.worldTick+80)return null;int cx=(int)Math.floor(e.method_23317())>>4,cz=(int)Math.floor(e.method_23321())>>4;
   if(cx!=-81||cz!=-28)return null; // exact local source entity chunk only; do not force-load or search arbitrary chunks
   var directory=host.exactEntityDirectory(w);if(directory==null||!directory.isAbsolute()||!directory.equals(directory.normalize())||!"entities".equals(directory.getFileName().toString()))return null;
   var nativeTag=e.method_5647(new class_2487());if(!nativeTag.method_10573("Pokemon",10)||nativeTag.method_10573("Tethering",10)||nativeTag.method_10573("BattleId",11))return null;var pokemon=nativeTag.method_10562("Pokemon");
   w.method_14176(null,true,false); // actual synchronous server entity-manager flush; ordinary autosave not evidence
   if(!exactSpecimen(w,e)||!host.exactNativeEntityStillFrozen(w,spawn)||w.method_8510()!=tick||((int)Math.floor(e.method_23317())>>4)!=cx||((int)Math.floor(e.method_23321())>>4)!=cz)return null;
   return new SaveTicket(spawn,tick,cx,cz,directory,pokemon);
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 static SavedToken readback(SaveTicket ticket,SaveHost host)throws Exception{
  if(ticket==null||host==null||Thread.currentThread()==ticket.nativeThread||!host.stillFrozen(ticket))return null;var dir=ticket.directory;
  if(!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path file=dir.resolve("r."+Math.floorDiv(ticket.cx,32)+"."+Math.floorDiv(ticket.cz,32)+".mca");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var a=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(a.fileKey()==null||a.size()<8192||a.size()>64L*1024*1024)return null;byte[] bytes;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)a.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=a.size())return null;bytes=b.array();}
  try(var d=FileChannel.open(dir,StandardOpenOption.READ)){d.force(true);}var b=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(file))||!host.stillFrozen(ticket))return null;
  var found=readImmutableEntity(bytes,file.getFileName(),ticket.cx,ticket.cz,ticket.spawn.entityId,ticket.pokemon);
  if(found==null||!host.stillFrozen(ticket))return null;return new SavedToken(ticket.spawn,ticket.tick,sha(bytes),sha(found.toString().getBytes(StandardCharsets.UTF_8)));
 }
 /** Actual native RegionFile/NBT parser; no native token may be minted here. */
 static class_2487 readImmutableEntity(byte[] bytes,Path fileName,int cx,int cz,UUID entityId,class_2487 pokemon)throws Exception{
  if(bytes==null||bytes.length<8192||fileName==null||!fileName.toString().equals("r."+Math.floorDiv(cx,32)+"."+Math.floorDiv(cz,32)+".mca")||!uuid(entityId)||pokemon==null)return null;
  int i=Math.floorMod(cx,32)+32*Math.floorMod(cz,32);int loc=ByteBuffer.wrap(bytes).getInt(i*4);long offset=4096L*(loc>>>8);if(offset<8192||offset+5>bytes.length||(bytes[(int)offset+4]&128)!=0)return null; // no external .mcc alias
  var tmp=Files.createTempDirectory("origins-fishing-immutable-entity-");Path copy=tmp.resolve(fileName);class_2487 found=null;
  try{
   Files.write(copy,bytes,StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE);
   try(var region=new class_2861(new class_9240("origins-fishing-readonly-copy",class_1937.field_25179,"entities"),copy,tmp,false)){
    var pos=new class_1923(cx,cz);if(!region.method_21879(pos))return null;try(var stream=region.method_21873(pos)){if(stream==null)return null;var root=class_2507.method_10625(stream,class_2505.method_53899(8*1024*1024));if(root.method_10550("DataVersion")!=3955||!root.method_10573("Position",11)||!Arrays.equals(root.method_10561("Position"),new int[]{cx,cz})||!(root.method_10580("Entities") instanceof class_2499 list)||list.size()>4096)return null;
     for(var n:list){if(!(n instanceof class_2487 m))return null;if(!m.method_25928("UUID")||!entityId.equals(m.method_25926("UUID")))continue;if(found!=null||!"cobblemon:pokemon".equals(m.method_10558("id"))||!m.method_10573("Pokemon",10)||m.method_10573("BattleId",11)||m.method_10573("Tethering",10)||!pokemon.equals(m.method_10562("Pokemon")))return null;found=m;}
    }
   }
   return found;
  }finally{Files.deleteIfExists(copy);Files.deleteIfExists(tmp);}
 }
 static final class EmptyObservation{
  private final ReadyToken ready;private final long tick;private final int callback;private final UUID disposed;
  private EmptyObservation(ReadyToken r,PokemonEntity entity){ready=r;tick=r.world.method_8510();callback=r.world.method_8503().method_3780();disposed=entity==null?new UUID(0,0):entity.method_5667();}
  UUID bobber(){return ready.seat.bobber;}UUID disposed(){return disposed;}long tick(){return tick;}
 }
 static final class EmptyToken{
  private final EmptyObservation observation;private final String terminalSha;
  private EmptyToken(EmptyObservation o,String terminal){observation=o;terminalSha=terminal;}
  byte[] canonical(){var r=observation.ready;return CorrectedFishingPhysicalWire.empty(r.seat,r.proofSha(),observation.tick,observation.callback,terminalSha);}
  byte[] seal(byte[] key)throws Exception{return sign(EMPTY,canonical(),key);}
 }
 static EmptyObservation observeEmpty(ReadyToken r,CorrectedNativeOwnerFence.WriteToken token,PokemonEntity entity){
  if(!sameReady(r,token)||!r.world.method_8503().method_18854()||entity!=null&&(!entity.method_31481()||r.world.method_14190(entity.method_5667())!=null))return null;
  return new EmptyObservation(r,entity);
 }
 interface EmptyHost{String exactDurableKnownEmptySite(EmptyObservation observation);}
 /** Worker-side durable terminal join; never call game-state APIs from this method. */
 static EmptyToken settleEmpty(EmptyObservation observation,EmptyHost host){
  if(observation==null||host==null)return null;String terminal=host.exactDurableKnownEmptySite(observation);return sh(terminal)?new EmptyToken(observation,terminal):null;
 }
 private CorrectedFishingNativeProof(){}
}
