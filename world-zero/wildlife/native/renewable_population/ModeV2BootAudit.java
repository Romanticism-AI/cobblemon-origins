package origins.nativeproof;
import java.io.*;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.GeneralSecurityException;
import java.util.*;
/** Off-native-thread durable exclusive boot burn and exact signed ready
 * artifact. The latter carries no client, battle or progression grant. */
final class ModeV2BootAudit {
 static final String CLAIM="ORIGINS-STAGE33-MODE-V2-BOOT-CLAIM-V1",READY="ORIGINS-STAGE33-MODE-V2-BOOT-READY-V1";
 private final ModeV2DeploymentPermit.Approved permit;private final Path root;private final String prefix;
 private ModeV2BootAudit(ModeV2DeploymentPermit.Approved p){permit=p;root=p.dir("ready");prefix="boot-"+FiftyRegionalAdmission.hex(p.boot());}
 static ModeV2BootAudit claim(ModeV2DeploymentPermit.Approved p)throws Exception{
  if(p==null||!p.current()||!ModeV2DeploymentPermit.directoriesCurrent(p))throw new IOException("unreviewed boot audit");
  var out=new ModeV2BootAudit(p);byte[] raw=FiftyRegionalAdmission.canonical(List.of(CLAIM,p.scope().fields(),FiftyRegionalAdmission.hex(p.boot()),p.activeRuntime(),p.runtimeJarSha(),p.permitSha()));
  out.publish(out.prefix+".claim",out.envelope(raw));return out;
 }
 void ready(ModeV2FabricEntrypoint.ReadyToken t)throws Exception{
  if(t==null||!t.exact(permit))throw new GeneralSecurityException("exact native private readiness token required");
  publish(prefix+".ready",envelope(t.payload()));
 }
 private byte[] envelope(byte[] raw)throws GeneralSecurityException{
  return ("{\"body\":\""+HexFormat.of().formatHex(raw)+"\",\"tag\":\""+HexFormat.of().formatHex(ModeCaptureSpawnProof.mac(permit.key("ready"),raw))+"\"}").getBytes(java.nio.charset.StandardCharsets.US_ASCII);
 }
 private void publish(String n,byte[] bytes)throws Exception{
  if(!permit.identities().get("ready").equals(ModeV2DeploymentPermit.directory(root,true)))throw new IOException("ready root changed");
  Path p=root.resolve(n),tmp=Files.createTempFile(root,".mode-v2-boot-",".tmp",PosixFilePermissions.asFileAttribute(ModeV2DeploymentPermit.FILE_MODE));
  try{
   try(var out=FileChannel.open(tmp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){var buf=ByteBuffer.wrap(bytes);while(buf.hasRemaining())out.write(buf);out.force(true);}
   if(!permit.identities().get("ready").equals(ModeV2DeploymentPermit.directory(root,true)))throw new IOException("ready root changed");
   Files.createLink(p,tmp);Files.delete(tmp);try(var dir=FileChannel.open(root,StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){dir.force(true);}
   if(!Arrays.equals(bytes,ModeV2DeploymentPermit.file(p,65536,true,Files.getOwner(root,LinkOption.NOFOLLOW_LINKS))))throw new IOException("boot audit readback changed");
  }finally{Files.deleteIfExists(tmp);}
 }
 private static String hex(UUID u){return FiftyRegionalAdmission.hex(u);}
}
