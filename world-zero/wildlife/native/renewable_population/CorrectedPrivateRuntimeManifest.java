package origins.nativeproof;

import com.google.gson.*;
import com.google.gson.reflect.TypeToken;
import com.google.gson.stream.JsonReader;
import com.google.gson.stream.JsonWriter;
import java.io.*;
import java.lang.reflect.RecordComponent;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.security.*;
import java.security.spec.X509EncodedKeySpec;
import java.time.Instant;
import java.util.*;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
import origins.equipment.CorrectedEquipmentPrivateFactory;
import origins.workshop.CorrectedProfessionEconomyFactory;
import origins.fishing.CorrectedFishingFactory;

/** Explicit, operator-signed data-only startup manifest. No callbacks or
 * caller-defined native effect implementations are decoded. All referenced
 * bytes are read once from exact private files and checked by SHA-256. */
public final class CorrectedPrivateRuntimeManifest {
 private static final String SCHEMA="origins/private-runtime-operator-data/1";
 private static final Set<PosixFilePermission> PRIVATE=PosixFilePermissions.fromString("rw-------");
 private static final int MAX_DATA=64*1024*1024;
 private static final Gson CANON=new GsonBuilder().disableHtmlEscaping().create();
 private CorrectedPrivateRuntimeManifest(){}
 public record Geometry(byte[] pair,byte[] solo,Map<String,byte[]> pairs,Map<String,byte[]> solos,Map<String,byte[]> lower,byte[] returns,byte[] egg,byte[] anchors,byte[] roots){
  CorrectedPartyDungeonFactory.Geometry actual(){return new CorrectedPartyDungeonFactory.Geometry(pair,solo,pairs,solos,lower,returns,egg,anchors,roots);}
 }
 public record Party(Path events,Geometry geometry,CorrectedPartyDungeonFactory.Keys keys,CorrectedPrivateProvisioning.RetirementReview retirement){}
 public record Gear(byte[] basic,byte[] recipes,byte[] roles,CorrectedEquipmentPrivateFactory.Keys keys,Path profiles,Path controls,Path requests,Path responses,CorrectedIntegratedUnitFactory.SignatureReview signatureReview){}
 public record Reward(byte[] rewardProfile,byte[] xpProfile,byte[] freshOrigin,byte[] rewardReceipt,byte[] xpReceipt,byte[] factionKey,byte[] progressionIngress){}
 public record Fishing(Path root,Map<String,byte[]> keys){}
 public record Profession(CorrectedProfessionEconomyFactory.Paths paths,CorrectedProfessionEconomyFactory.Keys keys,CorrectedPrivateProvisioning.Procurement procurement,Fishing fishing){}
 public record Installer(Path signerRoot,Path ownerCache,String operatorReviewerPin,String fenceActivationPin,SecretKey ownerFrameKey,SecretKey coordinatorKey){}
 public record Document(String schema,UUID boot,Path world,String runtimeSha,byte[] permit,byte[] permitSignature,byte[] permitPublicKey,Path adapterReview,CorrectedCoreRuntimeAssembly.Config core,Party party,CorrectedPrivateProvisioning.Combat combat,CorrectedPrivateProvisioning.Drop drop,CorrectedPrivateProvisioning.Progression progression,Gear gear,Reward rewards,CorrectedPrivateProvisioning.Capture capture,CorrectedPrivateProvisioning.Population population,Profession profession,CorrectedPrivateProvisioning.Faction faction,Installer installer){}
 private static void need(boolean yes,String message){if(!yes)throw new IllegalArgumentException(message);}
 private static Path absolute(String value){Path p=Path.of(value);need(p.isAbsolute()&&p.equals(p.normalize()),"exact absolute private path");return p;}
 private static byte[] privateBytes(Path p,int max)throws IOException{
  need(p!=null&&p.isAbsolute()&&p.equals(p.toRealPath())&&!Files.isSymbolicLink(p),"exact original private file");
  var before=Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  need(before.isRegularFile()&&before.permissions().equals(PRIVATE)&&before.size()>0&&before.size()<=max&&((Number)Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)).longValue()==1,"bounded owned private regular file");
  need(before.owner().equals(Files.getOwner(p.getParent(),LinkOption.NOFOLLOW_LINKS)),"private file owner changed");
  byte[] raw=new byte[Math.toIntExact(before.size())];
  try(var ch=FileChannel.open(p,StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){var b=ByteBuffer.wrap(raw);while(b.hasRemaining())if(ch.read(b)<0)throw new EOFException();need(ch.size()==before.size(),"private file length changed");}
  var after=Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  need(Objects.equals(before.fileKey(),after.fileKey())&&before.size()==after.size()&&before.lastModifiedTime().equals(after.lastModifiedTime())&&before.permissions().equals(after.permissions())&&p.equals(p.toRealPath()),"private file changed while reading");
  return raw;
 }
 private static String sha(byte[] raw){return CorrectedWoodlandRuntimeComposition.sha(raw);}
 private static byte[] fileRef(JsonElement e,int max)throws IOException{
  need(e.isJsonObject(),"exact private file reference");var o=e.getAsJsonObject();
  need(o.keySet().equals(Set.of("path","sha256"))&&o.get("path").isJsonPrimitive()&&o.get("sha256").isJsonPrimitive(),"exact private file reference fields");
  var raw=privateBytes(absolute(o.get("path").getAsString()),max);need(sha(raw).equals(o.get("sha256").getAsString()),"private reference digest changed");return raw;
 }
 private static JsonElement sort(JsonElement e){
  if(e.isJsonObject()){var o=new JsonObject();new TreeSet<>(e.getAsJsonObject().keySet()).forEach(k->o.add(k,sort(e.getAsJsonObject().get(k))));return o;}
  if(e.isJsonArray()){var a=new JsonArray();for(var x:e.getAsJsonArray())a.add(sort(x));return a;}return e;
 }
 private static byte[] canonical(JsonElement e){return CANON.toJson(sort(e)).getBytes(StandardCharsets.UTF_8);}
 private static Gson codec(){
  return new GsonBuilder().registerTypeAdapter(Path.class,(JsonDeserializer<Path>)(e,t,c)->{need(e.isJsonPrimitive()&&e.getAsJsonPrimitive().isString(),"private path string");return absolute(e.getAsString());})
   .registerTypeAdapter(byte[].class,(JsonDeserializer<byte[]>)(e,t,c)->{try{return fileRef(e,MAX_DATA);}catch(IOException x){throw new JsonParseException("private data reference",x);}})
   .registerTypeAdapter(SecretKey.class,(JsonDeserializer<SecretKey>)(e,t,c)->{try{var raw=fileRef(e,32);need(raw.length==32&&!Arrays.equals(raw,new byte[32]),"independent HMAC key");return new SecretKeySpec(raw,"HmacSHA256");}catch(IOException x){throw new JsonParseException("private key reference",x);}})
   .registerTypeAdapter(PublicKey.class,(JsonDeserializer<PublicKey>)(e,t,c)->{try{return KeyFactory.getInstance("Ed25519").generatePublic(new X509EncodedKeySpec(fileRef(e,256)));}catch(Exception x){throw new JsonParseException("independent signer public key",x);}})
   .registerTypeAdapterFactory(new TypeAdapterFactory(){public <T> TypeAdapter<T> create(Gson gson,TypeToken<T> type){
    if(!type.getRawType().isRecord())return null;
    var known=new TreeSet<String>();for(RecordComponent c:type.getRawType().getRecordComponents())known.add(c.getName());
    TypeAdapter<T> delegate=gson.getDelegateAdapter(this,type);var tree=gson.getAdapter(JsonElement.class);
    return new TypeAdapter<T>(){public void write(JsonWriter out,T v)throws IOException{delegate.write(out,v);}
     public T read(JsonReader in)throws IOException{JsonElement e=tree.read(in);need(e!=null&&e.isJsonObject()&&e.getAsJsonObject().keySet().equals(known),"exact operator record "+type.getRawType().getSimpleName());return delegate.fromJsonTree(e);}
    }.nullSafe();
   }}).create();
 }
 public static Document read(Path manifest,Path signature,Path reviewerPublicKey,String independentPin)throws Exception{
  var raw=privateBytes(manifest,2*1024*1024);var tag=privateBytes(signature,64);var der=privateBytes(reviewerPublicKey,256);
  need(tag.length==64&&sha(der).equals(independentPin),"independently pinned operator data signer");
  var v=Signature.getInstance("Ed25519");v.initVerify(KeyFactory.getInstance("Ed25519").generatePublic(new X509EncodedKeySpec(der)));v.update(raw);
  need(v.verify(tag),"invalid independent operator data signature");
  var json=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8));need(Arrays.equals(raw,canonical(json)),"noncanonical or duplicate operator data");
  var d=codec().fromJson(json,Document.class);need(d!=null&&SCHEMA.equals(d.schema())&&d.boot()!=null&&!d.boot().equals(new UUID(0,0))&&d.runtimeSha()!=null&&FiftyRegionalAdmission.digest(d.runtimeSha())&&d.world()!=null&&d.permit()!=null&&d.permitSignature()!=null&&d.permitPublicKey()!=null&&d.adapterReview()!=null&&d.core()!=null&&d.party()!=null&&d.combat()!=null&&d.drop()!=null&&d.progression()!=null&&d.gear()!=null&&d.rewards()!=null&&d.capture()!=null&&d.population()!=null&&d.profession()!=null&&d.faction()!=null&&d.installer()!=null&&d.combat().parties()==null&&d.combat().fieldWrites()==null&&d.combat().defense()==null,"exact data-only private runtime document");return d;
 }
 public static CorrectedPrivateRuntimeInstaller prepareVerified(Path manifest,Path signature,Path reviewerPublicKey,String independentPin,Path actualJar,long now)throws Exception{
  return prepare(read(manifest,signature,reviewerPublicKey,independentPin),actualJar,now);
 }
 private static CorrectedPrivateRuntimeInstaller prepare(Document d,Path actualJar,long now)throws Exception{
  need(d!=null&&actualJar!=null&&ModeV2DeploymentPermit.matchesJar(actualJar,d.runtimeSha()),"actual reviewed runtime code hash");
  var permit=Woodland43NativeDeploymentPrerequisite.verify(d.world(),d.permit(),d.permitSignature(),d.permitPublicKey(),now);
  need(permit.boot().equals(d.boot())&&permit.candidateRuntimeSha().equals(d.runtimeSha()),"foreign operator boot or runtime");
  var code=Full43RuntimeCodeWitness.verify(permit,actualJar,d.adapterReview());
  need(code.matchesActualClassOrigin(CorrectedPrivateRuntimeManifest.class),"manifest loader from exact reviewed runtime code");
  var p=CorrectedPrivateProvisioning.registerBeforeWorld(true,permit,code,d.profession().fishing()!=null);need(p!=null,"native descriptor registration refused");
  var g=d.gear();var r=d.rewards();var e=d.profession();
  var gear=new CorrectedIntegratedUnitFactory.GearConfig(p.equipment().virtual(),p.equipment().receipt(),p.equipment().signature(),g.basic(),g.recipes(),g.roles(),g.keys(),g.profiles(),g.controls(),g.requests(),g.responses(),g.signatureReview());
  var rewards=new CorrectedIntegratedUnitFactory.RewardConfig(p.core().character(),p.dropReceipt(),r.rewardProfile(),r.xpProfile(),r.freshOrigin(),r.rewardReceipt(),r.xpReceipt(),r.factionKey(),r.progressionIngress());
  var config=new CorrectedPrivateProvisioning.Config(permit,code,p.core(),d.core(),new CorrectedPrivateProvisioning.Party(d.party().events(),d.party().geometry().actual(),d.party().keys(),d.party().retirement()),d.combat(),d.drop(),d.progression(),gear,rewards,d.capture(),d.population(),new CorrectedPrivateProvisioning.Profession(e.paths(),p.profession(),e.keys(),e.procurement(),e.fishing()==null?null:new CorrectedPrivateProvisioning.FishingReview(e.fishing().root(),new CorrectedFishingFactory.Keys(e.fishing().keys()),p.fishing())),d.faction());
  var i=d.installer();return CorrectedPrivateRuntimeInstaller.prepare(true,config,i.signerRoot(),i.ownerCache(),i.operatorReviewerPin(),i.fenceActivationPin(),i.ownerFrameKey(),i.coordinatorKey());
 }
}
