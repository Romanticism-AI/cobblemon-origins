package origins.workshop;
import java.util.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.channels.FileChannel;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.concurrent.*;
import javax.crypto.*;
import com.google.gson.*;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Actual zero-client loaded stock registry witness published before worker
 * Journal creation, no economy or native player required. Both opaque
 * registry raw and exact boot/runtime outer envelope signed independently. */
public final class CorrectedCaptureStockRegistrySpool implements AutoCloseable{
 public static final String FILE="ORIGINS-CORRECTED-CAPTURE-REGISTRY-FILE-V1";
 private final Path root;private final PosixFileAttributes identity;private final Thread game;private final CorrectedOriginScope scope;private final UUID boot;private final String runtime;private final SecretKey key;
 private final ThreadPoolExecutor io=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(4),r->{var t=new Thread(r,"origins-native-stock-registry-worker");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
 private volatile boolean published,closed;private boolean observed;private volatile byte[] pending;private final java.util.concurrent.atomic.AtomicBoolean writing=new java.util.concurrent.atomic.AtomicBoolean();
 private CorrectedCaptureStockRegistrySpool(Path root,Thread game,CorrectedOriginScope scope,UUID boot,String runtime,SecretKey key)throws Exception{this.root=root;this.game=game;this.scope=scope;this.boot=boot;this.runtime=runtime;this.key=key;identity=attrs(root);if(!current())throw new IllegalArgumentException("exact private registry source root");}
 public static CorrectedCaptureStockRegistrySpool prepareOffThread(boolean explicit,Path root,Thread game,CorrectedOriginScope scope,UUID boot,String runtime,SecretKey key,String pin)throws Exception{
  if(!explicit||root==null||game==null||Thread.currentThread()==game||!root.isAbsolute()||!root.equals(root.toRealPath())||scope==null||!scope.exact()||boot==null||boot.equals(new UUID(0,0))||!NativeCaptureStockReceipt.hash(runtime)||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32])||!FinalPhysicalStageScope.digest(key.getEncoded()).equals(pin))return null;
  return new CorrectedCaptureStockRegistrySpool(root,game,scope,boot,runtime,key);
 }
 private static PosixFileAttributes attrs(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
 private boolean current()throws Exception{var a=attrs(root);return root.equals(root.toRealPath())&&a.isDirectory()&&identity.fileKey()!=null&&identity.fileKey().equals(a.fileKey())&&identity.owner().equals(a.owner())&&a.permissions().equals(PosixFilePermissions.fromString("rwx------"));}
 private static byte[] canon(Object x){var g=new GsonBuilder().serializeNulls().disableHtmlEscaping().create();return g.toJson(FinalGatherXpWire.sorted(g.toJsonTree(x))).getBytes(StandardCharsets.US_ASCII);}
 private byte[] mac(byte[] raw)throws Exception{var m=Mac.getInstance("HmacSHA256");m.init(key);return m.doFinal(raw);}
 public boolean bootstrap(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code){
  try{if(closed||observed||Thread.currentThread()!=game||s==null||w==null||fence==null||permit==null||files==null||code==null||!s.method_18854()||s.method_3788()!=0||w.method_8503()!=s||!fence.accepts(s,fence.scope())||!runtime.equals(fence.scope().runtime())||!scope.equals(CorrectedOriginScope.from(permit.scope()))||!boot.equals(permit.boot())||!code.matches(permit)||!code.matchesActualClassOrigin(getClass())||!Full43NativeInventory.currentWoodlandRuntimeReadOnly(s,w,files,permit))return false;
   var proof=CorrectedCaptureStockRegistryProof.observe(w,fence);if(proof==null)return false;var b=new TreeMap<String,Object>();b.put("boot",boot.toString().replace("-",""));b.put("runtime",runtime);b.put("raw",HexFormat.of().formatHex(proof.canonical()));b.put("tag",HexFormat.of().formatHex(proof.seal(key)));byte[] raw=canon(List.of(FILE,b));byte[] file=canon(Map.of("body",HexFormat.of().formatHex(raw),"seal",HexFormat.of().formatHex(mac(raw))));pending=file;observed=true;return pulse();
  }catch(Exception|LinkageError denied){return false;}
 }
 /** Exact same immutable actual native proof can retry private persistence
  * during bootstrap; no re-observation or boot authority fabrication. */
 public boolean pulse(){if(closed||Thread.currentThread()!=game||pending==null)return false;if(published||!writing.compareAndSet(false,true))return true;try{io.execute(()->{try{published=publish(pending);}catch(Exception|LinkageError denied){}finally{writing.set(false);}});return true;}catch(RejectedExecutionException denied){writing.set(false);return false;}}
 public boolean ready(){return published&&!closed;}
 private boolean publish(byte[] file)throws Exception{if(Thread.currentThread()==game||closed||!current())return false;Path dst=root.resolve("registry.receipt"),tmp=Files.createTempFile(root,".registry-native-",".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));try{try(var ch=FileChannel.open(tmp,StandardOpenOption.WRITE)){var b=ByteBuffer.wrap(file);while(b.hasRemaining())ch.write(b);ch.force(true);}if(!current())return false;try{Files.createLink(dst,tmp);}catch(FileAlreadyExistsException ignored){}Files.deleteIfExists(tmp);var a=attrs(dst);if(!a.isRegularFile()||a.fileKey()==null||!a.owner().equals(identity.owner())||!a.permissions().equals(PosixFilePermissions.fromString("rw-------"))||a.size()!=file.length||!Integer.valueOf(1).equals(Files.getAttribute(dst,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return false;byte[] data;try(var c=Files.newInputStream(dst,LinkOption.NOFOLLOW_LINKS)){data=c.readNBytes(file.length+1);}var b=attrs(dst);if(!Arrays.equals(file,data)||!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!current())return false;try(var dir=FileChannel.open(root,StandardOpenOption.READ)){dir.force(true);}return current();}finally{Files.deleteIfExists(tmp);}}
 public void close(){closed=true;io.shutdownNow();}
}
