package origins.nativeproof;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.crypto.SecretKey;
/** Actual native observer terminal -> immutable off-thread request -> independent durable ACK.
 * Never returns success merely because a source file was written. */
public final class CorrectedOrdinaryTerminalPort {
 public static final String FILE="ORIGINS-CORRECTED-ORDINARY-TERMINAL-FILE-V1",ACK="ORIGINS-CORRECTED-ORDINARY-TERMINAL-ACK-V1";
 private final Path root;private final Object rootKey;private final Thread game;private final SecretKey source,worker;private final String runtime;
 public CorrectedOrdinaryTerminalPort(boolean explicit,Path root,Thread game,SecretKey source,SecretKey worker,String sourcePin,String workerPin,String runtime)throws Exception{
  if(!explicit||root==null||game==null||Thread.currentThread()==game||!root.isAbsolute()||!root.equals(root.normalize())||!root.equals(root.toRealPath())||!ModeCaptureSpawnProof.distinct(source,worker)||!ModeCaptureSpawnProof.serial(source.getEncoded()).equals(sourcePin)||!ModeCaptureSpawnProof.serial(worker.getEncoded()).equals(workerPin)||!FiftyRegionalAdmission.digest(runtime))throw new IllegalArgumentException("explicit exact native ordinary terminal transport");
  this.root=root;this.game=game;this.source=source;this.worker=worker;this.runtime=runtime;rootKey=attrs(root).fileKey();if(!current())throw new IllegalArgumentException("private native terminal directory");
 }
 String workerPin(){try{return ModeCaptureSpawnProof.serial(worker.getEncoded());}catch(Exception denied){return "";}}
 boolean matches(Thread nativeThread,String terminalPin,String runtimePin,String... otherPins){try{return nativeThread==game&&runtime.equals(runtimePin)&&ModeCaptureSpawnProof.serial(source.getEncoded()).equals(terminalPin)&&!List.of(otherPins).contains(ModeCaptureSpawnProof.serial(worker.getEncoded()));}catch(Exception denied){return false;}}
 private static PosixFileAttributes attrs(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
 private boolean current()throws Exception{var a=attrs(root);return rootKey!=null&&rootKey.equals(a.fileKey())&&a.isDirectory()&&a.permissions().equals(PosixFilePermissions.fromString("rwx------"))&&root.equals(root.toRealPath());}
 private static byte[] wire(JsonElement x){return CorrectedCaptureBallFingerprint.canonical(x).getBytes(StandardCharsets.US_ASCII);}
 private static String key(String prefix,String terminal)throws Exception{return ModeCaptureSpawnProof.serial((prefix+terminal).getBytes(StandardCharsets.US_ASCII));}
 public boolean publish(SelectedOrdinaryHuntObserver.Terminal terminal){
  try{
   if(Thread.currentThread()==game||terminal==null||!current())return false;
   byte[] raw=terminal.payload(),tag=terminal.seal(source);String id=ModeCaptureSpawnProof.serial(raw);if(raw.length<1||raw.length>3500||!ModeCaptureSpawnProof.authentic(source,raw,tag))return false;
   var b=new JsonObject();b.addProperty("raw",HexFormat.of().formatHex(raw));b.addProperty("tag",HexFormat.of().formatHex(tag));b.addProperty("runtimeSha",runtime);var env=new JsonArray();env.add(FILE);env.add(b);
   RenewableNativeReceiptSpool.publishModeV2Exact(root,key("origins-ordinary-terminal/",id),wire(env));
   Path p=root.resolve(key("origins-ordinary-terminal-ack/",id)+".receipt");
   if(!Files.exists(p,LinkOption.NOFOLLOW_LINKS)||!current())return false;var a=attrs(p);
   if(!a.isRegularFile()||!a.owner().equals(attrs(root).owner())||!a.permissions().equals(PosixFilePermissions.fromString("rw-------"))||a.size()<1||a.size()>8192||!Integer.valueOf(1).equals(Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return false;
   byte[] bytes;try(var reader=Files.newByteChannel(p,Set.of(StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS))){var data=java.nio.ByteBuffer.allocate((int)a.size()+1);while(data.hasRemaining()&&reader.read(data)!=-1){}if(data.position()!=a.size())return false;bytes=Arrays.copyOf(data.array(),data.position());}
   var a2=attrs(p);if(!Objects.equals(a.fileKey(),a2.fileKey())||a2.size()!=a.size()||!a.lastModifiedTime().equals(a2.lastModifiedTime())||!current())return false;
   var out=JsonParser.parseString(new String(bytes,StandardCharsets.US_ASCII)).getAsJsonObject();if(!out.keySet().equals(Set.of("raw","tag"))||!Arrays.equals(bytes,wire(out)))return false;
   byte[] r=HexFormat.of().parseHex(out.get("raw").getAsString()),mac=HexFormat.of().parseHex(out.get("tag").getAsString());if(!ModeCaptureSpawnProof.authentic(worker,r,mac))return false;
   var ack=JsonParser.parseString(new String(r,StandardCharsets.US_ASCII)).getAsJsonArray();if(ack.size()!=2||!ACK.equals(ack.get(0).getAsString())||!Arrays.equals(r,wire(ack)))return false;var q=ack.get(1).getAsJsonObject();
   return q.keySet().equals(Set.of("terminalSha","runtimeSha","ingressProofSha"))&&id.equals(q.get("terminalSha").getAsString())&&runtime.equals(q.get("runtimeSha").getAsString())&&FiftyRegionalAdmission.digest(q.get("ingressProofSha").getAsString())&&current();
  }catch(Exception|LinkageError denied){return false;}
 }
}
