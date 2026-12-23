package origins.nativeproof;
import java.util.*;
import java.nio.file.Path;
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
  try{byte[] raw=CorrectedOriginWire.canonical(List.of(DOMAIN,Map.of("scope",scope.fields(),"boot",FiftyRegionalAdmission.hex(boot),"owner",FiftyRegionalAdmission.hex(p.method_5667()),"session",FiftyRegionalAdmission.hex(session),"phase",phase,"intent",intent,"nonce",nonce==null?"none":FiftyRegionalAdmission.hex(nonce),"tick",world.method_8510(),"fresh",fresh)));return out.offer(new Envelope(raw,ModeCaptureSpawnProof.mac(key,raw)));}catch(GeneralSecurityException|RuntimeException denied){return false;}
 }
 public boolean clock(){if(!server.method_18854()||!fence.accepts(server,fence.scope()))return false;try{byte[] raw=CorrectedOriginWire.canonical(List.of(CLOCK,Map.of("scope",scope.fields(),"boot",FiftyRegionalAdmission.hex(boot),"tick",world.method_8510())));return out.offer(new Envelope(raw,ModeCaptureSpawnProof.mac(key,raw)));}catch(GeneralSecurityException|RuntimeException denied){return false;}}
 public boolean admission(class_3222 p){return (noLegacy(p)||historical(p))&&emit(p,p.method_45163().comp_1085(),"ADMISSION","0".repeat(64),null,cleanEmpty(p));}
 public boolean planned(CorrectedOriginNativeObserver.Preflight p){
  if(p==null||!noLegacy(p.actor())||p.observed()!=world.method_8510())return false;var m=p.expected();boolean fresh=m.phase().equals("HOME");
  return scope.equals(m.scope())&&m.owner().equals(p.actor().method_5667())&&m.savedTick()-p.observed()==8&&(fresh?fresh(p.actor())&&p.before()==null:Objects.equals(p.before(),((AttachmentTarget)p.actor()).getAttached(origin)))&&emit(p.actor(),m.session(),"PREFLIGHT",m.digest(),null,fresh);
 }
 public boolean paidObserved(CorrectedOriginNativeObserver.Observation o){if(o==null||!noLegacy(o.actor())||o.resume()!=null&&!o.resume().current(server,world,o.actor()))return false;var m=o.after();return "PAID".equals(m.phase())&&scope.equals(m.scope())&&o.before()!=null&&Objects.equals(o.before(),((AttachmentTarget)o.actor()).getAttached(origin))&&((AttachmentTarget)o.actor()).getAttached(starter)!=null&&emit(o.actor(),m.session(),"PREFLIGHT",m.digest(),null,false);}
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
 public synchronized int drain(Path directory)throws Exception{
  if(server.method_18854())return 0;int n=0;Envelope e;while((e=out.peek())!=null){byte[] wire=CorrectedOriginWire.canonical(Map.of("raw",Base64.getEncoder().encodeToString(e.raw),"tag",HexFormat.of().formatHex(e.tag)));RenewableNativeReceiptSpool.publishModeV2Exact(directory,ModeCaptureSpawnProof.serial(wire),wire);out.remove();n++;}return n;
 }
}
