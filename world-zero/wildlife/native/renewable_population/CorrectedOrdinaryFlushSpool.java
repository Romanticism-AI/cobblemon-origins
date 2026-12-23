package origins.nativeproof;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.util.*;
import javax.crypto.SecretKey;
/** Actual native flush token only; worker saves immutable signed receipt. */
final class CorrectedOrdinaryFlushSpool {
 static final String FILE="ORIGINS-CORRECTED-ORDINARY-FLUSH-FILE-V1";
 private final Path root;private final Thread game;private final PosixFileAttributes identity;private final SecretKey key;
 CorrectedOrdinaryFlushSpool(Path root,Thread game,SecretKey key)throws Exception{
  if(root==null||game==null||Thread.currentThread()==game||!root.isAbsolute()||!root.equals(root.toRealPath())||!ModeCaptureSpawnProof.key(key))throw new IllegalArgumentException();
  this.root=root;this.game=game;this.key=key;identity=attrs(root);if(!current())throw new IllegalArgumentException();
 }
 private static PosixFileAttributes attrs(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
 private boolean current()throws Exception{var a=attrs(root);return root.equals(root.toRealPath())&&identity.fileKey()!=null&&identity.fileKey().equals(a.fileKey())&&identity.owner().equals(a.owner())&&a.isDirectory()&&a.permissions().equals(PosixFilePermissions.fromString("rwx------"));}
 Runnable observe(CorrectedOrdinarySaveBoundary.Flush token){
  try{if(Thread.currentThread()!=game||token==null)return null;byte[] raw=token.payload(),tag=token.seal(key);String sha=ModeCaptureSpawnProof.serial(raw);byte[] b=CorrectedOriginWire.canonical(List.of(FILE,Map.of("raw",HexFormat.of().formatHex(raw),"tag",HexFormat.of().formatHex(tag))));
   return ()->{try{if(Thread.currentThread()!=game&&current())RenewableNativeReceiptSpool.publishModeV2Exact(root,sha,b);}catch(Exception|LinkageError denied){}};
  }catch(Exception|LinkageError denied){return null;}
 }
}
