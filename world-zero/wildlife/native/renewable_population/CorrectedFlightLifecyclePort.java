package origins.nativeproof;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.channels.FileChannel;
import java.nio.ByteBuffer;
import java.security.*;
import java.util.*;
import java.util.concurrent.ArrayBlockingQueue;
import javax.crypto.SecretKey;
/** Immutable signed control cache + bounded native source queue. Only worker
 * methods touch files. No filesystem or synchronous SQLite work on game thread.
 * OFF until exact independent stage and transport keys are supplied. */
public final class CorrectedFlightLifecyclePort implements CorrectedFlightLifecycleHost.Worker,AutoCloseable{
 static final String FILE="ORIGINS-CORRECTED-FLIGHT-LIFECYCLE-FILE-V1",FRAME="ORIGINS-CORRECTED-FLIGHT-CONTROL-FRAME-V1";
 private static final Set<String> DOMAINS=Set.of(CorrectedFlightLifecycleHost.PREPARED,CorrectedFlightLifecycleHost.BOUND,CorrectedFlightLifecycleHost.ARM,CorrectedFlightLifecycleHost.END,CorrectedFlightLifecycleHost.FLUSH);
 private static final Set<String> FIELDS=Set.of("scope","mode","policy","slot","runtimeSha","boot","observed","expires","nextGeneration","generation","phase","preparedSha","boundSha","dueSha","armSha","endSha","insert","due","removal");
 private record Source(String domain,CorrectedFlightLifecycleHost.Signed value){}
 private record Frame(long observed,long expires,Long next,Long generation,String phase,String prepared,String bound,String dueSha,String arm,String end,CorrectedFlightLifecycleHost.Signed insert,CorrectedFlightLifecycleHost.Signed due,CorrectedFlightLifecycleHost.Signed removal,String fingerprint){}
 private final Thread game;private final Path root;private final Object rootIdentity;private final CorrectedOriginScope scope;private final String runtime;private final UUID boot;private final SecretKey frameKey;
 private final ArrayBlockingQueue<Source> queue=new ArrayBlockingQueue<>(32);
 private volatile Frame frame;private volatile boolean closed,invalid;
 private CorrectedFlightLifecyclePort(Thread game,Path root,Object identity,CorrectedOriginScope scope,String runtime,UUID boot,SecretKey key){this.game=game;this.root=root;rootIdentity=identity;this.scope=scope;this.runtime=runtime;this.boot=boot;frameKey=key;}
 private static boolean hash(String s){return s!=null&&s.matches("[a-f0-9]{64}")&&!s.equals("0".repeat(64));}
 private static boolean privateDir(Path p)throws Exception{return p.isAbsolute()&&p.equals(p.toRealPath())&&Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS)&&Files.getPosixFilePermissions(p,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------"));}
 public static CorrectedFlightLifecyclePort openOffThread(boolean explicit,Thread game,Path root,CorrectedOriginScope scope,String runtime,UUID boot,SecretKey frameKey,String pin){
  if(!explicit||game==null||Thread.currentThread()==game||root==null||scope==null||!scope.exact()||!hash(runtime)||!FiftyRegionalAdmission.real(boot)||boot.equals(scope.world())||boot.equals(scope.deployment())||!ModeCaptureSpawnProof.key(frameKey)||!CorrectedNativeFlightMotion.sha(frameKey.getEncoded()).equals(pin))return null;
  try{if(!privateDir(root))return null;var a=Files.readAttributes(root,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);return a.fileKey()==null?null:new CorrectedFlightLifecyclePort(game,root,a.fileKey(),scope,runtime,boot,frameKey);}catch(Exception denied){return null;}
 }
 private boolean rootCurrent()throws Exception{return privateDir(root)&&rootIdentity.equals(Files.readAttributes(root,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey());}
 private static String nullable(JsonObject j,String k){return j.get(k).isJsonNull()?null:j.get(k).getAsString();}
 private static Long number(JsonObject j,String k){if(j.get(k).isJsonNull())return null;if(!j.get(k).isJsonPrimitive()||!j.get(k).getAsJsonPrimitive().isNumber())throw new IllegalArgumentException("flight frame integer");long n=j.get(k).getAsLong();if(n<0||!Long.toString(n).equals(j.get(k).getAsString()))throw new IllegalArgumentException("flight frame integer");return n;}
 private static CorrectedFlightLifecycleHost.Signed nested(JsonObject j,String k){if(j.get(k).isJsonNull())return null;var v=j.getAsJsonObject(k);if(!v.keySet().equals(Set.of("raw","tag")))throw new IllegalArgumentException("exact flight control wire");byte[] b=HexFormat.of().parseHex(v.get("raw").getAsString()),t=HexFormat.of().parseHex(v.get("tag").getAsString());if(b.length<1||b.length>8192||t.length!=32)throw new IllegalArgumentException("flight control wire size");return new CorrectedFlightLifecycleHost.Signed(b,t);}
 private static boolean regular(Path p,BasicFileAttributes a)throws Exception{return a.isRegularFile()&&a.fileKey()!=null&&a.size()>0&&a.size()<=32768&&Files.getPosixFilePermissions(p,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rw-------"));}
 private static boolean same(BasicFileAttributes a,BasicFileAttributes b){return a.fileKey().equals(b.fileKey())&&a.size()==b.size()&&a.lastModifiedTime().equals(b.lastModifiedTime());}
 private byte[] read(Path p)throws Exception{if(!p.getParent().equals(root)||!rootCurrent())throw new SecurityException("changed flight spool root");var a=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!regular(p,a))throw new SecurityException("unsafe flight frame");byte[] b=new byte[(int)a.size()];try(var in=FileChannel.open(p,StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){var target=ByteBuffer.wrap(b);while(target.hasRemaining()&&in.read(target)>0){}if(target.hasRemaining()||in.read(ByteBuffer.allocate(1))!=-1)throw new SecurityException("flight frame size changed");}if(b.length!=a.size()||!same(a,Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS))||!rootCurrent())throw new SecurityException("changed flight frame");return b;}
 private Frame decode(Path p)throws Exception{
  byte[] encoded=read(p);var obj=JsonParser.parseString(new String(encoded,StandardCharsets.US_ASCII)).getAsJsonObject();
  if(!obj.keySet().equals(Set.of("raw","tag"))||!Arrays.equals(encoded,CorrectedCaptureBallFingerprint.canonical(obj).getBytes(StandardCharsets.US_ASCII)))throw new SecurityException("noncanonical flight control file");
  byte[] raw=HexFormat.of().parseHex(obj.get("raw").getAsString()),tag=HexFormat.of().parseHex(obj.get("tag").getAsString());if(tag.length!=32||!MessageDigest.isEqual(tag,ModeCaptureSpawnProof.mac(frameKey,raw)))throw new SecurityException("flight control HMAC");
  var a=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(a.size()!=2||!FRAME.equals(a.get(0).getAsString())||!Arrays.equals(raw,CorrectedCaptureBallFingerprint.canonical(a).getBytes(StandardCharsets.US_ASCII)))throw new SecurityException("noncanonical flight frame");
  var j=a.get(1).getAsJsonObject();if(!j.keySet().equals(FIELDS)||!j.get("scope").equals(new Gson().toJsonTree(scope.fields()))||!CorrectedFlightLifecycleHost.MODE.equals(nullable(j,"mode"))||!CorrectedFlightLifecycleHost.POLICY.equals(nullable(j,"policy"))||!CorrectedFlightLifecycleHost.SLOT.equals(nullable(j,"slot"))||!runtime.equals(nullable(j,"runtimeSha"))||!FiftyRegionalAdmission.hex(boot).equals(nullable(j,"boot")))throw new SecurityException("foreign flight scope");
  long observed=number(j,"observed"),expires=number(j,"expires");if(expires<observed||expires>observed+20||!p.getFileName().toString().equals(String.format(Locale.ROOT,"flight-control-%020d.receipt",observed)))throw new SecurityException("wrong flight control clock");
  Long next=number(j,"nextGeneration"),g=number(j,"generation");String phase=nullable(j,"phase"),prepared=nullable(j,"preparedSha"),bound=nullable(j,"boundSha"),due=nullable(j,"dueSha"),arm=nullable(j,"armSha"),end=nullable(j,"endSha");
  if(g==null?(phase!=null||prepared!=null||next==null||next!=1):g<1||!Set.of("RESERVED","BOUND","SCHEDULED","MOVING","STOPPED","RETIRED").contains(phase)||!hash(prepared)||(phase.equals("RETIRED")?(next==null||next!=g+1):next!=null))throw new SecurityException("invalid flight frame phase");
  for(String h:Arrays.asList(bound,due,arm,end))if(h!=null&&!hash(h))throw new SecurityException("invalid flight control source hash");
  return new Frame(observed,expires,next,g,phase,prepared,bound,due,arm,end,nested(j,"insert"),nested(j,"due"),nested(j,"removal"),CorrectedNativeFlightMotion.sha(raw));
 }
 /** Worker-only immutable newest frame install. Native tick reads no path. */
 public boolean refreshOffThread(){
  if(Thread.currentThread()==game||closed||invalid)return false;try{
   if(!rootCurrent())throw new SecurityException("changed native flight spool");
   List<Path> files;try(var s=Files.list(root)){files=s.filter(p->p.getFileName().toString().matches("flight-control-[0-9]{20}\\.receipt")).sorted().toList();}
   if(files.size()>65536)throw new SecurityException("unbounded native flight frames");if(files.isEmpty())return false;var f=decode(files.getLast());var old=frame;
   if(old!=null&&(f.observed()<old.observed()||f.observed()==old.observed()&&!f.fingerprint().equals(old.fingerprint())))throw new SecurityException("flight control rollback/alias");frame=f;return true;
  }catch(Exception|LinkageError denied){invalid=true;return false;}
 }
 /** Worker-only bounded immutable source spool. Actual file write/fsync is
  * outside the game thread; no fake acknowledgement if writing fails. */
 public boolean drainOffThread(){
  if(Thread.currentThread()==game||closed||invalid)return false;
  try{for(int i=0;i<32;i++){var item=queue.peek();if(item==null)return true;var s=item.value();byte[] raw=s.raw();String head=FILE+"\n"+runtime+"\n"+item.domain()+"\n"+HexFormat.of().formatHex(s.tag())+"\n"+raw.length+"\n";byte[] h=head.getBytes(StandardCharsets.US_ASCII);byte[] file=new byte[h.length+raw.length];System.arraycopy(h,0,file,0,h.length);System.arraycopy(raw,0,file,h.length,raw.length);
   Path out=root.resolve(CorrectedNativeFlightMotion.sha(("origins-flight-source/"+CorrectedNativeFlightMotion.sha(raw)).getBytes(StandardCharsets.US_ASCII))+".receipt");
   if(!rootCurrent())throw new SecurityException("changed flight spool root");
   Path tmp=Files.createTempFile(root,".flight-source-",".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
   try{try(var ch=FileChannel.open(tmp,StandardOpenOption.WRITE)){var b=ByteBuffer.wrap(file);while(b.hasRemaining())ch.write(b);ch.force(true);}try{Files.createLink(out,tmp);}catch(FileAlreadyExistsException already){}finally{Files.deleteIfExists(tmp);}}
   finally{Files.deleteIfExists(tmp);}if(!Arrays.equals(file,read(out)))throw new SecurityException("changed immutable flight source");
   try(var d=FileChannel.open(root,StandardOpenOption.READ)){d.force(true);}queue.remove(item);
  }return queue.isEmpty();}catch(Exception|LinkageError denied){invalid=true;return false;}
 }
 private Frame at(long t){var f=frame;return !closed&&!invalid&&Thread.currentThread()==game&&f!=null&&f.observed()<=t&&t<=f.expires()?f:null;}
 public boolean boot(UUID b){return boot.equals(b);}
 public boolean current(CorrectedOriginScope s,String p,long t){return scope.equals(s)&&CorrectedFlightLifecycleHost.POLICY.equals(p)&&at(t)!=null;}
 public Long nextGeneration(long t){var f=at(t);return f==null?null:f.next();}
 public boolean publish(String d,CorrectedFlightLifecycleHost.Signed exact){return !closed&&!invalid&&Thread.currentThread()==game&&DOMAINS.contains(d)&&exact!=null&&exact.raw().length>0&&exact.raw().length<=8192&&exact.tag().length==32&&queue.offer(new Source(d,exact));}
 public CorrectedFlightLifecycleHost.Signed insertion(long g,String p,long t){var f=at(t);return f!=null&&Objects.equals(f.generation(),g)&&Objects.equals(f.prepared(),p)?f.insert():null;}
 public CorrectedFlightLifecycleHost.Signed due(long g,String b,long t){var f=at(t);return f!=null&&Objects.equals(f.generation(),g)&&Objects.equals(f.bound(),b)?f.due():null;}
 public CorrectedFlightLifecycleHost.Signed removal(long g,long t){var f=at(t);return f!=null&&Objects.equals(f.generation(),g)?f.removal():null;}
 public CorrectedFlightLifecycleHost.Signed recoveryRemoval(long t){var f=at(t);return f==null?null:f.removal();}
 public CorrectedFlightLifecycleHost.Durable durable(long g,long t){var f=at(t);return f!=null&&Objects.equals(f.generation(),g)?new CorrectedFlightLifecycleHost.Durable(f.bound(),f.dueSha(),f.arm(),f.end()):null;}
 public boolean retired(long g,long t){var f=at(t);return f!=null&&Objects.equals(f.generation(),g)&&"RETIRED".equals(f.phase());}
 public void close(){closed=true;frame=null;queue.clear();}
}
