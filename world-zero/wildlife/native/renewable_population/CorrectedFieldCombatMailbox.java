package origins.nativeproof;

import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import javax.crypto.SecretKey;
import net.minecraft.class_3222;

/** OFF immutable field native file transport; no filesystem access on game thread.
 * Signed durable permits remain independently validated by CorrectedFieldCombatHost.
 */
public final class CorrectedFieldCombatMailbox implements CorrectedFieldCombatHost.Worker,AutoCloseable {
 static final String FILE="ORIGINS-CORRECTED-FIELD-NATIVE-FILE-V1",OUT="ORIGINS-CORRECTED-FIELD-WORKER-PERMIT-FILE-V1",STATUS="ORIGINS-CORRECTED-FIELD-WORKER-STATUS-V1";
 public interface ProfileSource {
  boolean current(CorrectedOriginScope scope,long now);
  CorrectedFieldCombatHost.ActorGate actor(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,long now);
  boolean stillActor(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,CorrectedFieldCombatHost.ActorGate original,CorrectedFieldCombatHost.ActorGate current,long now);
 }
 private record Status(long observed,boolean available,Long next,Long generation,String phase,String boundSha,String lastHitSha,String terminal){}
 private final Path root;private final Object rootKey;private final Thread game;private final CorrectedOriginScope scope;private final String runtime;private final ProfileSource profiles;
 private final CorrectedFieldCombatHost.Keys keys;private final SecretKey statusKey;private final boolean classMode;private final UUID boot;private final CorrectedClassFieldV3Catalog.SiteReview v3;private final CorrectedSupportFieldCatalog.SiteReview support;private String domain(String old){return support!=null?CorrectedFieldCombatHost.supportDomain(old):v3==null?CorrectedFieldCombatHost.domain(classMode,old):CorrectedFieldCombatHost.domain(true,old).replace("-V2","-V3");}private String policy(){return support!=null?support.policy():v3!=null?v3.policy():classMode?CorrectedFieldCombatHost.CLASS_POLICY:CorrectedFieldCombatHost.POLICY;}private String mode(){return support!=null?CorrectedSupportFieldCatalog.MODE:v3!=null?CorrectedClassFieldV3Catalog.MODE:classMode?CorrectedFieldCombatHost.CLASS_MODE:CorrectedFieldCombatHost.MODE;}
 private String slot(){return support!=null?support.slot():v3==null?CorrectedFieldCombatHost.SLOT:v3.slot();}
 private final ThreadPoolExecutor io=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(64),r->{var t=new Thread(r,"origins-field-combat-files");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
 private final Map<String,CorrectedFieldCombatHost.Signed> permits=new ConcurrentHashMap<>();private final Set<String> requests=ConcurrentHashMap.newKeySet();private final AtomicBoolean statusQueued=new AtomicBoolean();private volatile Status status;private volatile boolean closed;
 public CorrectedFieldCombatMailbox(boolean explicit,Path root,Thread game,CorrectedOriginScope scope,String runtime,ProfileSource profiles,CorrectedFieldCombatHost.Keys keys,SecretKey statusKey)throws Exception{
  this(explicit,root,game,scope,runtime,profiles,keys,statusKey,false,null);
 }
 public CorrectedFieldCombatMailbox(boolean explicit,Path root,Thread game,CorrectedOriginScope scope,String runtime,ProfileSource profiles,CorrectedFieldCombatHost.Keys keys,SecretKey statusKey,boolean classMode)throws Exception{this(explicit,root,game,scope,runtime,profiles,keys,statusKey,classMode,null);}
 public CorrectedFieldCombatMailbox(boolean explicit,Path root,Thread game,CorrectedOriginScope scope,String runtime,ProfileSource profiles,CorrectedFieldCombatHost.Keys keys,SecretKey statusKey,boolean classMode,UUID boot)throws Exception{this(explicit,root,game,scope,runtime,profiles,keys,statusKey,classMode,boot,null);}
 public CorrectedFieldCombatMailbox(boolean explicit,Path root,Thread game,CorrectedOriginScope scope,String runtime,ProfileSource profiles,CorrectedFieldCombatHost.Keys keys,SecretKey statusKey,boolean classMode,UUID boot,CorrectedClassFieldV3Catalog.SiteReview v3)throws Exception{this(explicit,root,game,scope,runtime,profiles,keys,statusKey,classMode,boot,v3,null);}
 public CorrectedFieldCombatMailbox(boolean explicit,Path root,Thread game,CorrectedOriginScope scope,String runtime,ProfileSource profiles,CorrectedFieldCombatHost.Keys keys,SecretKey statusKey,boolean classMode,UUID boot,CorrectedClassFieldV3Catalog.SiteReview v3,CorrectedSupportFieldCatalog.SiteReview support)throws Exception{
  this.classMode=classMode;this.boot=boot;this.v3=v3;this.support=support;
  if(!explicit||root==null||game==null||Thread.currentThread()==game||scope==null||!scope.exact()||classMode&&(!FiftyRegionalAdmission.real(boot)||boot.equals(scope.world())||boot.equals(scope.deployment()))||!classMode&&(boot!=null||v3!=null||support!=null)||v3!=null&&support!=null||!FiftyRegionalAdmission.digest(runtime)||profiles==null||keys==null||!keys.valid()||!ModeCaptureSpawnProof.distinct(keys.prepared(),keys.bound(),keys.insert(),keys.ticket(),keys.hit(),keys.flush(),statusKey)||!root.isAbsolute()||!root.equals(root.normalize())||!root.equals(root.toRealPath()))throw new IllegalArgumentException("exact private independent field mailbox");
  this.root=root;this.game=game;this.scope=scope;this.runtime=runtime;this.profiles=profiles;this.keys=keys;this.statusKey=statusKey;rootKey=attrs(root).fileKey();if(!diskCurrent())throw new IllegalArgumentException("actual private field directory");
 }
 private static PosixFileAttributes attrs(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
 private boolean diskCurrent()throws Exception{var a=attrs(root);return rootKey!=null&&rootKey.equals(a.fileKey())&&a.isDirectory()&&a.permissions().equals(PosixFilePermissions.fromString("rwx------"))&&root.equals(root.toRealPath());}
 private static byte[] wire(JsonElement v){return CorrectedCaptureBallFingerprint.canonical(v).getBytes(StandardCharsets.US_ASCII);}
 private static String serial(String s){try{return ModeCaptureSpawnProof.serial(s.getBytes(StandardCharsets.US_ASCII));}catch(Exception ex){throw new IllegalStateException(ex);}}
 private static String sha(byte[] b){try{return ModeCaptureSpawnProof.serial(b);}catch(Exception ex){throw new IllegalStateException(ex);}}
 private SecretKey nativeKey(String domain){
  if(domain==null)return null;String original=null;
  for(String base:List.of(CorrectedFieldCombatHost.PREPARED,CorrectedFieldCombatHost.BOUND,CorrectedFieldCombatHost.HIT,CorrectedFieldCombatHost.EXPIRED,CorrectedFieldCombatHost.FLUSH,CorrectedFieldCombatHost.UNSTARTED_FLUSH))if(domain(base).equals(domain))original=base;
  if(original==null)return null;return switch(original){case CorrectedFieldCombatHost.PREPARED->keys.prepared();case CorrectedFieldCombatHost.BOUND->keys.bound();case CorrectedFieldCombatHost.HIT,CorrectedFieldCombatHost.EXPIRED->keys.hit();case CorrectedFieldCombatHost.FLUSH,CorrectedFieldCombatHost.UNSTARTED_FLUSH->keys.flush();default->null;};
 }
 private static Long number(JsonObject b,String k){return b.has(k)&&!b.get(k).isJsonNull()?b.get(k).getAsLong():null;}
 private static String string(JsonObject b,String k){return b.has(k)&&!b.get(k).isJsonNull()?b.get(k).getAsString():null;}
 private boolean game(){return !closed&&Thread.currentThread()==game;}
 private boolean scope(JsonObject x){return x.has("scope")&&x.getAsJsonObject("scope").equals(new Gson().toJsonTree(scope.fields()))&&mode().equals(string(x,"mode"))&&policy().equals(string(x,"policy"))&&slot().equals(string(x,"slot"));}
 static boolean exactBoot(boolean classMode,UUID boot,String domain,JsonObject b){
  return !classMode||FiftyRegionalAdmission.real(boot)&&b!=null&&FiftyRegionalAdmission.hex(boot).equals(string(b,(CorrectedFieldCombatHost.domain(true,STATUS).equals(domain)||CorrectedFieldCombatHost.domain(true,STATUS).replace("-V2","-V3").equals(domain)||CorrectedFieldCombatHost.supportDomain(STATUS).equals(domain))?"boot":"encounterBoot"));
 }
 private JsonObject verify(String domain,CorrectedFieldCombatHost.Signed signed,SecretKey key)throws Exception{
  if(signed==null||key==null||signed.raw().length<1||signed.raw().length>3500||!ModeCaptureSpawnProof.authentic(key,signed.raw(),signed.tag()))return null;var j=JsonParser.parseString(new String(signed.raw(),StandardCharsets.US_ASCII)).getAsJsonArray();if(j.size()!=2||!domain.equals(j.get(0).getAsString())||!Arrays.equals(signed.raw(),wire(j)))return null;var b=j.get(1).getAsJsonObject();return scope(b)&&exactBoot(classMode,boot,domain,b)?b:null;
 }
 public boolean publish(String domain,CorrectedFieldCombatHost.Signed signed){
  if(!game())return false;try{if(verify(domain,signed,nativeKey(domain))==null)return false;var b=new JsonObject();b.addProperty("domain",domain);b.addProperty("raw",HexFormat.of().formatHex(signed.raw()));b.addProperty("tag",HexFormat.of().formatHex(signed.tag()));b.addProperty("runtimeSha",runtime);var f=new JsonArray();f.add(domain(FILE));f.add(b);byte[] bytes=wire(f);String id=serial("field-in/"+domain+"/"+sha(signed.raw()));
   io.execute(()->{try{if(!closed&&diskCurrent())RenewableNativeReceiptSpool.publishModeV2Exact(root,id,bytes);}catch(Exception|LinkageError ex){closeFailure();}});return true;
  }catch(Exception|LinkageError ex){return false;}
 }
 private CorrectedFieldCombatHost.Signed read(String id,String domain,SecretKey key)throws Exception{
  if(Thread.currentThread()==game||closed||!diskCurrent())return null;var path=root.resolve(id+".permit");if(!Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS))return null;var before=attrs(path);
  if(!before.permissions().equals(PosixFilePermissions.fromString("rw-------"))||before.size()<1||before.size()>8192||before.fileKey()==null||!before.owner().equals(attrs(root).owner())||!Integer.valueOf(1).equals(Files.getAttribute(path,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  byte[] bytes;try(var in=Files.newInputStream(path,LinkOption.NOFOLLOW_LINKS)){bytes=in.readNBytes(8193);}var after=attrs(path);
  if(!diskCurrent()||bytes.length!=before.size()||!before.fileKey().equals(after.fileKey())||before.size()!=after.size()||!before.lastModifiedTime().equals(after.lastModifiedTime()))return null;
  var f=JsonParser.parseString(new String(bytes,StandardCharsets.US_ASCII)).getAsJsonArray();if(f.size()!=2||!domain(OUT).equals(f.get(0).getAsString())||!Arrays.equals(bytes,wire(f)))return null;var b=f.get(1).getAsJsonObject();if(!b.keySet().equals(Set.of("domain","raw","tag","runtimeSha"))||!domain.equals(string(b,"domain"))||!runtime.equals(string(b,"runtimeSha")))return null;
  var value=new CorrectedFieldCombatHost.Signed(HexFormat.of().parseHex(string(b,"raw")),HexFormat.of().parseHex(string(b,"tag")));return verify(domain,value,key)==null?null:value;
 }
 private void pollStatus(){
  if(!game()||!statusQueued.compareAndSet(false,true))return;try{io.execute(()->{try{
   var v=read(serial("field-status/latest"),domain(STATUS),statusKey);var b=v==null?null:verify(domain(STATUS),v,statusKey);if(b==null||!runtime.equals(string(b,"runtimeSha")))return;
   var next=new Status(b.get("observed").getAsLong(),b.get("available").getAsBoolean(),number(b,"nextGeneration"),number(b,"generation"),string(b,"phase"),string(b,"boundSha"),string(b,"lastHitSha"),string(b,"terminal"));
   if(next.observed<0||next.available!=(next.next!=null)||next.next!=null&&next.next<1)return;var old=status;if(old==null||next.observed>=old.observed)status=next;
  }catch(Exception|LinkageError denied){}finally{statusQueued.set(false);}});}catch(RejectedExecutionException denied){statusQueued.set(false);}
 }
 private Status currentStatus(long now){if(!game())return null;pollStatus();var v=status;return v!=null&&v.observed<=now&&now-v.observed<=40?v:null;}
 public boolean current(CorrectedOriginScope sc,String policy,String curve,long now){return game()&&scope.equals(sc)&&policy().equals(policy)&&CorrectedFieldCombatHost.CURVE.equals(curve)&&profiles.current(sc,now)&&currentStatus(now)!=null;}
 public CorrectedFieldCombatHost.ActorGate actor(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,long now){return current(sc,policy(),CorrectedFieldCombatHost.CURVE,now)&&site!=null&&site.slot().equals(slot())?profiles.actor(sc,site,actor,now):null;}
 public boolean stillActor(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,CorrectedFieldCombatHost.ActorGate original,CorrectedFieldCombatHost.ActorGate current,long now){return current(sc,policy(),CorrectedFieldCombatHost.CURVE,now)&&profiles.stillActor(sc,site,actor,original,current,now);}
 public Long nextGeneration(long now){var v=currentStatus(now);return v!=null&&v.available?v.next:null;}
 public boolean mayPrepare(long generation,long now){var v=currentStatus(now);return v!=null&&v.available&&v.next!=null&&v.next==generation;}
 private CorrectedFieldCombatHost.Signed permit(String id,String domain,SecretKey key){
  if(!game())return null;var x=permits.get(id);if(x!=null)return x;if(permits.size()>=128||requests.size()>=64||!requests.add(id))return null;
  try{io.execute(()->{try{var s=read(id,domain,key);if(s!=null)permits.putIfAbsent(id,s);}catch(Exception|LinkageError denied){}finally{requests.remove(id);}});}catch(RejectedExecutionException denied){requests.remove(id);}return null;
 }
 public CorrectedFieldCombatHost.Signed insertion(long generation,String preparedSha,long now){if(!game()||generation<1||!FiftyRegionalAdmission.digest(preparedSha))return null;return permit(serial("field-insert/"+generation),domain(CorrectedFieldCombatHost.INSERT),keys.insert());}
 public CorrectedFieldCombatHost.Signed ticket(long generation,String boundSha,int ordinal,long now){if(!game()||generation<1||ordinal<1||ordinal>64||!FiftyRegionalAdmission.digest(boundSha))return null;return permit(serial("field-ticket/"+generation+"/"+ordinal),domain(CorrectedFieldCombatHost.TICKET),keys.ticket());}
 public CorrectedFieldCombatHost.TerminalState durableTerminal(long generation,String reason,long now){
  var v=currentStatus(now);if(v==null||v.generation==null||v.generation!=generation)return null;boolean lethal="TERMINAL_PENDING".equals(v.phase)&&"FIELD_LETHAL_NO_REWARD".equals(v.terminal);
  if("UNSTARTED".equals(reason)&&Set.of("PREPARED","INSERTING").contains(v.phase)&&v.boundSha==null&&v.lastHitSha==null)return new CorrectedFieldCombatHost.TerminalState(null,null,false);
  if("KILLED".equals(reason)&&lethal)return new CorrectedFieldCombatHost.TerminalState(v.boundSha,v.lastHitSha,true);
  if("DISCARDED".equals(reason)&&Set.of("INSERTING","ACTIVE","ACTION_ISSUED").contains(v.phase))return new CorrectedFieldCombatHost.TerminalState(v.boundSha,v.lastHitSha,false);return null;
 }
 public boolean durableHit(long generation,String boundSha,String hitSha,long now){var v=currentStatus(now);return classMode&&v!=null&&v.generation!=null&&v.generation==generation&&Set.of("ACTIVE","ACTION_ISSUED").contains(v.phase)&&FiftyRegionalAdmission.digest(boundSha)&&FiftyRegionalAdmission.digest(hitSha)&&boundSha.equals(v.boundSha)&&hitSha.equals(v.lastHitSha);}
 public boolean durableRetired(long generation,long now){var v=currentStatus(now);if(v==null||v.generation==null||v.generation!=generation||!"RETIRED".equals(v.phase))return false;permits.clear();return true;}
 private void closeFailure(){closed=true;status=null;permits.clear();}
 @Override public void close(){closeFailure();io.shutdown();}
}
