package origins.nativeproof;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;

/** Explicit corrected actual native first-service coordinator. Native actor and
 * previous durable FIELD are opaque, independently signed common owner permits
 * are verified before mutation, actual native worker proof before SETTLED.
 * The reviewed native clock supports independently pre-authorized exact due
 * tick; no blocking worker wait or fabricated future permit and no automatic listener registration. */
public final class CorrectedStarterServiceRuntime implements AutoCloseable{
 public interface Host extends CorrectedStarterServiceWriter.Host{
  boolean submitStarterPreflight(byte[] raw,byte[] tag);
  default CorrectedOriginNativeAck nativeAck(){return null;}
  boolean submitStarterNative(byte[] custodyRaw,byte[] custodyTag,byte[] summaryRaw,byte[] summaryTag);
 }
 private enum Phase{PREFLIGHT,RESERVED,STARTED,WORKER,READBACK,FAILED}
 private static final class Pending{
  final class_3222 actor;final CorrectedOriginNativeSave.DurableProof prior;final CorrectedStarterServiceWriter.Preview pre;Phase phase=Phase.PREFLIGHT;CorrectedOwnerPermit.Plan plan;CorrectedStarterServiceWriter.Ticket ticket;CorrectedStarterServiceWriter.Proof proof;
  Pending(class_3222 actor,CorrectedOriginNativeSave.DurableProof prior,CorrectedStarterServiceWriter.Preview pre){this.actor=actor;this.prior=prior;this.pre=pre;}
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedStarterServiceWriter writer;private final Host host;private final SecretKey common,previewKey,custodyKey,paidKey;private final Map<UUID,Pending> pending=new HashMap<>();private final Map<UUID,CorrectedStarterServiceWriter.Proof> settled=new HashMap<>();private final Set<CorrectedStarterServiceWriter.Ticket> workerTickets=java.util.concurrent.ConcurrentHashMap.newKeySet();private volatile boolean closed;
 private CorrectedStarterServiceRuntime(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedStarterServiceWriter writer,Host h,SecretKey common,SecretKey preview,SecretKey custody,SecretKey paid){server=s;world=w;fence=f;this.writer=writer;host=h;this.common=common;previewKey=preview;custodyKey=custody;paidKey=paid;}
 public static CorrectedStarterServiceRuntime candidate(boolean requested,MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43RuntimeCodeWitness.Witness code,Full43NativeInventory.Witness files,CorrectedNativeOwnerFence fence,Host host,AttachmentType<CorrectedStarterServiceWriter.Mark> type,AttachmentType<CorrectedOriginMarker> origin,SecretKey common,SecretKey preview,SecretKey custody,SecretKey paid)throws Exception{
  if(!requested||host==null||code==null||!code.matchesActualClassOrigin(CorrectedStarterServiceRuntime.class)||!ModeCaptureSpawnProof.distinct(common,preview,custody,paid))return null;
  var writer=CorrectedStarterServiceWriter.candidate(true,s,w,permit,code,files,fence,host,type,origin);return writer==null?null:new CorrectedStarterServiceRuntime(s,w,fence,writer,host,common,preview,custody,paid);
 }
 private boolean main(){return !closed&&server.method_18854();}
 public CorrectedStarterServiceWriter.Preview prepare(class_3222 actor,CorrectedOriginNativeSave.DurableProof prior,UUID nonce)throws GeneralSecurityException{
  if(!main()||actor==null||pending.size()>=50||pending.containsKey(actor.method_5667())||settled.containsKey(actor.method_5667()))return null;var proof=writer.previewSigned(actor,prior,nonce,previewKey);if(proof==null)return null;
  var p=new Pending(actor,prior,proof);pending.put(actor.method_5667(),p);if(!host.submitStarterPreflight(proof.payload(),proof.seal())){p.phase=Phase.FAILED;return null;}return proof;
 }
 public CorrectedStarterServiceWriter.Preview preparePlanned(class_3222 actor,CorrectedOriginNativeSave.DurableProof prior,UUID nonce,long due)throws GeneralSecurityException{
  if(!main()||actor==null||pending.size()>=50||pending.containsKey(actor.method_5667())||settled.containsKey(actor.method_5667()))return null;var proof=writer.previewPlanned(actor,prior,nonce,due,previewKey);if(proof==null)return null;
  var p=new Pending(actor,prior,proof);pending.put(actor.method_5667(),p);if(host.nativeAck()!=null&&!host.nativeAck().plannedStarter(actor,proof)||!host.submitStarterPreflight(proof.payload(),proof.seal())){p.phase=Phase.FAILED;return null;}return proof;
 }
 private boolean matches(Pending p,CorrectedOwnerPermit.Permit q,String phase){
  if(p==null||q==null||!phase.equals(q.phase()))return false;var m=p.pre.marker();var s=m.scope();var plan=q.plan();return p.actor.method_5667().equals(plan.owner())&&m.owner().equals(plan.owner())&&m.session().equals(plan.session())&&m.nonce().equals(plan.nonce())&&s.world().equals(plan.world())&&s.deployment().equals(plan.deployment())&&s.stage().equals(plan.stage())&&s.archive().equals(plan.geometry())&&s.packset().equals(plan.packset())&&"FIELD_USE".equals(plan.lane())&&m.digest().equals(plan.intent())&&p.pre.observed()==plan.observed()&&plan.observed()<=m.tick()&&m.tick()<=plan.expires()&&(p.plan==null||p.plan.equals(plan));
 }
 public boolean reserve(byte[] raw,byte[] tag){
  if(!main())return false;var q=CorrectedOwnerPermit.verify(raw,tag,common);if(q==null)return false;var p=pending.get(q.plan().owner());if(!matches(p,q,"RESERVED")||p.phase!=Phase.PREFLIGHT||world.method_8510()<p.pre.observed()||world.method_8510()>p.pre.marker().tick()||!fence.installReserved(raw,tag,p.actor))return false;
  p.plan=q.plan();p.phase=Phase.RESERVED;return host.nativeAck()==null||host.nativeAck().reserved(p.actor,q.plan());
 }
 public boolean proveUnstarted(byte[] raw,byte[] tag){
  if(!main()||host.nativeAck()==null)return false;var q=CorrectedOwnerPermit.verify(raw,tag,common);if(q==null||!"RESERVED".equals(q.phase())||world.method_8510()<=q.plan().expires())return false;var p=pending.get(q.plan().owner());return matches(p,q,"RESERVED")&&Set.of(Phase.RESERVED,Phase.PREFLIGHT).contains(p.phase)&&host.nativeAck().expiredStarter(p.actor,p.pre,q.plan());
 }
 public boolean expireUnstarted(byte[] raw,byte[] tag){
  if(!main())return false;var q=CorrectedOwnerPermit.verify(raw,tag,common);if(q==null||!"EXPIRED".equals(q.phase())||world.method_8510()<q.tick())return false;var p=pending.get(q.plan().owner());if(!matches(p,q,"EXPIRED")||!Set.of(Phase.RESERVED,Phase.PREFLIGHT).contains(p.phase))return false;
  if(p.phase==Phase.RESERVED){if(!fence.release(raw,tag))return false;}else if(fence.frozen(q.plan().owner()))return false;pending.remove(q.plan().owner());return true;
 }
 public CorrectedStarterServiceWriter.Ticket start(byte[] raw,byte[] tag)throws Exception{
  if(!main())return null;var q=CorrectedOwnerPermit.verify(raw,tag,common);if(q==null)return null;var p=pending.get(q.plan().owner());if(!matches(p,q,"STARTED")||p.phase!=Phase.RESERVED||world.method_8510()!=p.pre.marker().tick()||!fence.advance(raw,tag)||!fence.startedExactUnclaimed(p.actor,p.plan))return null;
  p.phase=Phase.STARTED;try{p.ticket=writer.begin(p.actor,p.prior,p.pre.marker());if(p.ticket==null){p.phase=Phase.FAILED;return null;}workerTickets.add(p.ticket);p.phase=Phase.WORKER;return p.ticket;}catch(Exception|LinkageError e){p.phase=Phase.FAILED;throw e;}
 }
 public CorrectedStarterServiceWriter.Proof verifyWorker(CorrectedStarterServiceWriter.Ticket ticket)throws Exception{
  if(closed||ticket==null||server.method_18854()||!workerTickets.remove(ticket))return null;try{var proof=writer.verifyOffThread(ticket);if(proof==null||!proof.from(ticket)||!host.submitStarterNative(proof.custodyPayload(),proof.custodySeal(custodyKey),proof.payload(),proof.seal(paidKey))){fence.quarantine(ticket.token());return null;}return proof;}catch(Exception|LinkageError e){fence.quarantine(ticket.token());throw e;}
 }
 public boolean readback(CorrectedStarterServiceWriter.Ticket ticket,CorrectedStarterServiceWriter.Proof proof){
  if(!main()||ticket==null||proof==null||!proof.from(ticket)||!fence.stillFrozen(ticket.token()))return false;var p=pending.get(ticket.mark().owner());if(p==null||p.phase!=Phase.WORKER||p.ticket!=ticket||!p.pre.marker().equals(proof.marker()))return false;if(host.nativeAck()!=null&&!host.nativeAck().starterReadback(p.actor,ticket,proof))return false;p.proof=proof;p.phase=Phase.READBACK;return true;
 }
 public boolean settle(byte[] raw,byte[] tag){
  if(!main())return false;var q=CorrectedOwnerPermit.verify(raw,tag,common);if(q==null)return false;var p=pending.get(q.plan().owner());if(!matches(p,q,"SETTLED")||p.phase!=Phase.READBACK||p.proof==null||!p.proof.marker().digest().equals(q.receipt())||!host.independentlySettledService(world,p.actor,p.proof,world.method_8510())||!fence.release(raw,tag))return false;settled.put(q.plan().owner(),p.proof);pending.remove(q.plan().owner());return true;
 }
 public CorrectedPaidStarterProof currentPaid(class_3222 actor)throws GeneralSecurityException{return main()&&actor!=null?writer.currentPaid(actor,settled.get(actor.method_5667()),paidKey):null;}
 public boolean currentPaidExact(class_3222 actor,CorrectedPaidStarterProof proof){return main()&&actor!=null&&writer.currentPaidExact(actor,settled.get(actor.method_5667()),proof,paidKey);}
 public boolean recover(class_3222 actor,CorrectedOriginNativeSave.DurableProof prior,byte[] custodyRaw,byte[] custodyTag,byte[] summaryRaw,byte[] summaryTag){
  if(!main()||actor==null||pending.containsKey(actor.method_5667())||settled.containsKey(actor.method_5667()))return false;var p=writer.recoverPaid(actor,prior,custodyRaw,custodyTag,summaryRaw,summaryTag,custodyKey,paidKey);if(p==null)return false;settled.put(actor.method_5667(),p);return true;
 }
 public CorrectedStarterServiceWriter.ResumeProof resume(class_3222 actor){return main()&&actor!=null?writer.resume(actor,settled.get(actor.method_5667())):null;}
 public void close(){if(!main())throw new IllegalStateException("server thread");closed=true;for(var p:pending.values())if(p.ticket!=null)fence.quarantine(p.ticket.token());pending.clear();settled.clear();workerTickets.clear();}
}
