package origins.nativeproof;
import java.util.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.channels.FileChannel;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Actual native installed selected stage -> private artifact worker lease.
 * Native read-only observation only; filesystem identity and publication on
 * independent worker. No actor, stage fabrication, spawn/reward authority. */
public final class CorrectedCaptureStageSpool {
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-ACTUAL-LIVE-STAGE-V1",FILE="ORIGINS-STAGE33-CORRECTED-CAPTURE-STAGE-FILE-V1";
 private final Path directory,worldPath;private final Thread game;private final SecretKey key;private final CorrectedOriginScope scope;private final UUID boot;private final PosixFileAttributes directoryIdentity,worldIdentity;private final String rootDevice,rootInode,rootPathSha;
 private String installation;private long published=-1;
 public CorrectedCaptureStageSpool(boolean requested,Path directory,Path worldPath,Thread game,CorrectedOriginScope scope,UUID boot,SecretKey key,String pin)throws Exception{
  if(!requested||directory==null||worldPath==null||game==null||Thread.currentThread()==game||!directory.isAbsolute()||!worldPath.isAbsolute()||directory.startsWith(worldPath)||worldPath.startsWith(directory)||!directory.equals(directory.toRealPath())||!worldPath.equals(worldPath.toRealPath())||scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||!ModeCaptureSpawnProof.key(key)||!ModeCaptureSpawnProof.serial(key.getEncoded()).equals(pin))throw new IllegalArgumentException("independently reviewed actual native capture stage source");
  this.directory=directory;this.worldPath=worldPath;this.game=game;this.scope=scope;this.boot=boot;this.key=key;directoryIdentity=attrs(directory);worldIdentity=attrs(worldPath);
  if(!directoryIdentity.isDirectory()||!worldIdentity.isDirectory()||directoryIdentity.fileKey()==null||worldIdentity.fileKey()==null||!directoryIdentity.permissions().equals(PosixFilePermissions.fromString("rwx------"))||!directoryIdentity.owner().equals(worldIdentity.owner()))throw new IllegalArgumentException("exact private live root and source identities");
  rootDevice=Files.getAttribute(worldPath,"unix:dev",LinkOption.NOFOLLOW_LINKS).toString();rootInode=Files.getAttribute(worldPath,"unix:ino",LinkOption.NOFOLLOW_LINKS).toString();rootPathSha=ModeCaptureSpawnProof.serial(worldPath.toString().getBytes(StandardCharsets.UTF_8));if(!rootDevice.matches("[0-9]+")||!rootInode.matches("[0-9]+")||!current())throw new IllegalArgumentException("actual live Anvil root");
 }
 private static PosixFileAttributes attrs(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
 private boolean current()throws Exception{var a=attrs(directory);var b=attrs(worldPath);return directory.equals(directory.toRealPath())&&worldPath.equals(worldPath.toRealPath())&&a.isDirectory()&&b.isDirectory()&&directoryIdentity.fileKey().equals(a.fileKey())&&worldIdentity.fileKey().equals(b.fileKey())&&directoryIdentity.owner().equals(a.owner())&&worldIdentity.owner().equals(b.owner())&&directoryIdentity.permissions().equals(a.permissions())&&rootDevice.equals(Files.getAttribute(worldPath,"unix:dev",LinkOption.NOFOLLOW_LINKS).toString())&&rootInode.equals(Files.getAttribute(worldPath,"unix:ino",LinkOption.NOFOLLOW_LINKS).toString());}
 private boolean exact(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code){return Thread.currentThread()==game&&s!=null&&w!=null&&s.method_18854()&&w.method_8503()==s&&fence!=null&&fence.accepts(s,fence.scope())&&permit!=null&&permit.root().equals(worldPath)&&scope.equals(CorrectedOriginScope.from(permit.scope()))&&boot.equals(permit.boot())&&files!=null&&code!=null&&code.matches(permit)&&code.matchesActualClassOrigin(CorrectedCaptureStageSpool.class);}
 public Runnable observeBootstrap(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code){
  if(!exact(s,w,fence,permit,files,code)||s.method_3788()!=0)return null;
  try{var witness=Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit);if(witness==null)return null;
   if(installation==null)installation=ModeCaptureSpawnProof.serial(CorrectedOriginWire.canonical(List.of("origins-corrected-capture-actual-installed-stage/1",witness.fields(),code.fields())));return observation(w);
  }catch(Exception|LinkageError denied){return null;}
 }
 public Runnable observeActive(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,CorrectedWoodlandRuntimeComposition.Token token,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code){
  if(!exact(s,w,fence,permit,files,code)||installation==null||token==null||!token.current(s,fence.scope())||!Full43NativeInventory.currentWoodlandRuntimeReadOnly(s,w,files,permit))return null;
  try{return observation(w);}catch(Exception|LinkageError denied){return null;}
 }
 private Runnable observation(class_3218 w)throws Exception{
  long tick=w.method_8510();byte[] raw=FiftyRegionalAdmission.canonical(List.of(DOMAIN,Map.of("scope",CorrectedCaptureNativeObserver.modeScope(scope),"boot",FiftyRegionalAdmission.hex(boot),"policySha",CorrectedOrdinarySiteCatalog.POLICY,"rootPathSha",rootPathSha,"rootDevice",rootDevice,"rootInode",rootInode,"issuedTick",tick,"expiresTick",Math.addExact(tick,1200),"nativeInstallationProofSha",installation)));byte[] seal=ModeCaptureSpawnProof.mac(key,raw);
  return ()->{try{publish(tick,raw,seal);}catch(Exception|LinkageError refused){/* stale source expires; never fabricated current lease */}};
 }
 private synchronized void publish(long tick,byte[] raw,byte[] seal)throws Exception{
  if(Thread.currentThread()==game||tick<=published||!current())return;byte[] bytes=CorrectedOriginWire.canonical(List.of(FILE,Map.of("raw",HexFormat.of().formatHex(raw),"tag",HexFormat.of().formatHex(seal))));Path dst=directory.resolve("current.stage");
  if(Files.exists(dst,LinkOption.NOFOLLOW_LINKS)){
   var a=attrs(dst);if(!a.isRegularFile()||a.fileKey()==null||!a.owner().equals(directoryIdentity.owner())||!a.permissions().equals(PosixFilePermissions.fromString("rw-------"))||a.size()<1||a.size()>8192||!Integer.valueOf(1).equals(Files.getAttribute(dst,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return;
   byte[] b;try(var in=Files.newInputStream(dst,LinkOption.NOFOLLOW_LINKS)){b=in.readNBytes((int)a.size()+1);}var c=attrs(dst);if(b.length!=a.size()||!a.fileKey().equals(c.fileKey())||a.size()!=c.size()||!a.lastModifiedTime().equals(c.lastModifiedTime())||!current())return;
   var doc=com.google.gson.JsonParser.parseString(new String(b,StandardCharsets.US_ASCII)).getAsJsonArray();if(doc.size()!=2||!FILE.equals(doc.get(0).getAsString()))return;var v=doc.get(1).getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("raw","tag"));byte[] previous=HexFormat.of().parseHex(ModeV2DeploymentPermit.str(v,"raw")),tag=HexFormat.of().parseHex(ModeV2DeploymentPermit.str(v,"tag"));if(!ModeCaptureSpawnProof.authentic(key,previous,tag))return;
   var old=com.google.gson.JsonParser.parseString(new String(previous,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();if(!FiftyRegionalAdmission.hex(boot).equals(ModeV2DeploymentPermit.str(old,"boot"))||!rootPathSha.equals(ModeV2DeploymentPermit.str(old,"rootPathSha"))||!installation.equals(ModeV2DeploymentPermit.str(old,"nativeInstallationProofSha"))||ModeV2DeploymentPermit.num(old,"issuedTick")>=tick)return;
  }
  Path temp=Files.createTempFile(directory,".capture-stage-",".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
  try{try(var ch=FileChannel.open(temp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){var bb=ByteBuffer.wrap(bytes);while(bb.hasRemaining())ch.write(bb);ch.force(true);}if(!current())return;Files.move(temp,dst,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);try(var dir=FileChannel.open(directory,StandardOpenOption.READ)){dir.force(true);}if(current())published=tick;}finally{Files.deleteIfExists(temp);}
 }
}
