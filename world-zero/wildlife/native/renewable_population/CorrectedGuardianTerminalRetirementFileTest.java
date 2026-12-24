package origins.nativeproof;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.*;
import java.util.concurrent.*;
/** Actual Python worker receipt, secure native off-thread cache only.
 * No actual server, authenticated actors, retirement authority or flush. */
final class CorrectedGuardianTerminalRetirementFileTest{
 public static void main(String[] args)throws Exception{
  Path root=Path.of(args[0]).toRealPath();var j=JsonParser.parseString(Files.readString(root.resolve("fixture.json"))).getAsJsonObject();var s=new TreeMap<String,String>();j.getAsJsonObject("scope").entrySet().forEach(e->s.put(e.getKey(),e.getValue().getAsString()));
  var scope=new CorrectedOriginScope(Stage33SoloGuardianEventExporter.uuid(s.get("deployment")),Stage33SoloGuardianEventExporter.uuid(s.get("world")),s.get("archive"),s.get("stage"),s.get("packset"),s.get("policy"),s.get("geometryBasis"),s.get("pairSelection"),s.get("soloSelection"));var boot=Stage33SoloGuardianEventExporter.uuid(j.get("boot").getAsString());String runtime=j.get("runtime").getAsString();var hex=HexFormat.of();
  var k=new CorrectedGuardianTerminalRetirementFactory.Keys(hex.parseHex(j.get("reviewKey").getAsString()),j.get("reviewPin").getAsString(),hex.parseHex(j.get("flushKey").getAsString()),j.get("flushPin").getAsString());
  Path flush=Files.createTempDirectory(root.getParent(),"guardian-unreturned-native-flush-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));Thread game=Thread.currentThread();
  if(CorrectedGuardianTerminalRetirementFactory.prepare(true,root,flush,game,scope,boot,runtime,k)!=null)throw new AssertionError("native thread file setup denied");
  var pool=Executors.newSingleThreadExecutor();
  try{
   var p=pool.submit(()->CorrectedGuardianTerminalRetirementFactory.prepare(true,root,flush,game,scope,boot,runtime,k)).get();
   if(p==null||!p.exact(game,scope,boot,runtime,k.reviewPin(),k.flushPin()))throw new AssertionError("exact private root/key bind");
   Path actual=root.resolve(j.get("receipt").getAsString());
   if(CorrectedGuardianTerminalRetirementFactory.reviewFileFixture(p,actual))throw new AssertionError("native file read denied");
   if(!pool.submit(()->CorrectedGuardianTerminalRetirementFactory.reviewFileFixture(p,actual)).get())throw new AssertionError("actual Python review file cache");
   Path wrong=root.resolve("0".repeat(64)+".receipt");Files.copy(actual,wrong,StandardCopyOption.COPY_ATTRIBUTES);
   if(pool.submit(()->CorrectedGuardianTerminalRetirementFactory.reviewFileFixture(p,wrong)).get())throw new AssertionError("wrong immutable filename");
   Files.delete(wrong);Files.setPosixFilePermissions(actual,PosixFilePermissions.fromString("rw-r--r--"));
   if(pool.submit(()->CorrectedGuardianTerminalRetirementFactory.reviewFileFixture(p,actual)).get())throw new AssertionError("unsafe file permissions");
   Files.setPosixFilePermissions(actual,PosixFilePermissions.fromString("rw-------"));p.close();
   if(pool.submit(()->CorrectedGuardianTerminalRetirementFactory.reviewFileFixture(p,actual)).get())throw new AssertionError("closed native cache");
   System.out.println("guardian terminal-only retirement exact off-thread Python review file cache: PASS (7 checks, no native auth or flush mounted)");
  }finally{pool.shutdownNow();Files.delete(flush);}
 }
}
