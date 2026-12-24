package origins.nativeproof;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.*;
import java.util.concurrent.*;
import java.lang.reflect.*;
import javax.crypto.spec.SecretKeySpec;

/** Detached, private file-only regression: real StageSpool publisher,
 * fixture-signed bytes, no installation/game-world/authentication proof.
 * The production native observation is never synthesized or mounted. */
final class CorrectedGuardianRetirementStageFileTest {
 public static void main(String[] args)throws Exception{
  Path root=Path.of(args[0]).toRealPath();
  var j=JsonParser.parseString(Files.readString(root.resolve("fixture.json"))).getAsJsonObject();var fields=new TreeMap<String,String>();j.getAsJsonObject("scope").entrySet().forEach(e->fields.put(e.getKey(),e.getValue().getAsString()));
  var scope=new CorrectedOriginScope(Stage33SoloGuardianEventExporter.uuid(fields.get("deployment")),Stage33SoloGuardianEventExporter.uuid(fields.get("world")),fields.get("archive"),fields.get("stage"),fields.get("packset"),fields.get("policy"),fields.get("geometryBasis"),fields.get("pairSelection"),fields.get("soloSelection"));
  UUID boot=Stage33SoloGuardianEventExporter.uuid(j.get("boot").getAsString());byte[] bytes=new byte[32];Arrays.fill(bytes,(byte)82);var key=new SecretKeySpec(bytes,"HmacSHA256");String pin=Stage33SoloGuardianEventExporter.sha(bytes);
  var directory=Files.createTempDirectory(root.getParent(),"guardian-stage-regression-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));var world=Files.createTempDirectory(root.getParent(),"guardian-stage-world-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));var game=Thread.currentThread();var pool=Executors.newSingleThreadExecutor();
  try{
   var spool=pool.submit(()->new CorrectedGuardianRetirementStageSpool(true,directory,world,game,scope,boot,key,pin)).get();
   var installation=CorrectedGuardianRetirementStageSpool.class.getDeclaredField("installation");installation.setAccessible(true);String proof=ModeCaptureSpawnProof.serial("DETACHED fixture only".getBytes(java.nio.charset.StandardCharsets.UTF_8));installation.set(spool,proof);
   var publish=CorrectedGuardianRetirementStageSpool.class.getDeclaredMethod("publish",long.class,byte[].class,byte[].class);publish.setAccessible(true);
   String pathSha=ModeCaptureSpawnProof.serial(world.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8));String dev=Files.getAttribute(world,"unix:dev").toString(),ino=Files.getAttribute(world,"unix:ino").toString();
   java.util.function.LongFunction<byte[]> raw=tick->{
    try{return FiftyRegionalAdmission.canonical(List.of(CorrectedGuardianRetirementStageSpool.DOMAIN,Map.of("scope",scope.fields(),"boot",FiftyRegionalAdmission.hex(boot),"rootPathSha",pathSha,"rootDevice",dev,"rootInode",ino,"issuedTick",tick,"expiresTick",tick+1200,"nativeInstallationProofSha",proof)));}
    catch(Exception e){throw new IllegalStateException(e);}
   };
   java.util.function.LongFunction<byte[]> envelope=tick->{try{return CorrectedOriginWire.canonical(Map.of("raw",HexFormat.of().formatHex(raw.apply(tick)),"tag",HexFormat.of().formatHex(ModeCaptureSpawnProof.mac(key,raw.apply(tick)))));}catch(Exception e){throw new IllegalStateException(e);}};
   java.util.function.LongConsumer pulse=tick->{try{pool.submit(()->{publish.invoke(spool,tick,raw.apply(tick),ModeCaptureSpawnProof.mac(key,raw.apply(tick)));return null;}).get();}catch(Exception e){throw new IllegalStateException(e);}};
   Path current=directory.resolve("current.stage"),old=directory.resolve("stage-100.lease"),next=directory.resolve("stage-120.lease");
   publish.invoke(spool,100L,raw.apply(100),ModeCaptureSpawnProof.mac(key,raw.apply(100)));if(Files.exists(current))throw new AssertionError("native thread may not publish");
   pulse.accept(100);if(!Arrays.equals(Files.readAllBytes(current),envelope.apply(100))||!Arrays.equals(Files.readAllBytes(old),envelope.apply(100)))throw new AssertionError("exact current and immutable native history");
   pulse.accept(120);if(!Arrays.equals(Files.readAllBytes(current),envelope.apply(120))||!Arrays.equals(Files.readAllBytes(old),envelope.apply(100))||!Arrays.equals(Files.readAllBytes(next),envelope.apply(120)))throw new AssertionError("older saved stage retained after current advances");
   if(!Integer.valueOf(1).equals(Files.getAttribute(old,"unix:nlink"))||!Files.getPosixFilePermissions(old).equals(PosixFilePermissions.fromString("rw-------")))throw new AssertionError("independent private file");
   pulse.accept(110);if(Files.exists(directory.resolve("stage-110.lease"))||!Arrays.equals(Files.readAllBytes(current),envelope.apply(120)))throw new AssertionError("regression cannot overwrite stage");
   pulse.accept(1300);if(!Files.exists(old))throw new AssertionError("boundary still valid");
   pulse.accept(1301);if(Files.exists(old)||!Files.exists(next))throw new AssertionError("only expired authenticated history pruned");
   Path bad=directory.resolve("stage-1320.lease");Files.writeString(bad,"tampered");Files.setPosixFilePermissions(bad,PosixFilePermissions.fromString("rw-------"));pulse.accept(1320);if(!Arrays.equals(Files.readAllBytes(current),envelope.apply(1301)))throw new AssertionError("tampered immutable target cannot advance");
   pulse.accept(2500);if(!Files.exists(bad)||!Arrays.equals(Files.readAllBytes(current),envelope.apply(2500)))throw new AssertionError("unknown history never removed");
   System.out.println("guardian retirement actual stage file publisher: PASS (9 checks, detached fixture; no native installation/authentication)");
  }finally{pool.shutdownNow();try(var f=Files.list(directory)){for(var p:f.toList())Files.delete(p);}Files.delete(directory);Files.delete(world);}
 }
}
