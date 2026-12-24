package origins.nativeproof;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import javax.crypto.SecretKey;
import net.minecraft.class_3218;
/** Exact survey/prepare/bound/terminal/egg/return native source and signed
 * worker ACK/permit/due. Native thread only handles immutable memory. */
final class CorrectedGuardianLifecyclePort implements AutoCloseable {
 static final String FILE="ORIGINS-CORRECTED-GUARDIAN-LIFECYCLE-FILE-V1",ACK="ORIGINS-CORRECTED-GUARDIAN-LIFECYCLE-ACK-V1";
 static final String PREPARED="ORIGINS-STAGE33-SELECTED-GUARDIAN-PREPARED-V1",BOUND="ORIGINS-STAGE33-SELECTED-GUARDIAN-BOUND-V1",TERMINAL="ORIGINS-STAGE33-SELECTED-GUARDIAN-TERMINAL-V1",EGG="ORIGINS-STAGE33-SELECTED-GUARDIAN-EGG-V1",RETURN="ORIGINS-STAGE33-SELECTED-GUARDIAN-RETURN-V1";
 private final Path root;private final Object rootKey;private final Thread game;private final CorrectedOriginScope scope;private final String runtime;private final byte[] survey,spawn,terminal,completion,permit;private final SecretKey due;
 private record Ack(String kind,byte[] raw,String tag){Ack{if(raw!=null)raw=raw.clone();}@Override public byte[] raw(){return raw==null?null:raw.clone();}}
 private static final class Pending{final String domain,id,run;final byte[] raw;final String tag;final AtomicBoolean queued=new AtomicBoolean();volatile Ack ack;volatile long attempts;boolean consumed;Pending(String domain,String id,String run,byte[] raw,String tag){this.domain=domain;this.id=id;this.run=run;this.raw=raw.clone();this.tag=tag;}}
 private static final String ROOM="ORIGINS-CORRECTED-GUARDIAN-ROOM-CONTROL-V1";
 private record Seat(String session,String run,String state){}
 private record Frame(String boot,long observed,long expires,Map<String,Seat> seats){}
 private volatile Frame roomFrame;private String roomBoot;private long roomFrontier=-1;private final AtomicBoolean roomQueued=new AtomicBoolean();
 private final Map<String,Pending> pending=new ConcurrentHashMap<>();private final ThreadPoolExecutor io=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(24),r->{var t=new Thread(r,"origins-guardian-lifecycle-files");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());private volatile boolean closed;
 CorrectedGuardianLifecyclePort(boolean explicit,Path root,Thread game,CorrectedOriginScope scope,String runtime,byte[] survey,byte[] spawn,byte[] terminal,byte[] completion,byte[] permit,SecretKey due)throws Exception{
  if(!explicit||root==null||game==null||Thread.currentThread()==game||scope==null||!scope.exact()||!FiftyRegionalAdmission.digest(runtime)||!root.isAbsolute()||!root.equals(root.normalize())||!root.equals(root.toRealPath())||!ModeCaptureSpawnProof.key(due))throw new IllegalArgumentException("exact private guardian lifecycle");
  var keys=List.of(survey,spawn,terminal,completion,permit,due.getEncoded());var pins=new HashSet<String>();for(byte[] k:keys)if(k.length!=32||Arrays.equals(k,new byte[32])||!pins.add(ModeCaptureSpawnProof.serial(k)))throw new IllegalArgumentException("independent guardian lifecycle keys");
  this.root=root;this.game=game;this.scope=scope;this.runtime=runtime;this.survey=survey.clone();this.spawn=spawn.clone();this.terminal=terminal.clone();this.completion=completion.clone();this.permit=permit.clone();this.due=due;rootKey=attrs(root).fileKey();if(!current())throw new IllegalArgumentException("private guardian source directory");
 }
 boolean matches(Thread thread,CorrectedOriginScope sc,String rt,String surveyPin,String spawnPin,String terminalPin,String completionPin,String permitPin,String duePin){try{return !closed&&thread==game&&scope.equals(sc)&&runtime.equals(rt)&&ModeCaptureSpawnProof.serial(survey).equals(surveyPin)&&ModeCaptureSpawnProof.serial(spawn).equals(spawnPin)&&ModeCaptureSpawnProof.serial(terminal).equals(terminalPin)&&ModeCaptureSpawnProof.serial(completion).equals(completionPin)&&ModeCaptureSpawnProof.serial(permit).equals(permitPin)&&ModeCaptureSpawnProof.serial(due.getEncoded()).equals(duePin);}catch(Exception denied){return false;}}
 private static PosixFileAttributes attrs(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
 private boolean current()throws Exception{var a=attrs(root);return rootKey!=null&&rootKey.equals(a.fileKey())&&a.isDirectory()&&a.permissions().equals(PosixFilePermissions.fromString("rwx------"))&&root.equals(root.toRealPath());}
 private static String key(String prefix,String id)throws Exception{return ModeCaptureSpawnProof.serial((prefix+id).getBytes(StandardCharsets.US_ASCII));}
 private static byte[] wire(JsonElement x){return CorrectedCaptureBallFingerprint.canonical(x).getBytes(StandardCharsets.US_ASCII);}
 private byte[] signer(String domain){return switch(domain){case CorrectedGuardianSurveyHost.DOMAIN->survey;case PREPARED,BOUND->spawn;case TERMINAL->terminal;case EGG,RETURN->completion;default->null;};}
 private Pending retain(byte[] raw,String tag){
  try{
   if(closed||raw==null||raw.length<1||raw.length>262144||tag==null||!tag.matches("[a-f0-9]{64}"))return null;
   var j=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(j.size()!=2||!Arrays.equals(raw,wire(j)))return null;String domain=j.get(0).getAsString();byte[] k=signer(domain);if(k==null||!java.security.MessageDigest.isEqual(tag.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(k,raw).getBytes(StandardCharsets.US_ASCII)))return null;
   var b=j.get(1).getAsJsonObject();String run=b.get("run").getAsString();if(!run.matches("[a-f0-9]{32}")||!b.getAsJsonObject("scope").equals(new Gson().toJsonTree(scope.fields())))return null;
   String id=ModeCaptureSpawnProof.serial(raw);var old=pending.get(id);if(old!=null)return Arrays.equals(old.raw,raw)&&old.tag.equals(tag)?old:null;if(pending.size()>=2048)return null;var p=new Pending(domain,id,run,raw,tag);old=pending.putIfAbsent(id,p);return old==null?p:Arrays.equals(old.raw,raw)&&old.tag.equals(tag)?old:null;
  }catch(Exception|LinkageError denied){return null;}
 }
 boolean publish(byte[] raw,String tag){if(Thread.currentThread()==game)return false;var p=retain(raw,tag);if(p==null)return false;try{if(p.ack==null)p.ack=exchange(p);return p.ack!=null;}catch(Exception|LinkageError denied){return false;}}
 boolean prepared(GuardianSelectedSpawnHost.Prepared p){if(Thread.currentThread()!=game||p==null)return false;var w=GuardianSelectedSpawnHost.preparedWire(p,spawn);var v=w==null?null:retain(w.raw(),w.mac());if(v==null)return false;submit(v);return true;}
 boolean bound(GuardianSelectedSpawnHost.Bound b){if(Thread.currentThread()!=game||b==null)return false;var w=GuardianSelectedSpawnHost.boundWire(b,spawn);var v=w==null?null:retain(w.raw(),w.mac());if(v==null)return false;submit(v);return true;}
 private void submit(Pending p){if(closed||p.ack!=null||!p.queued.compareAndSet(false,true))return;p.attempts++;try{io.execute(()->{try{if(!closed)p.ack=exchange(p);}catch(Exception|LinkageError denied){}finally{p.queued.set(false);}});}catch(RejectedExecutionException denied){p.queued.set(false);}}
 void pump(){if(Thread.currentThread()!=game||closed)return;int n=0;for(var p:pending.values().stream().filter(v->v.ack==null&&!v.queued.get()).sorted(Comparator.comparingLong((Pending v)->v.attempts).thenComparing(v->v.id)).toList())if(n++<9)submit(p);}
 // Only a complete, current worker-signed roster can certify absence.
 void pumpRoom(UUID boot){if(Thread.currentThread()!=game||closed||boot==null||!roomQueued.compareAndSet(false,true))return;
  String b=FiftyRegionalAdmission.hex(boot);try{io.execute(()->{try{if(!closed)readRoom(b);}catch(Exception|LinkageError denied){roomFrame=null;}finally{roomQueued.set(false);}});}catch(RejectedExecutionException denied){roomQueued.set(false);}}
 private void readRoom(String boot)throws Exception{
  if(!current())throw new IllegalStateException("private room root");
  String prefix="guardian-room-control-"+boot+"-";Path latest=null;String name="";
  try(var files=Files.newDirectoryStream(root,prefix+"*.receipt")){for(Path p:files){String n=p.getFileName().toString();if(n.matches(prefix+"[0-9]{20}\\.receipt")&&n.compareTo(name)>0){name=n;latest=p;}}}
  if(latest==null){roomFrame=null;return;}var a=attrs(latest);
  if(!a.isRegularFile()||!a.owner().equals(attrs(root).owner())||!a.permissions().equals(PosixFilePermissions.fromString("rw-------"))||a.size()<1||a.size()>65536||!Integer.valueOf(1).equals(Files.getAttribute(latest,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))throw new IllegalStateException("unsafe room frame");
  byte[] bytes;try(var reader=Files.newByteChannel(latest,Set.of(StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS))){var buf=java.nio.ByteBuffer.allocate((int)a.size()+1);while(buf.hasRemaining()&&reader.read(buf)!=-1){}if(buf.position()!=a.size())throw new IllegalStateException("changed room frame");bytes=Arrays.copyOf(buf.array(),buf.position());}
  var after=attrs(latest);if(!Objects.equals(a.fileKey(),after.fileKey())||a.size()!=after.size()||!a.lastModifiedTime().equals(after.lastModifiedTime())||!current())throw new IllegalStateException("changed room frame");
  var wrap=JsonParser.parseString(new String(bytes,StandardCharsets.US_ASCII)).getAsJsonObject();if(!wrap.keySet().equals(Set.of("raw","tag"))||!Arrays.equals(bytes,wire(wrap)))throw new IllegalStateException("room envelope");
  byte[] raw=HexFormat.of().parseHex(wrap.get("raw").getAsString()),tag=HexFormat.of().parseHex(wrap.get("tag").getAsString());if(!ModeCaptureSpawnProof.authentic(due,raw,tag))throw new IllegalStateException("room signature");
  var j=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(j.size()!=2||!ROOM.equals(j.get(0).getAsString())||!Arrays.equals(raw,wire(j)))throw new IllegalStateException("room domain");
  var v=j.get(1).getAsJsonObject();if(!v.keySet().equals(Set.of("scope","runtimeSha","boot","observed","expires","rows"))||!v.getAsJsonObject("scope").equals(new Gson().toJsonTree(scope.fields()))||!runtime.equals(v.get("runtimeSha").getAsString())||!boot.equals(v.get("boot").getAsString()))throw new IllegalStateException("room scope");
  long seen=v.get("observed").getAsLong(),expires=v.get("expires").getAsLong();if(seen<0||expires<=seen||expires-seen>12||!name.equals(prefix+String.format(Locale.ROOT,"%020d",seen)+".receipt"))throw new IllegalStateException("room window");
  var rows=v.getAsJsonArray("rows");if(rows.size()>128)throw new IllegalStateException("room roster bound");var map=new HashMap<String,Seat>();var sessions=new HashSet<String>();for(var item:rows){var r=item.getAsJsonArray();if(r.size()!=4)throw new IllegalStateException("room seat");String actor=r.get(0).getAsString(),session=r.get(1).getAsString(),run=r.get(2).getAsString(),state=r.get(3).getAsString();if(!actor.matches("[a-f0-9]{32}")||!session.matches("[a-f0-9]{32}")||!run.matches("[a-f0-9]{32}")||!Set.of("survey","admitted","prepared","inserting","bound","started","terminal").contains(state)||!sessions.add(session)||map.put(actor,new Seat(session,run,state))!=null)throw new IllegalStateException("duplicate room seat");}
  if(roomBoot!=null&&!roomBoot.equals(boot))throw new IllegalStateException("changed room boot");if(seen<roomFrontier)throw new IllegalStateException("rolled room frame");roomBoot=boot;roomFrontier=seen;roomFrame=new Frame(boot,seen,expires,Map.copyOf(map));
 }
 record RoomSeat(boolean known,boolean absent,String run,boolean started){}
 RoomSeat roomSeat(UUID boot,UUID actor,UUID session,long now){
  var f=roomFrame;if(Thread.currentThread()!=game||closed||boot==null||actor==null||session==null||f==null||!FiftyRegionalAdmission.hex(boot).equals(f.boot())||now<f.observed()||now>=f.expires())return new RoomSeat(false,false,null,false);
  String id=FiftyRegionalAdmission.hex(actor),sid=FiftyRegionalAdmission.hex(session);var seat=f.seats().get(id);
  if(seat!=null){return new RoomSeat(true,false,seat.run(),seat.session().equals(sid)&&seat.state().equals("started"));}
  for(var existing:f.seats().values())if(existing.session().equals(sid))return new RoomSeat(false,false,null,false);
  // Survey may be queued before the current durable snapshot. Hold until
  // processed and reflected; expired/consumed claims never bypass a live seat.
  for(var q:pending.values())if(q.domain.equals(CorrectedGuardianSurveyHost.DOMAIN)&&!q.consumed){try{var b=JsonParser.parseString(new String(q.raw,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();for(var r:b.getAsJsonArray("roster")){var o=r.getAsJsonObject();if(id.equals(o.get("actor").getAsString())||sid.equals(o.get("session").getAsString()))if(q.ack!=null||now<b.get("expires").getAsLong()||f.observed()<b.get("expires").getAsLong())return new RoomSeat(false,false,null,false);}}catch(Exception denied){return new RoomSeat(false,false,null,false);}}
  return new RoomSeat(true,true,null,false);
 }
 boolean terminalSeat(UUID boot,UUID actor,UUID session,String run,long now){
  var f=roomFrame;if(Thread.currentThread()!=game||closed||boot==null||actor==null||session==null||run==null||f==null||!FiftyRegionalAdmission.hex(boot).equals(f.boot())||now<f.observed()||now>=f.expires())return false;
  var original=f.seats().get(FiftyRegionalAdmission.hex(actor));return original!=null&&original.session().equals(FiftyRegionalAdmission.hex(session))&&original.run().equals(run)&&original.state().equals("terminal");
 }
 private Ack exchange(Pending p)throws Exception{
  if(Thread.currentThread()==game||closed||!current())return null;
  byte[] h=(FILE+"\n"+runtime+"\n"+p.domain+"\n"+p.tag+"\n"+p.raw.length+"\n").getBytes(StandardCharsets.US_ASCII);byte[] data=Arrays.copyOf(h,h.length+p.raw.length);System.arraycopy(p.raw,0,data,h.length,p.raw.length);
  RenewableNativeReceiptSpool.publishCorrectedGuardianExact(root,key("origins-guardian-lifecycle/",p.id),data);
  Path dst=root.resolve(key("origins-guardian-lifecycle-ack/",p.id)+".receipt");if(!Files.exists(dst,LinkOption.NOFOLLOW_LINKS)||!current())return null;var a=attrs(dst);
  if(!a.isRegularFile()||!a.owner().equals(attrs(root).owner())||!a.permissions().equals(PosixFilePermissions.fromString("rw-------"))||a.size()<1||a.size()>8192||!Integer.valueOf(1).equals(Files.getAttribute(dst,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  byte[] bytes;try(var reader=Files.newByteChannel(dst,Set.of(StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS))){var buf=java.nio.ByteBuffer.allocate((int)a.size()+1);while(buf.hasRemaining()&&reader.read(buf)!=-1){}if(buf.position()!=a.size())return null;bytes=Arrays.copyOf(buf.array(),buf.position());}
  var b=attrs(dst);if(!Objects.equals(a.fileKey(),b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime())||!current())return null;
  var wrap=JsonParser.parseString(new String(bytes,StandardCharsets.US_ASCII)).getAsJsonObject();if(!wrap.keySet().equals(Set.of("raw","tag"))||!Arrays.equals(bytes,wire(wrap)))return null;byte[] raw=HexFormat.of().parseHex(wrap.get("raw").getAsString()),tag=HexFormat.of().parseHex(wrap.get("tag").getAsString());if(!ModeCaptureSpawnProof.authentic(due,raw,tag))return null;
  var j=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(j.size()!=2||!ACK.equals(j.get(0).getAsString())||!Arrays.equals(raw,wire(j)))return null;var v=j.get(1).getAsJsonObject();if(!v.keySet().equals(Set.of("scope","run","sourceSha","runtimeSha","domain","kind","payload"))||!v.getAsJsonObject("scope").equals(new Gson().toJsonTree(scope.fields()))||!p.run.equals(v.get("run").getAsString())||!p.id.equals(v.get("sourceSha").getAsString())||!runtime.equals(v.get("runtimeSha").getAsString())||!p.domain.equals(v.get("domain").getAsString()))return null;
  String kind=v.get("kind").getAsString();var payload=v.get("payload");if((p.domain.equals(TERMINAL)||p.domain.equals(EGG)||p.domain.equals(RETURN))&&kind.equals("accepted")&&payload.isJsonNull())return new Ack(kind,null,null);
  if(p.domain.equals(CorrectedGuardianSurveyHost.DOMAIN)?!kind.equals("permit"):!(Set.of(PREPARED,BOUND).contains(p.domain)&&kind.equals("due")))return null;
  var x=payload.getAsJsonObject();if(!x.keySet().equals(Set.of("raw","tag")))return null;byte[] content=HexFormat.of().parseHex(x.get("raw").getAsString());String seal=x.get("tag").getAsString();if(content.length<1||content.length>8192||!seal.matches("[a-f0-9]{64}"))return null;
  if(kind.equals("permit")?!GuardianMultiReviewReceipt.mac(permit,content).equals(seal):!ModeCaptureSpawnProof.authentic(due,content,HexFormat.of().parseHex(seal)))return null;return new Ack(kind,content,seal);
 }
 CorrectedPartyDungeonCompositionUnit.Survey next(class_3218 world,long now){
  if(Thread.currentThread()!=game||closed||world==null||world.method_8510()!=now)return null;
  for(var q:pending.values().stream().filter(p->!p.consumed&&p.ack!=null&&p.ack.kind().equals("permit")).sorted(Comparator.comparing(p->p.id)).toList()){
   var ack=q.ack;var p=GuardianSelectedNativeScope.verify(scope.fields(),ack.raw(),ack.tag(),permit,now);if(p==null||!q.run.equals(p.run())){q.consumed=true;continue;}
   var actors=new ArrayList<net.minecraft.class_3222>();boolean exact=true;for(var s:p.seats()){var a=world.method_8503().method_3760().method_14602(s.actor());if(a==null||a.method_37908()!=world||a.method_45163()==null||!s.session().equals(a.method_45163().comp_1085())){exact=false;break;}actors.add(a);}
   if(exact)return new CorrectedPartyDungeonCompositionUnit.Survey(ack.raw(),ack.tag(),actors);
  }
  return null;
 }
 void consumePermit(String run){if(Thread.currentThread()!=game||closed)return;for(var q:pending.values())if(q.run.equals(run)&&q.ack!=null&&q.ack.kind().equals("permit"))q.consumed=true;}
 private CorrectedPartyDungeonCompositionUnit.DueWire due(String domain,GuardianSelectedSpawnHost.Wire w){try{if(Thread.currentThread()!=game||closed||w==null)return null;var p=pending.get(ModeCaptureSpawnProof.serial(w.raw()));return p!=null&&p.domain.equals(domain)&&p.ack!=null&&p.ack.kind().equals("due")?new CorrectedPartyDungeonCompositionUnit.DueWire(p.ack.raw(),p.ack.tag()):null;}catch(Exception denied){return null;}}
 CorrectedPartyDungeonCompositionUnit.DueWire insertion(GuardianSelectedSpawnHost.Prepared p){return p==null?null:due(PREPARED,GuardianSelectedSpawnHost.preparedWire(p,spawn));}
 CorrectedPartyDungeonCompositionUnit.DueWire battle(GuardianSelectedSpawnHost.Bound b){return b==null?null:due(BOUND,GuardianSelectedSpawnHost.boundWire(b,spawn));}
 boolean retained(String domain,String sha){if(Thread.currentThread()!=game||closed)return false;var p=pending.get(sha);return p!=null&&p.domain.equals(domain)&&p.ack!=null&&p.ack.kind().equals("accepted");}
 void forget(String run){if(Thread.currentThread()!=game||run==null)return;pending.entrySet().removeIf(e->e.getValue().run.equals(run));}
 @Override public void close(){if(Thread.currentThread()!=game)throw new IllegalStateException("native thread");closed=true;roomFrame=null;pending.clear();io.shutdown();for(byte[] k:List.of(survey,spawn,terminal,completion,permit))Arrays.fill(k,(byte)0);}
}
