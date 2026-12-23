package origins.nativeproof;
import java.util.*;
import java.util.concurrent.atomic.AtomicReference;
import java.security.MessageDigest;
import java.time.Instant;
import javax.crypto.SecretKey;
import com.google.gson.*;

/** Worker-only signed, boot-scoped complete native admission and exact durable
 * receipt frame; no live actor, inventory or score access off thread. */
public final class CorrectedOriginWorkerControl {
 public static final String SCHEMA="origins/corrected-origin-worker-control/1";
 public record Wire(byte[] raw,byte[] tag){public Wire{raw=raw.clone();tag=tag.clone();}public byte[] raw(){return raw.clone();}public byte[] tag(){return tag.clone();}}
 public record Service(Wire custody,Wire summary){}
 public record Row(UUID owner,UUID session,boolean fresh,Wire origin,Wire guardianClass,boolean emptyTalent,Service service,List<CorrectedStarterServiceWriter.Custody> custody,List<Wire> permits){public Row{custody=List.copyOf(custody);permits=List.copyOf(permits);}}
 private record Frame(long sequence,long issued,long expires,long tick,Map<UUID,Row> rows){}
 private final CorrectedOriginScope scope;private final UUID boot;private final Thread game;private final SecretKey key;
 private final AtomicReference<Frame> current=new AtomicReference<>();
 public CorrectedOriginWorkerControl(CorrectedOriginScope scope,UUID boot,Thread game,SecretKey key){if(scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||boot.equals(scope.world())||boot.equals(scope.deployment())||game==null||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))throw new IllegalArgumentException("exact origin worker control scope");this.scope=scope;this.boot=boot;this.game=game;this.key=key;}
 boolean exact(CorrectedOriginScope sc,UUID epoch,Thread nativeThread){return scope.equals(sc)&&boot.equals(epoch)&&game==nativeThread;}
 boolean distinct(CorrectedOriginNativeAck a,SecretKey...keys){if(a==null||!a.distinct(key))return false;for(var k:keys)if(k==null||k.getEncoded()==null||MessageDigest.isEqual(key.getEncoded(),k.getEncoded()))return false;return true;}
 private static String str(JsonObject o,String k){return ModeV2DeploymentPermit.str(o,k);}
 private static long num(JsonObject o,String k){return ModeV2DeploymentPermit.num(o,k);}
 private static UUID uid(JsonObject o,String k){String t=str(o,k);UUID u=UUID.fromString(t);if(!FiftyRegionalAdmission.real(u)||!u.toString().equals(t))throw new IllegalArgumentException("UUID");return u;}
 private static Wire wire(JsonElement e){if(e.isJsonNull())return null;var o=e.getAsJsonObject();ModeV2DeploymentPermit.exact(o,Set.of("raw","tag"));String b=str(o,"raw"),t=str(o,"tag");byte[] raw=Base64.getDecoder().decode(b);if(raw.length==0||raw.length>8192||!Base64.getEncoder().encodeToString(raw).equals(b)||!t.matches("[a-f0-9]{64}"))throw new IllegalArgumentException("wire");return new Wire(raw,HexFormat.of().parseHex(t));}
 public boolean install(byte[] raw,byte[] seal){
  if(Thread.currentThread()==game||raw==null||raw.length==0||raw.length>1_000_000||seal==null||seal.length!=32)return false;
  try{if(!MessageDigest.isEqual(seal,ModeCaptureSpawnProof.mac(key,raw)))return false;var o=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();ModeV2DeploymentPermit.exact(o,Set.of("schema","scope","boot","sequence","issued","expires","tick","rows"));
   if(!SCHEMA.equals(str(o,"schema"))||!FiftyRegionalAdmission.hex(boot).equals(str(o,"boot"))||!new Gson().toJson(new TreeMap<>(scope.fields())).equals(new Gson().toJson(o.get("scope"))))return false;
   long seq=num(o,"sequence"),issued=num(o,"issued"),expires=num(o,"expires"),tick=num(o,"tick"),now=Instant.now().getEpochSecond();if(seq<=0||issued>now||expires<now||expires-issued!=5)return false;
   var rows=o.getAsJsonArray("rows");if(rows.size()>50)return false;var result=new HashMap<UUID,Row>();
   for(var e:rows){var r=e.getAsJsonObject();ModeV2DeploymentPermit.exact(r,Set.of("owner","session","fresh","origin","guardianClass","emptyTalent","service","custody","permits"));UUID owner=uid(r,"owner"),session=uid(r,"session");if(owner.equals(session)||!r.getAsJsonPrimitive("fresh").isBoolean())return false;var orig=wire(r.get("origin"));var guardian=wire(r.get("guardianClass"));if(!r.getAsJsonPrimitive("emptyTalent").isBoolean()||guardian!=null&&orig==null)return false;boolean emptyTalent=r.get("emptyTalent").getAsBoolean();Service service=null;if(!r.get("service").isJsonNull()){var v=r.getAsJsonObject("service");ModeV2DeploymentPermit.exact(v,Set.of("summary","custody"));service=new Service(wire(v.get("custody")),wire(v.get("summary")));if(service.custody==null||service.summary==null)return false;}
    boolean fresh=r.get("fresh").getAsBoolean();if(fresh&&(orig!=null||service!=null))return false;var cc=r.getAsJsonArray("custody");if(cc.size()>3)return false;var list=new ArrayList<CorrectedStarterServiceWriter.Custody>();for(var el:cc){var v=el.getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("owner","serial","realm","toolSha","toolIssueSha","wear","partSha","partIssueSha"));var c=new CorrectedStarterServiceWriter.Custody(uid(v,"owner"),uid(v,"serial"),Math.toIntExact(num(v,"realm")),str(v,"toolSha"),str(v,"toolIssueSha"),Math.toIntExact(num(v,"wear")),str(v,"partSha"),str(v,"partIssueSha"));if(!c.valid()||!owner.equals(c.owner()))return false;list.add(c);}
    var pp=r.getAsJsonArray("permits");if(pp.size()>2)return false;var permits=new ArrayList<Wire>();for(var v:pp){var w=wire(v);if(w==null)return false;permits.add(w);}if(result.putIfAbsent(owner,new Row(owner,session,fresh,orig,guardian,emptyTalent,service,list,permits))!=null)return false;
   }
   var next=new Frame(seq,issued,expires,tick,Map.copyOf(result));while(true){var prior=current.get();if(prior!=null&&(seq<=prior.sequence||issued<prior.issued||tick<prior.tick))return false;if(current.compareAndSet(prior,next))return true;}
  }catch(Exception|LinkageError denied){return false;}
 }
 public boolean refresh(java.nio.file.Path path,java.nio.file.Path actualWorld){
  if(Thread.currentThread()==game||path==null||actualWorld==null||!path.isAbsolute()||!actualWorld.isAbsolute())return false;
  try{var parent=path.getParent();if(parent==null||!parent.equals(parent.toRealPath())||parent.startsWith(actualWorld.toRealPath())||java.nio.file.Files.isSymbolicLink(path))return false;
   var no=java.nio.file.LinkOption.NOFOLLOW_LINKS;var d=java.nio.file.Files.readAttributes(parent,java.nio.file.attribute.PosixFileAttributes.class,no);var f=java.nio.file.Files.readAttributes(path,java.nio.file.attribute.PosixFileAttributes.class,no);
   if(!d.isDirectory()||d.fileKey()==null||!d.permissions().equals(java.nio.file.attribute.PosixFilePermissions.fromString("rwx------"))||!f.isRegularFile()||f.fileKey()==null||!f.permissions().equals(java.nio.file.attribute.PosixFilePermissions.fromString("rw-------"))||!d.owner().equals(f.owner())||!Integer.valueOf(1).equals(java.nio.file.Files.getAttribute(path,"unix:nlink",no))||f.size()<33||f.size()>1_000_032)return false;
   byte[] b;try(var in=java.nio.file.Files.newInputStream(path,no)){b=in.readNBytes((int)f.size()+1);}if(b.length!=f.size())return false;
   var d2=java.nio.file.Files.readAttributes(parent,java.nio.file.attribute.PosixFileAttributes.class,no);var f2=java.nio.file.Files.readAttributes(path,java.nio.file.attribute.PosixFileAttributes.class,no);
   if(!d.fileKey().equals(d2.fileKey())||!f.fileKey().equals(f2.fileKey())||!d.owner().equals(d2.owner())||!f.owner().equals(f2.owner())||!d.permissions().equals(d2.permissions())||!f.permissions().equals(f2.permissions())||f.size()!=f2.size()||!f.lastModifiedTime().equals(f2.lastModifiedTime()))return false;
   return install(Arrays.copyOfRange(b,32,b.length),Arrays.copyOf(b,32));
  }catch(Exception|LinkageError denied){return false;}
 }
 public boolean ready(long now){var f=current.get();long wall=Instant.now().getEpochSecond();return f!=null&&f.issued<=wall&&wall<=f.expires&&f.tick<=now&&now-f.tick<=20;}
 public Row current(UUID owner,UUID session,long now){if(Thread.currentThread()!=game||!ready(now))return null;var f=current.get();var row=f.rows.get(owner);return row!=null&&row.session.equals(session)&&ready(now)&&current.get()==f?row:null;}
}
