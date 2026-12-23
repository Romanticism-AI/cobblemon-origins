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
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Signed actual clock observation for worker polling. It carries no spawn,
 * stock mutation or authority to advance on wall-clock estimates. */
public final class CorrectedCaptureWorkerClock {
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-WORKER-CLOCK-V1",FILE="ORIGINS-STAGE33-CORRECTED-CAPTURE-WORKER-CLOCK-FILE-V1",BOOTSTRAP="ORIGINS-STAGE33-CORRECTED-CAPTURE-WORKER-BOOTSTRAP-CLOCK-V1";
 private final Path root;private final Object rootKey;private final Thread game;private final SecretKey key;private final CorrectedOriginScope scope;private final UUID boot;
 private long latest=-1;
 public CorrectedCaptureWorkerClock(boolean explicit,Path root,Thread game,SecretKey key,String pin,CorrectedOriginScope scope,UUID boot)throws Exception{
  if(!explicit||root==null||game==null||Thread.currentThread()==game||!root.isAbsolute()||!root.equals(root.normalize())||!root.equals(root.toRealPath())||scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||!ModeCaptureSpawnProof.key(key)||!ModeCaptureSpawnProof.serial(key.getEncoded()).equals(pin))throw new IllegalArgumentException("explicit actual native capture clock source");
  this.root=root;this.game=game;this.key=key;this.scope=scope;this.boot=boot;rootKey=Files.readAttributes(root,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey();if(!exact())throw new IllegalArgumentException("private native clock root");
 }
 boolean matches(CorrectedOriginScope s,UUID b,SecretKey snapshot,SecretKey removal,CorrectedCaptureProfileSpool profiles){return scope.equals(s)&&boot.equals(b)&&profiles!=null&&profiles.distinctFrom(snapshot,removal,key);}
 boolean keyDistinct(SecretKey other){return ModeCaptureSpawnProof.distinct(key,other);}
 private boolean exact()throws Exception{return rootKey!=null&&root.equals(root.toRealPath())&&Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS)&&rootKey.equals(Files.readAttributes(root,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey())&&Files.getPosixFilePermissions(root,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------"));}
 public Runnable observe(MinecraftServer server,class_3218 world,CorrectedNativeOwnerFence fence,CorrectedWoodlandRuntimeComposition.Token active){
  try{if(Thread.currentThread()!=game||server==null||world==null||fence==null||active==null||!server.method_18854()||world.method_8503()!=server||!active.current(server,fence.scope())||!scope.world().equals(fence.scope().world())||!scope.deployment().equals(fence.scope().deployment())||!scope.stage().equals(fence.scope().stage())||!scope.archive().equals(fence.scope().geometry())||!scope.packset().equals(fence.scope().packset()))return null;
   return observation(server,world,false);
  }catch(Exception|LinkageError denied){return null;}
 }
 /** Actual private zero-client boot read-only clock. Unlike active mode it
  * needs exact reviewed permit/files/code and owner fence before any host
  * exists, so independent worker does not need a fabricated initial tick. */
 public Runnable observeBootstrap(MinecraftServer server,class_3218 world,CorrectedNativeOwnerFence fence,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code){
  try{if(Thread.currentThread()!=game||server==null||world==null||fence==null||permit==null||files==null||code==null||!server.method_18854()||server.method_3788()!=0||world.method_8503()!=server||!fence.accepts(server,fence.scope())||!scope.equals(CorrectedOriginScope.from(permit.scope()))||!boot.equals(permit.boot())||!fence.scope().runtime().equals(permit.candidateRuntimeSha())||!code.matches(permit)||!code.matchesActualClassOrigin(getClass())||!Full43NativeInventory.currentWoodlandRuntimeReadOnly(server,world,files,permit))return null;
   return observation(server,world,true);
  }catch(Exception|LinkageError denied){return null;}
 }
 private Runnable observation(MinecraftServer server,class_3218 world,boolean bootstrap)throws Exception{
   long t=world.method_8510();int callback=server.method_3780();if(t<0||callback<0)return null;
   byte[] raw=FiftyRegionalAdmission.canonical(List.of(bootstrap?BOOTSTRAP:DOMAIN,Map.of("scope",CorrectedCaptureNativeObserver.modeScope(scope),"boot",FiftyRegionalAdmission.hex(boot),"tick",t,"callbackTick",callback)));byte[] tag=ModeCaptureSpawnProof.mac(key,raw);
   return ()->{try{publish(t,raw,tag);}catch(Exception|LinkageError denied){/* no false current clock */}};
 }
 private synchronized void publish(long tick,byte[] raw,byte[] tag)throws Exception{
  if(Thread.currentThread()==game||tick<=latest||!exact())return;var doc=new JsonArray();doc.add(FILE);var w=new JsonObject();w.addProperty("raw",HexFormat.of().formatHex(raw));w.addProperty("tag",HexFormat.of().formatHex(tag));doc.add(w);
  byte[] bytes=CorrectedCaptureBallFingerprint.canonical(doc).getBytes(StandardCharsets.US_ASCII);Path dst=root.resolve("current.clock");
  if(Files.exists(dst,LinkOption.NOFOLLOW_LINKS)){
   if(!Files.isRegularFile(dst,LinkOption.NOFOLLOW_LINKS)||!dst.equals(dst.toRealPath())||!Integer.valueOf(1).equals(Files.getAttribute(dst,"unix:nlink",LinkOption.NOFOLLOW_LINKS))||!Files.getPosixFilePermissions(dst,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rw-------"))||Files.size(dst)>8192)return;
   var prior=JsonParser.parseString(Files.readString(dst,StandardCharsets.US_ASCII)).getAsJsonArray();if(prior.size()!=2||!FILE.equals(prior.get(0).getAsString()))return;var v=prior.get(1).getAsJsonObject();byte[] body=HexFormat.of().parseHex(v.get("raw").getAsString()),sig=HexFormat.of().parseHex(v.get("tag").getAsString());if(!ModeCaptureSpawnProof.authentic(key,body,sig))return;
   var priorBody=JsonParser.parseString(new String(body,StandardCharsets.US_ASCII)).getAsJsonArray();var nextBody=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();var old=priorBody.get(1).getAsJsonObject();String priorDomain=priorBody.get(0).getAsString(),nextDomain=nextBody.get(0).getAsString();if(!Set.of(DOMAIN,BOOTSTRAP).contains(priorDomain)||DOMAIN.equals(priorDomain)&&BOOTSTRAP.equals(nextDomain)||!FiftyRegionalAdmission.hex(boot).equals(old.get("boot").getAsString())||old.get("tick").getAsLong()>=tick)return;
  }
  Path temp=Files.createTempFile(root,".capture-clock-",".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
  try{try(var channel=FileChannel.open(temp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){var b=ByteBuffer.wrap(bytes);while(b.hasRemaining())channel.write(b);channel.force(true);}if(!exact())return;Files.move(temp,dst,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);try(var parent=FileChannel.open(root,StandardOpenOption.READ)){parent.force(true);}if(exact())latest=tick;}finally{Files.deleteIfExists(temp);}
 }
}
