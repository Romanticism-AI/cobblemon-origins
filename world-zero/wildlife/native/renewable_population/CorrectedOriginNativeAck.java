package origins.nativeproof;
import java.util.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.channels.FileChannel;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicReference;
import java.security.*;
import java.util.concurrent.ArrayBlockingQueue;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentRegistryImpl;
import origins.qa.lifecycle.*;

/** OFF/private native ACK boundary. Only opaque actual preflight, native frozen
 * plan or native worker proof can enqueue; worker alone performs filesystem IO. */
public final class CorrectedOriginNativeAck {
 public static final String DOMAIN="ORIGINS-CORRECTED-ORIGIN-NATIVE-ACK-V1",CLOCK="ORIGINS-CORRECTED-ORIGIN-NATIVE-CLOCK-V1";
 private record Envelope(byte[] raw,byte[] tag){Envelope{raw=raw.clone();tag=tag.clone();}}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;
 private final CorrectedNativeOwnerFence fence;private final UUID boot;private final SecretKey key;
 private final AttachmentType<CorrectedOriginMarker> origin;
 private final AttachmentType<?> legacy,earned;private final AttachmentType<CorrectedStarterServiceWriter.Mark> starter;
 private final ArrayBlockingQueue<Envelope> out=new ArrayBlockingQueue<>(256);
 private final AtomicReference<Envelope> latestClock=new AtomicReference<>();
 private final Map<UUID,Envelope> latestAdmission=new ConcurrentHashMap<>(),publishedAdmission=new HashMap<>();private final Set<UUID> departed=ConcurrentHashMap.newKeySet();
 private Envelope publishedClock;

 public CorrectedOriginNativeAck(MinecraftServer s,class_3218 w,CorrectedOriginScope sc,CorrectedNativeOwnerFence f,UUID boot,SecretKey key,AttachmentType<CorrectedOriginMarker> origin,AttachmentType<?> legacy,AttachmentType<?> earned,AttachmentType<CorrectedStarterServiceWriter.Mark> starter){
  if(s==null||w==null||sc==null||!sc.exact()||f==null||!f.accepts(s,f.scope())||!sc.world().equals(f.scope().world())||!sc.deployment().equals(f.scope().deployment())||!sc.stage().equals(f.scope().stage())||!sc.archive().equals(f.scope().geometry())||!sc.packset().equals(f.scope().packset())||!FiftyRegionalAdmission.real(boot)||boot.equals(sc.world())||boot.equals(sc.deployment())||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32])||!CorrectedOriginNativeSave.descriptor(origin)||!CorrectedStarterServiceWriter.descriptor(starter)||legacy==null||earned==null||!legacy.identifier().toString().equals("origins:fifty_origin_profile")||!earned.identifier().toString().equals("origins:fifty_hunt_xp_profile")||AttachmentRegistryImpl.get(origin.identifier())!=origin||AttachmentRegistryImpl.get(starter.identifier())!=starter||AttachmentRegistryImpl.get(legacy.identifier())!=legacy||AttachmentRegistryImpl.get(earned.identifier())!=earned)throw new IllegalArgumentException("exact native origin ACK scope");
  server=s;world=w;scope=sc;fence=f;this.boot=boot;this.key=key;this.origin=origin;this.legacy=legacy;this.earned=earned;this.starter=starter;
 }
 UUID boot(){return boot;}
 boolean exact(MinecraftServer s,class_3218 w,CorrectedOriginScope sc,CorrectedNativeOwnerFence f){return s==server&&w==world&&scope.equals(sc)&&f==fence;}
 boolean distinct(SecretKey... keys){for(var k:keys)if(k==null||k.getEncoded()==null||MessageDigest.isEqual(key.getEncoded(),k.getEncoded()))return false;return true;}
 public boolean actor(class_3222 p){return server.method_18854()&&fence.accepts(server,fence.scope())&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,world,p);}
 private boolean noOldOrigin(class_3222 p){return actor(p)&&AttachmentRegistryImpl.get(legacy.identifier())==legacy&&AttachmentRegistryImpl.get(earned.identifier())==earned&&AttachmentRegistryImpl.get(origin.identifier())==origin&&AttachmentRegistryImpl.get(starter.identifier())==starter&&((AttachmentTarget)p).getAttached(legacy)==null;}
 public boolean noLegacy(class_3222 p){return noOldOrigin(p)&&((AttachmentTarget)p).getAttached(earned)==null;}
 boolean historical(class_3222 p){if(!noOldOrigin(p)||((AttachmentTarget)p).getAttached(earned)==null)return false;var m=((AttachmentTarget)p).getAttached(origin);return m!=null&&m.valid()&&scope.equals(m.scope())&&m.owner().equals(p.method_5667())&&"PAID".equals(m.phase());}
  CorrectedOriginMarker loadedRespawn(class_3222 p){if(!(noLegacy(p)||historical(p)))return null;var m=((AttachmentTarget)p).getAttached(origin);return m!=null&&m.valid()&&scope.equals(m.scope())&&m.owner().equals(p.method_5667())?m:null;}
 public boolean cleanEmpty(class_3222 p){return noLegacy(p)&&((AttachmentTarget)p).getAttached(origin)==null&&((AttachmentTarget)p).getAttached(starter)==null;}
 public boolean fresh(class_3222 p){return cleanEmpty(p)&&!fence.frozen(p.method_5667());}
 private boolean emit(class_3222 p,UUID session,String phase,String intent,UUID nonce,boolean fresh){
  if(!(noLegacy(p)||"ADMISSION".equals(phase)&&historical(p))||session==null||!session.equals(p.method_45163().comp_1085())||!FiftyRegionalAdmission.digest(intent)||!Set.of("ADMISSION","PREFLIGHT","RESERVED","READBACK","UNSTARTED").contains(phase))return false;
  try{byte[] raw=CorrectedOriginWire.canonical(List.of(DOMAIN,Map.of("scope",scope.fields(),"boot",FiftyRegionalAdmission.hex(boot),"owner",FiftyRegionalAdmission.hex(p.method_5667()),"session",FiftyRegionalAdmission.hex(session),"phase",phase,"intent",intent,"nonce",nonce==null?"none":FiftyRegionalAdmission.hex(nonce),"tick",world.method_8510(),"fresh",fresh)));var e=new Envelope(raw,ModeCaptureSpawnProof.mac(key,raw));if("ADMISSION".equals(phase)){if(latestAdmission.size()>=50&&!latestAdmission.containsKey(p.method_5667()))return false;departed.remove(p.method_5667());latestAdmission.put(p.method_5667(),e);return true;}return out.offer(e);}catch(GeneralSecurityException|RuntimeException denied){return false;}
 }
 public boolean clock(){if(!server.method_18854()||!fence.accepts(server,fence.scope()))return false;try{byte[] raw=CorrectedOriginWire.canonical(List.of(CLOCK,Map.of("scope",scope.fields(),"boot",FiftyRegionalAdmission.hex(boot),"tick",world.method_8510())));latestClock.set(new Envelope(raw,ModeCaptureSpawnProof.mac(key,raw)));return true;}catch(GeneralSecurityException|RuntimeException denied){return false;}}
 public boolean admission(class_3222 p){return (noLegacy(p)||historical(p))&&emit(p,p.method_45163().comp_1085(),"ADMISSION","0".repeat(64),null,cleanEmpty(p));}
 public void forgetAdmission(UUID actor){if(server.method_18854()&&actor!=null){latestAdmission.remove(actor);if(departed.size()<100)departed.add(actor);}}
 public boolean planned(CorrectedOriginNativeObserver.Preflight p){
  if(p==null||!noLegacy(p.actor())||p.observed()!=world.method_8510())return false;var m=p.expected();boolean fresh=m.phase().equals("HOME");
  return scope.equals(m.scope())&&m.owner().equals(p.actor().method_5667())&&m.savedTick()-p.observed()==8&&(fresh?fresh(p.actor())&&p.before()==null:Objects.equals(p.before(),((AttachmentTarget)p.actor()).getAttached(origin)))&&emit(p.actor(),m.session(),"PREFLIGHT",m.digest(),null,fresh);
 }
 public boolean paidObserved(CorrectedOriginNativeObserver.Observation o){if(o==null||!noLegacy(o.actor())||o.resume()!=null&&!o.resume().current(server,world,o.actor()))return false;var m=o.after();return "PAID".equals(m.phase())&&scope.equals(m.scope())&&o.before()!=null&&Objects.equals(o.before(),((AttachmentTarget)o.actor()).getAttached(origin))&&((AttachmentTarget)o.actor()).getAttached(starter)!=null&&emit(o.actor(),m.session(),"PREFLIGHT",m.digest(),null,false);}
 public boolean plannedGuardian(CorrectedGuardianClassObserver.Planned p,CorrectedOriginMarker m){return p!=null&&m!=null&&p.originalCurrent()&&p.observed()==world.method_8510()&&m.role()==6&&"CLASS".equals(m.phase())&&scope.equals(m.scope())&&m.owner().equals(p.actor().method_5667())&&m.savedTick()==p.due()&&m.proof().equals(p.digest())&&emit(p.actor(),m.session(),"PREFLIGHT",m.digest(),null,false);}
 boolean expiredGuardian(CorrectedGuardianClassObserver.Planned p,CorrectedOriginMarker m,CorrectedOwnerPermit.Plan plan){return p!=null&&m!=null&&plan!=null&&"ORIGIN".equals(plan.lane())&&m.digest().equals(plan.intent())&&p.observed()==plan.observed()&&expired(p.actor(),plan);}
 public boolean plannedStarter(class_3222 p,CorrectedStarterServiceWriter.Preview pre){
  if(pre==null||!noLegacy(p)||pre.observed()!=world.method_8510())return false;var m=pre.marker();var prior=((AttachmentTarget)p).getAttached(origin);
  return scope.equals(m.scope())&&m.owner().equals(p.method_5667())&&prior!=null&&"FIELD".equals(prior.phase())&&prior.digest().equals(m.prior())&&m.tick()>pre.observed()&&emit(p,m.session(),"PREFLIGHT",m.digest(),null,false);
 }
 private boolean exact(class_3222 p,CorrectedOwnerPermit.Plan plan){return noLegacy(p)&&plan!=null&&Set.of("ORIGIN","FIELD_USE").contains(plan.lane())&&scope.world().equals(plan.world())&&scope.deployment().equals(plan.deployment())&&scope.stage().equals(plan.stage())&&scope.archive().equals(plan.geometry())&&scope.packset().equals(plan.packset())&&p.method_5667().equals(plan.owner());}
 public boolean reserved(class_3222 p,CorrectedOwnerPermit.Plan plan){return exact(p,plan)&&fence.reservedExact(p,plan)&&emit(p,plan.session(),"RESERVED",plan.intent(),plan.nonce(),false);}
 boolean expiredOrigin(CorrectedOriginNativeObserver.Preflight pre,CorrectedOwnerPermit.Plan plan){return pre!=null&&plan!=null&&"ORIGIN".equals(plan.lane())&&pre.expected().digest().equals(plan.intent())&&pre.observed()==plan.observed()&&expired(pre.actor(),plan);}
 boolean expiredStarter(class_3222 p,CorrectedStarterServiceWriter.Preview pre,CorrectedOwnerPermit.Plan plan){return pre!=null&&plan!=null&&"FIELD_USE".equals(plan.lane())&&pre.marker().digest().equals(plan.intent())&&pre.marker().nonce().equals(plan.nonce())&&pre.observed()==plan.observed()&&expired(p,plan);}
 private boolean expired(class_3222 p,CorrectedOwnerPermit.Plan plan){return exact(p,plan)&&world.method_8510()>plan.expires()&&(!fence.frozen(p.method_5667())||fence.expiredUnstartedExact(p,plan))&&emit(p,plan.session(),"UNSTARTED",plan.intent(),plan.nonce(),false);}
 private boolean readback(class_3222 p,CorrectedNativeOwnerFence.WriteToken token){if(token==null)return false;var plan=token.plan();return exact(p,plan)&&fence.stillFrozen(token)&&emit(p,plan.session(),"READBACK",plan.intent(),plan.nonce(),false);}
 public boolean originReadback(class_3222 p,CorrectedOriginNativeSave.Ticket ticket,CorrectedOriginNativeSave.DurableProof proof){return ticket!=null&&proof!=null&&proof.from(ticket)&&ticket.marker().equals(proof.marker())&&readback(p,ticket.writeToken());}
 public boolean missedReadback(class_3222 p,CorrectedOriginNativeSave.NoEffectTicket ticket,CorrectedOriginNativeSave.NoEffectProof proof){return ticket!=null&&proof!=null&&proof.from(ticket)&&readback(p,ticket.token());}
 public boolean starterReadback(class_3222 p,CorrectedStarterServiceWriter.Ticket ticket,CorrectedStarterServiceWriter.Proof proof){return ticket!=null&&proof!=null&&proof.from(ticket)&&ticket.mark().equals(proof.marker())&&readback(p,ticket.token());}
 /** Only off-thread; no native world/entity access here. A failed write retains
  * the immutable head for retry, and bounded full queue fails new ACK closed. */
 private static byte[] wire(Envelope e){return CorrectedOriginWire.canonical(Map.of("raw",Base64.getEncoder().encodeToString(e.raw),"tag",HexFormat.of().formatHex(e.tag)));}
 private static PosixFileAttributes attr(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
 private static boolean privateRoot(Path p,PosixFileAttributes a)throws Exception{return p.isAbsolute()&&p.equals(p.toRealPath())&&a.isDirectory()&&a.fileKey()!=null&&a.permissions().equals(PosixFilePermissions.fromString("rwx------"));}
 private static boolean sameRoot(Path p,PosixFileAttributes a)throws Exception{var b=attr(p);return privateRoot(p,b)&&a.fileKey().equals(b.fileKey())&&a.owner().equals(b.owner());}
 private boolean publishLatest(Path root,String name,Envelope e,String domain,UUID owner)throws Exception{
  var d=attr(root);if(!privateRoot(root,d))return false;Path dst=root.resolve(name);byte[] bytes=wire(e);
  if(Files.exists(dst,LinkOption.NOFOLLOW_LINKS)){
   var f=attr(dst);if(!f.isRegularFile()||f.fileKey()==null||!f.owner().equals(d.owner())||!f.permissions().equals(PosixFilePermissions.fromString("rw-------"))||f.size()<1||f.size()>8192||!Integer.valueOf(1).equals(Files.getAttribute(dst,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return false;
   byte[] old;try(var in=Files.newInputStream(dst,LinkOption.NOFOLLOW_LINKS)){old=in.readNBytes((int)f.size()+1);}var after=attr(dst);if(old.length!=f.size()||!f.fileKey().equals(after.fileKey())||f.size()!=after.size()||!f.lastModifiedTime().equals(after.lastModifiedTime())||!sameRoot(root,d))return false;
   var v=com.google.gson.JsonParser.parseString(new String(old,StandardCharsets.US_ASCII)).getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("raw","tag"));byte[] body=Base64.getDecoder().decode(ModeV2DeploymentPermit.str(v,"raw")),seal=HexFormat.of().parseHex(ModeV2DeploymentPermit.str(v,"tag"));if(!ModeCaptureSpawnProof.authentic(key,body,seal)||!Arrays.equals(old,wire(new Envelope(body,seal))))return false;
   var prior=com.google.gson.JsonParser.parseString(new String(body,StandardCharsets.US_ASCII)).getAsJsonArray();var now=com.google.gson.JsonParser.parseString(new String(e.raw,StandardCharsets.US_ASCII)).getAsJsonArray();
   if(prior.size()!=2||now.size()!=2||!domain.equals(prior.get(0).getAsString())||!domain.equals(now.get(0).getAsString()))return false;var b=prior.get(1).getAsJsonObject();var c=now.get(1).getAsJsonObject();
   if(!FiftyRegionalAdmission.hex(boot).equals(ModeV2DeploymentPermit.str(b,"boot"))||!b.get("scope").equals(c.get("scope"))||owner!=null&&(!FiftyRegionalAdmission.hex(owner).equals(ModeV2DeploymentPermit.str(b,"owner"))||!"ADMISSION".equals(ModeV2DeploymentPermit.str(b,"phase"))))return false;
   long a=ModeV2DeploymentPermit.num(b,"tick"),n=ModeV2DeploymentPermit.num(c,"tick");if(a>n||a==n&&!Arrays.equals(old,bytes))return false;if(a==n)return true;
  }
  Path temp=Files.createTempFile(root,".origin-latest-", ".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
  try{try(var channel=FileChannel.open(temp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){var b=ByteBuffer.wrap(bytes);while(b.hasRemaining())channel.write(b);channel.force(true);}if(!sameRoot(root,d))return false;Files.move(temp,dst,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);try(var parent=FileChannel.open(root,StandardOpenOption.READ)){parent.force(true);}return sameRoot(root,d);}finally{Files.deleteIfExists(temp);}
 }
 private boolean clearDeparted(Path root,UUID owner)throws Exception{
  if(latestAdmission.containsKey(owner))return true;var d=attr(root);if(!privateRoot(root,d))return false;Path p=root.resolve(owner+".admission");if(!Files.exists(p,LinkOption.NOFOLLOW_LINKS))return true;var f=attr(p);
  if(!f.isRegularFile()||f.fileKey()==null||!f.owner().equals(d.owner())||!f.permissions().equals(PosixFilePermissions.fromString("rw-------"))||f.size()<1||f.size()>8192||!Integer.valueOf(1).equals(Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return false;
  byte[] bytes;try(var in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){bytes=in.readNBytes((int)f.size()+1);}var a=attr(p);if(bytes.length!=f.size()||!f.fileKey().equals(a.fileKey())||f.size()!=a.size()||!f.lastModifiedTime().equals(a.lastModifiedTime())||!sameRoot(root,d))return false;
  var v=com.google.gson.JsonParser.parseString(new String(bytes,StandardCharsets.US_ASCII)).getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("raw","tag"));byte[] body=Base64.getDecoder().decode(ModeV2DeploymentPermit.str(v,"raw")),seal=HexFormat.of().parseHex(ModeV2DeploymentPermit.str(v,"tag"));if(!ModeCaptureSpawnProof.authentic(key,body,seal)||!Arrays.equals(bytes,wire(new Envelope(body,seal))))return false;
  var row=com.google.gson.JsonParser.parseString(new String(body,StandardCharsets.US_ASCII)).getAsJsonArray();if(row.size()!=2||!DOMAIN.equals(row.get(0).getAsString()))return false;var b=row.get(1).getAsJsonObject();if(!"ADMISSION".equals(ModeV2DeploymentPermit.str(b,"phase"))||!FiftyRegionalAdmission.hex(boot).equals(ModeV2DeploymentPermit.str(b,"boot"))||!FiftyRegionalAdmission.hex(owner).equals(ModeV2DeploymentPermit.str(b,"owner"))||latestAdmission.containsKey(owner)||!sameRoot(root,d)||!f.fileKey().equals(attr(p).fileKey()))return false;
  Files.delete(p);try(var parent=FileChannel.open(root,StandardOpenOption.READ)){parent.force(true);}return sameRoot(root,d);
 }
 public synchronized int drain(Path directory)throws Exception{
  if(server.method_18854())return 0;int n=0;var clock=latestClock.get();if(clock!=null&&clock!=publishedClock&&publishLatest(directory,"current.clock",clock,CLOCK,null)){publishedClock=clock;n++;}
  for(var entry:latestAdmission.entrySet()){var owner=entry.getKey();var e=entry.getValue();if(publishedAdmission.get(owner)!=e&&publishLatest(directory,owner+".admission",e,DOMAIN,owner)){publishedAdmission.put(owner,e);n++;}}
  for(UUID owner:List.copyOf(departed))if(clearDeparted(directory,owner)){departed.remove(owner);publishedAdmission.remove(owner);}
  publishedAdmission.keySet().retainAll(latestAdmission.keySet());
  Envelope e;while((e=out.peek())!=null){byte[] bytes=wire(e);RenewableNativeReceiptSpool.publishModeV2Exact(directory,ModeCaptureSpawnProof.serial(bytes),bytes);out.remove();n++;}return n;
 }
}
