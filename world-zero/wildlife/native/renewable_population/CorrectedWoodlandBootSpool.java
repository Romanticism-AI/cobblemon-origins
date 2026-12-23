package origins.nativeproof;

import com.google.gson.*;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.util.*;
import java.util.concurrent.atomic.*;

/** Concrete bounded immutable private off-thread source for independent
 * Woodland signer. Main thread never reads files or waits for a worker.
 * A candidate response is data, not authority until all native signatures
 * and fresh actual registry/owner admission gates verify. */
public final class CorrectedWoodlandBootSpool implements CorrectedWoodlandBootCoordinator.Bridge,AutoCloseable{
 public static final String DOMAIN="ORIGINS-CORRECTED-WOODLAND-BOOT-REQUEST-V1";
 private static final Set<PosixFilePermission> DIR=PosixFilePermissions.fromString("rwx------"),FILE=PosixFilePermissions.fromString("rw-------");
 private final Path folder;private final Object directoryKey;private final UserPrincipal owner;private final AtomicReference<CorrectedWoodlandBootCoordinator.Request> pending=new AtomicReference<>();
 private final AtomicReference<CorrectedWoodlandBootCoordinator.Response> answer=new AtomicReference<>();
 private final AtomicBoolean stopped=new AtomicBoolean(),failed=new AtomicBoolean();
 private final Thread worker;
 private CorrectedWoodlandBootSpool(Path root)throws IOException{
  folder=root.toAbsolutePath().normalize();if(!folder.equals(folder.toRealPath())||!Files.isDirectory(folder,LinkOption.NOFOLLOW_LINKS)||!Files.getPosixFilePermissions(folder,LinkOption.NOFOLLOW_LINKS).equals(DIR))throw new IOException("private exact signer directory required");
  var attr=Files.readAttributes(folder,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);directoryKey=attr.fileKey();owner=Files.getOwner(folder,LinkOption.NOFOLLOW_LINKS);if(directoryKey==null)throw new IOException("signer directory identity absent");
  worker=new Thread(this::work,"origins-woodland-independent-signing-spool");worker.setDaemon(true);worker.start();
 }
 public static CorrectedWoodlandBootSpool open(boolean requested,Path root)throws IOException{return requested?new CorrectedWoodlandBootSpool(root):null;}
 static byte[] requestBytes(CorrectedWoodlandBootCoordinator.Request q){
  if(q==null||q.scope()==null||!q.scope().valid()||!Woodland43NativeRoster.REVIEW_STAGE.equals(q.scope().stage())||q.boot()==null||q.boot().equals(new UUID(0,0))||!CorrectedWoodlandRuntimeComposition.hash(q.permitSha())||!CorrectedWoodlandRuntimeComposition.hash(q.markerSha())||!CorrectedWoodlandRuntimeComposition.hash(q.stableLoadedIdentity())||!CorrectedWoodlandRuntimeComposition.exactAdapters(q.adapters(),CorrectedWoodlandRuntimeComposition.names(q.adapters())))throw new IllegalArgumentException("exact native boot request");
  var s=q.scope();var d=new TreeMap<String,Object>();d.put("world",s.world().toString());d.put("deployment",s.deployment().toString());d.put("stage",s.stage());d.put("geometry",s.geometry());d.put("packset",s.packset());d.put("runtime",s.runtime());d.put("boot",q.boot().toString());d.put("permitSha",q.permitSha());d.put("markerSha",q.markerSha());d.put("stableLoadedIdentitySha",q.stableLoadedIdentity());d.put("adapters",CorrectedWoodlandRuntimeComposition.names(q.adapters()));
  return new Gson().toJson(List.of(DOMAIN,d)).getBytes(StandardCharsets.US_ASCII);
 }
 private boolean sameDirectory()throws IOException{return folder.equals(folder.toRealPath())&&directoryKey.equals(Files.readAttributes(folder,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey())&&owner.equals(Files.getOwner(folder,LinkOption.NOFOLLOW_LINKS))&&DIR.equals(Files.getPosixFilePermissions(folder,LinkOption.NOFOLLOW_LINKS));}
 private void syncDir()throws IOException{try(var d=FileChannel.open(folder,StandardOpenOption.READ)){d.force(true);}}
 private byte[] readExact(Path p,int limit)throws IOException{
  if(!sameDirectory()||!p.getParent().equals(folder)||!p.equals(p.toRealPath())||!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!owner.equals(Files.getOwner(p,LinkOption.NOFOLLOW_LINKS))||!FILE.equals(Files.getPosixFilePermissions(p,LinkOption.NOFOLLOW_LINKS))||((Number)Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)).longValue()!=1)throw new IOException("not private exact signer file");
  var before=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(before.size()<1||before.size()>limit||before.fileKey()==null)throw new IOException("signer file exceeds boundary");
  byte[] raw;try(var in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){raw=in.readNBytes(limit+1);}
  var after=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(raw.length!=before.size()||!Objects.equals(before.fileKey(),after.fileKey())||before.size()!=after.size()||!before.lastModifiedTime().equals(after.lastModifiedTime())||!sameDirectory())throw new IOException("unstable signer response");return raw;
 }
 private void writeImmutable(Path p,byte[] raw)throws IOException{
  if(!sameDirectory())throw new IOException("signer directory replaced");
  if(Files.exists(p,LinkOption.NOFOLLOW_LINKS)){if(!Arrays.equals(raw,readExact(p,16384)))throw new IOException("signer request clobber refused");return;}
  Path temp=Files.createTempFile(folder,".request-",".tmp",PosixFilePermissions.asFileAttribute(FILE));
  try{try(var out=FileChannel.open(temp,StandardOpenOption.WRITE,StandardOpenOption.TRUNCATE_EXISTING)){var b=ByteBuffer.wrap(raw);while(b.hasRemaining())out.write(b);out.force(true);}Files.move(temp,p);syncDir();}finally{Files.deleteIfExists(temp);}
  if(!Arrays.equals(raw,readExact(p,16384)))throw new IOException("signer request readback drift");
 }
 private static byte[] unhex(JsonObject o,String name,int max,boolean empty){
  var v=o.get(name);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString())throw new IllegalArgumentException("wrong signer byte field");
  String raw=v.getAsString();if(raw.length()>max*2||(!empty&&raw.isEmpty())||!raw.matches("[0-9a-f]*")||raw.length()%2!=0)throw new IllegalArgumentException("invalid signer bytes");return HexFormat.of().parseHex(raw);
 }
 private static long number(JsonObject o,String name){var v=o.get(name);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!v.getAsString().matches("[0-9]{1,18}"))throw new IllegalArgumentException("wrong signer clock");return v.getAsLong();}
 private static CorrectedWoodlandBootCoordinator.Signed signed(JsonObject o){
  if(o==null||!o.keySet().equals(Set.of("raw","signature","publicDer","issued","expires")))throw new IllegalArgumentException("wrong signed response row");
  return new CorrectedWoodlandBootCoordinator.Signed(unhex(o,"raw",16384,true),unhex(o,"signature",64,false),unhex(o,"publicDer",256,false),number(o,"issued"),number(o,"expires"));
 }
 private static Map<String,Object> wire(CorrectedWoodlandBootCoordinator.Signed s){var m=new TreeMap<String,Object>();m.put("raw",HexFormat.of().formatHex(s.raw()));m.put("signature",HexFormat.of().formatHex(s.signature()));m.put("publicDer",HexFormat.of().formatHex(s.publicDer()));m.put("issued",s.issued());m.put("expires",s.expires());return m;}
 static byte[] responseBytes(CorrectedWoodlandBootCoordinator.Response r){
  var m=new TreeMap<String,Object>();m.put("requestSha",CorrectedWoodlandRuntimeComposition.sha(requestBytes(r.request())));m.put("operatorBinding",wire(r.operatorBinding()));m.put("compositionActivation",wire(r.compositionActivation()));m.put("ownerFenceActivation",wire(r.ownerFenceActivation()));return new Gson().toJson(m).getBytes(StandardCharsets.US_ASCII);
 }
 static CorrectedWoodlandBootCoordinator.Response parse(CorrectedWoodlandBootCoordinator.Request q,byte[] candidate){
  if(candidate==null||candidate.length<1||candidate.length>65536)throw new IllegalArgumentException("bounded private signature response");
  var o=JsonParser.parseString(new String(candidate,StandardCharsets.US_ASCII)).getAsJsonObject();
  if(!o.keySet().equals(Set.of("requestSha","operatorBinding","compositionActivation","ownerFenceActivation"))||!CorrectedWoodlandRuntimeComposition.sha(requestBytes(q)).equals(o.get("requestSha").getAsString()))throw new IllegalArgumentException("foreign native signer response");
  var r=new CorrectedWoodlandBootCoordinator.Response(q,signed(o.getAsJsonObject("operatorBinding")),signed(o.getAsJsonObject("compositionActivation")),signed(o.getAsJsonObject("ownerFenceActivation")));
  if(!Arrays.equals(candidate,responseBytes(r)))throw new IllegalArgumentException("noncanonical private signer response");return r;
 }
 private void work(){
  while(!stopped.get())try{
   var q=pending.get();
   if(q!=null){byte[] raw=requestBytes(q);String sha=CorrectedWoodlandRuntimeComposition.sha(raw);writeImmutable(folder.resolve(sha+".request"),raw);
    Path reply=folder.resolve(sha+".response");if(answer.get()==null&&Files.exists(reply,LinkOption.NOFOLLOW_LINKS))answer.set(parse(q,readExact(reply,65536)));
   }
   Thread.sleep(100);
  }catch(InterruptedException closed){return;}catch(Exception|LinkageError bad){failed.set(true);return;}
 }
 public boolean enqueue(CorrectedWoodlandBootCoordinator.Request q){try{requestBytes(q);return !stopped.get()&&!failed.get()&&pending.compareAndSet(null,q);}catch(RuntimeException refused){return false;}}
 public CorrectedWoodlandBootCoordinator.Response cached(CorrectedWoodlandBootCoordinator.Request q){if(stopped.get()||failed.get()||q==null||!q.equals(pending.get()))throw new IllegalStateException("private signer spool retired or mismatched");return answer.get();}
 public void retired(CorrectedWoodlandBootCoordinator.Request q){close();}
 public void close(){stopped.set(true);worker.interrupt();}
}
