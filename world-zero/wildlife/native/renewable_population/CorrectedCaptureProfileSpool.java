package origins.nativeproof;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.channels.FileChannel;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Current sealed native profile -> private worker source. Does not mint
 * progression, change score/inventory, or grant a capture. Worker HMAC key
 * is independently provisioned for origin and earned profiles. */
public final class CorrectedCaptureProfileSpool {
 public static final String ORIGIN="ORIGINS-STAGE33-CORRECTED-CURRENT-CHARACTER-V1",EARNED="ORIGINS-STAGE33-CURRENT-CHARACTER-PROFILE-V1",FILE="ORIGINS-STAGE33-CORRECTED-CAPTURE-PROFILE-FILE-V1";
 private final Path root;private final Thread game;private final Object rootKey;private final SecretKey origin,earned;
 private final Map<UUID,Long> observed=new HashMap<>();
 private record Proof(UUID actor,long tick,String kind,byte[] raw,byte[] tag){}
 public CorrectedCaptureProfileSpool(boolean explicit,Path root,Thread game,SecretKey origin,SecretKey earned,String originPin,String earnedPin)throws Exception{
  if(!explicit||root==null||game==null||Thread.currentThread()==game||!root.isAbsolute()||!root.equals(root.normalize())||!root.equals(root.toRealPath())||!ModeCaptureSpawnProof.distinct(origin,earned)||!ModeCaptureSpawnProof.serial(origin.getEncoded()).equals(originPin)||!ModeCaptureSpawnProof.serial(earned.getEncoded()).equals(earnedPin))throw new IllegalArgumentException("explicit exact native profile source");
  this.root=root;this.game=game;this.origin=origin;this.earned=earned;rootKey=Files.readAttributes(root,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey();if(!exact())throw new IllegalArgumentException("private native profile source");
 }
 boolean distinctFrom(SecretKey ...keys){var all=new ArrayList<SecretKey>();all.add(origin);all.add(earned);all.addAll(Arrays.asList(keys));return ModeCaptureSpawnProof.distinct(all.toArray(SecretKey[]::new));}
 private boolean exact()throws Exception{return rootKey!=null&&root.equals(root.toRealPath())&&Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS)&&rootKey.equals(Files.readAttributes(root,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey())&&Files.getPosixFilePermissions(root,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------"));}
 public Runnable observe(CorrectedOriginScope scope,MinecraftServer server,class_3218 world,class_3222 actor,CorrectedCaptureActorGate.Profile profile,long tick){
  try{
   if(Thread.currentThread()!=game||scope==null||!scope.exact()||server==null||world==null||actor==null||profile==null||profile.nativeProfile()==null||!server.method_18854()||world.method_8503()!=server||actor.method_37908()!=world||world.method_8510()!=tick||actor.method_45163()==null)return null;
   var p=profile.nativeProfile();var f=p.fields();String kind=p.originOnly()?"origin":"earned",domain=p.originOnly()?ORIGIN:EARNED;var key=p.originOnly()?origin:earned;
   if(!p.correctedSelected()||!actor.method_5667().equals(p.account())||!scope.fields().equals(f.get("scope"))||!FiftyRegionalAdmission.hex(actor.method_5667()).equals(f.get("actor"))||!FiftyRegionalAdmission.hex(actor.method_45163().comp_1085()).equals(f.get("session"))||!(f.get("observed") instanceof Number n)||n.longValue()!=tick||!(p.originOnly()?Set.of("articuno","zapdos","moltres"):Set.of("Articuno","Zapdos","Moltres")).contains(f.get("realm"))||!p.nativeProfileSha().equals(f.get("nativeProfileSha"))||!p.current(server,world,actor,profile.admittedSession(),profile.life(),profile.combatProfile(),profile.room(),server.method_3780()))return null;
   byte[] raw=FiftyRegionalAdmission.canonical(List.of(domain,f));byte[] tag=ModeCaptureSpawnProof.mac(key,raw);if(raw.length<1||raw.length>32768||!p.current(server,world,actor,profile.admittedSession(),profile.life(),profile.combatProfile(),profile.room(),server.method_3780()))return null;
   var proof=new Proof(actor.method_5667(),tick,kind,raw,tag);
   return ()->{try{publish(proof);}catch(Exception|LinkageError denied){/* retain no false profile evidence */}};
  }catch(Exception|LinkageError denied){return null;}
 }
 private synchronized void publish(Proof p)throws Exception{
  if(Thread.currentThread()==game||!exact()||p.tick()<observed.getOrDefault(p.actor(),Long.MIN_VALUE))return;
  var doc=new JsonArray();doc.add(FILE);var w=new JsonObject();w.addProperty("kind",p.kind());w.addProperty("raw",HexFormat.of().formatHex(p.raw()));w.addProperty("tag",HexFormat.of().formatHex(p.tag()));doc.add(w);
  byte[] bytes=CorrectedCaptureBallFingerprint.canonical(doc).getBytes(StandardCharsets.US_ASCII);if(bytes.length>66000)return;
  Path dst=root.resolve(p.actor()+".profile");
  if(Files.exists(dst,LinkOption.NOFOLLOW_LINKS)){
   if(!Files.isRegularFile(dst,LinkOption.NOFOLLOW_LINKS)||!dst.equals(dst.toRealPath())||!Integer.valueOf(1).equals(Files.getAttribute(dst,"unix:nlink",LinkOption.NOFOLLOW_LINKS))||!Files.getPosixFilePermissions(dst,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rw-------"))||Files.size(dst)>66000)return;
   byte[] prior=Files.readAllBytes(dst);var old=JsonParser.parseString(new String(prior,StandardCharsets.US_ASCII)).getAsJsonArray();if(old.size()!=2||!FILE.equals(old.get(0).getAsString())||!Arrays.equals(prior,CorrectedCaptureBallFingerprint.canonical(old).getBytes(StandardCharsets.US_ASCII)))return;
   var ow=old.get(1).getAsJsonObject();String kind=ow.get("kind").getAsString();byte[] raw=HexFormat.of().parseHex(ow.get("raw").getAsString()),tag=HexFormat.of().parseHex(ow.get("tag").getAsString());
   if(!Set.of("origin","earned").contains(kind)||!ModeCaptureSpawnProof.authentic(kind.equals("origin")?origin:earned,raw,tag))return;
   var oldBody=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();if(!FiftyRegionalAdmission.hex(p.actor()).equals(oldBody.get("actor").getAsString()))return;
   long t=oldBody.get("observed").getAsLong();if(t>p.tick()||t==p.tick()&&!Arrays.equals(prior,bytes))return;
  }
  Path temp=Files.createTempFile(root,".capture-profile-",".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
  try{try(var channel=FileChannel.open(temp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){var data=ByteBuffer.wrap(bytes);while(data.hasRemaining())channel.write(data);channel.force(true);}
   if(!exact())return;Files.move(temp,dst,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);try(var parent=FileChannel.open(root,StandardOpenOption.READ)){parent.force(true);}if(exact())observed.put(p.actor(),p.tick());
  }finally{Files.deleteIfExists(temp);}
 }
}
