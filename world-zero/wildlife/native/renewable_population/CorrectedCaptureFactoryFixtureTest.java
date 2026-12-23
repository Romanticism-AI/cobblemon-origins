package origins.nativeproof;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.*;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
/** Actual Python SQLite-generated signed bundle, strict factory source
 * directory/key checks, detached only. No native player or fake dispatch. */
public final class CorrectedCaptureFactoryFixtureTest {
 private static int n;private static void check(boolean b){if(!b)throw new AssertionError("capture factory case "+(n+1));n++;}
 private static SecretKey key(int n){byte[] b=new byte[32];Arrays.fill(b,(byte)n);return new SecretKeySpec(b,"HmacSHA256");}
 public static void main(String[] args)throws Exception{
  var scope=new CorrectedOriginScope(new UUID(0,4),new UUID(0,2),Woodland43NativeRoster.PINS.get("geometry"),Woodland43NativeRoster.REVIEW_STAGE,Full43NativeRoster.PINS.get("providerPackset"),FiftyStage33Roster.POLICY,FiftyStage33Roster.ARCHIVE,CorrectedOriginScope.PAIR,CorrectedOriginScope.SOLO);
  byte[] raw=Files.readAllBytes(Path.of(args[0]));var boot=new UUID(0,999);var b=CorrectedCaptureWorkerBundle.verifyDetachedControl(scope,boot,raw,key(152),key(181),key(186),key(192),520);
  check(b!=null&&b.sequence()==3&&b.observed()==520&&b.actions().isEmpty()&&b.actorGate(new UUID(0,1))!=null&&"Articuno".equals(b.actorGate(new UUID(0,1)).realm()));
  check(CorrectedCaptureWorkerBundle.verifyDetachedControl(scope,new UUID(0,998),raw,key(152),key(181),key(186),key(192),520)==null);
  check(CorrectedCaptureWorkerBundle.verifyDetachedControl(scope,boot,raw,key(152),key(181),key(186),key(192),541)==null);
  check(CorrectedCaptureWorkerBundle.verifyDetachedControl(scope,boot,raw,key(151),key(181),key(186),key(192),520)==null);
  check(CorrectedCaptureWorkerBundle.verifyDetachedControl(scope,boot,raw,key(152),key(181),key(186),key(191),520)==null);
  check(CorrectedCaptureWorkerBundle.verify(scope,boot,raw,key(152),key(181),key(186),null,null,key(192),null,520)==null);
  var truncated=Arrays.copyOf(raw,raw.length-1);check(CorrectedCaptureWorkerBundle.verifyDetachedControl(scope,boot,truncated,key(152),key(181),key(186),key(192),520)==null);
  byte[] actionFile=Files.readAllBytes(Path.of(args[1]));var projectionKey=key(199);
  var verifier=new origins.workshop.CorrectedCaptureEconomyDispatch.Verifier(true,projectionKey,ModeCaptureSpawnProof.serial(projectionKey.getEncoded()));
  var action=CorrectedCaptureWorkerBundle.verifyPrepared(scope,boot,actionFile,key(152),key(104),key(186),key(200),key(201),key(192),verifier,524);
  check(action!=null&&action.actions().stream().anyMatch(q->q.kind().equals("WRITE_PROJECTION")&&q.proof() instanceof origins.workshop.CorrectedCaptureEconomyDispatch.Projection p&&"CAPTURE_STOCK".equals(p.plan().lane())&&!p.returned()));
  var wrongProjection=key(198);var wrongVerifier=new origins.workshop.CorrectedCaptureEconomyDispatch.Verifier(true,wrongProjection,ModeCaptureSpawnProof.serial(wrongProjection.getEncoded()));
  check(CorrectedCaptureWorkerBundle.verifyPrepared(scope,boot,actionFile,key(152),key(104),key(186),key(200),key(201),key(192),wrongVerifier,524)==null);
  check(CorrectedCaptureWorkerBundle.verifyDetachedControl(scope,boot,actionFile,key(152),key(104),key(186),key(192),524)==null);
  var sharedVerifier=new origins.workshop.CorrectedCaptureEconomyDispatch.Verifier(true,key(152),ModeCaptureSpawnProof.serial(key(152).getEncoded()));
  check(!sharedVerifier.distinctFrom(key(152))&&CorrectedCaptureWorkerBundle.verifyPrepared(scope,boot,actionFile,key(152),key(104),key(186),key(200),key(201),key(192),sharedVerifier,524)==null);

  check(CorrectedCaptureWorkerBundle.verifyPrepared(scope,boot,actionFile,key(152),key(104),key(186),key(200),key(201),key(192),verifier,545)==null);
  var root=Files.createTempDirectory("origins-capture-factory-fixture-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
  try{
   var dirs=new ArrayList<Path>();for(String name:List.of("world","control","events","snapshots","profiles","stock","clock","expiry"))dirs.add(Files.createDirectory(root.resolve(name),PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------"))));
   var bundleFile=dirs.get(1).resolve("current.bundle");Files.write(bundleFile,actionFile);Files.setPosixFilePermissions(bundleFile,PosixFilePermissions.fromString("rw-------"));
   var preparedReader=CorrectedCaptureWorkerBundle.Reader.prepared(true,dirs.get(1),new Thread(),scope,boot,key(152),key(104),key(186),key(200),key(201),key(192),verifier);
   check(preparedReader.refresh(524)&&preparedReader.current(524)!=null&&preparedReader.current(524).actions().stream().anyMatch(q->q.kind().equals("WRITE_PROJECTION")));
   check(preparedReader.current(545)==null);
   var paths=new CorrectedCaptureFactory.Paths(dirs.get(0),dirs.get(1),dirs.get(2),dirs.get(3),dirs.get(4),dirs.get(5),dirs.get(6),dirs.get(7));check(paths.exact());
   check(!new CorrectedCaptureFactory.Paths(dirs.get(0),dirs.get(1),dirs.get(1),dirs.get(3),dirs.get(4),dirs.get(5),dirs.get(6),dirs.get(7)).exact());
   var nested=Files.createDirectory(dirs.get(1).resolve("nested"),PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));check(!new CorrectedCaptureFactory.Paths(dirs.get(0),dirs.get(1),nested,dirs.get(3),dirs.get(4),dirs.get(5),dirs.get(6),dirs.get(7)).exact());
   Files.setPosixFilePermissions(dirs.get(6),PosixFilePermissions.fromString("rwxr-xr-x"));check(!paths.exact());
   var keys=new TreeMap<String,SecretKey>();var pins=new TreeMap<String,String>();int i=1;
   for(String name:List.of("prepared","generation","debit","outcome","miss","removal","store","flush","request","miss-drop","custody-clear-store","stage","witness","ball","removal-permit","custody-permit","custody-ack","actor-gate","projection","stock","return","snapshot","origin-profile","earned-profile","clock","return-expiry")){var k=key(i++);keys.put(name,k);pins.put(name,ModeCaptureSpawnProof.serial(k.getEncoded()));}
   check(new CorrectedCaptureFactory.Keys(keys,pins).exact());pins.put("clock",pins.get("stage"));check(!new CorrectedCaptureFactory.Keys(keys,pins).exact());check(CorrectedCaptureFactory.prepareOffThread(false,null,null,null,null,null,null,null,null,null)==null);
   var stageDir=Files.createDirectory(root.resolve("stage"),PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));var stage=new CorrectedCaptureStageSpool(true,stageDir,dirs.get(0),new Thread(),scope,boot,key(200),ModeCaptureSpawnProof.serial(key(200).getEncoded()));check(stage.observeBootstrap(null,null,null,null,null,null)==null&&!Files.exists(stageDir.resolve("current.stage")));
  }finally{try(var walk=Files.walk(root)){for(var p:walk.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
  System.out.println("PASS "+n+" corrected capture factory/typed real Python SQLite control wire detached checks");
 }
}
