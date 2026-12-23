package origins.equipment;

import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import net.fabricmc.fabric.api.attachment.v1.*;
import origins.nativeproof.*;
import origins.partybond.root.*;
import origins.qa.lifecycle.*;

/** Concrete exact pilot craft custody, intentionally not installed by ordinary factory.
 * Caller must separately provision approved signature equip/death/client visual authority.
 * No current-affinity fallback after owner lock. */
final class CorrectedSignaturePrivateAdmission implements CorrectedSignatureNativeWriter.Host {
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedOwnerCoordinatorCache common;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedEquipmentNativeRead read;private final CorrectedSignatureOfferControl offers;private final CorrectedSignatureVisualControl visual;private final CorrectedCombatBondCompositionUnit combat;private final CorrectedOrdinaryGearMailbox mailbox;private final AttachmentType<Map<String,class_1799>> virtual;private final SecretKey request,payment;private final Thread game;private final Path playerdata;
 private final Map<UUID,Order> orders=new ConcurrentHashMap<>();private final Set<UUID> quarantine=ConcurrentHashMap.newKeySet();private final Map<UUID,CorrectedOrdinaryGearMailbox.Reply> waiting=new HashMap<>();
 private record Order(class_3222 actor,CorrectedSignatureCraftReceipt.Proposal proposal,CorrectedGearReadControl.Frame prior,CorrectedWoodlandRuntimeComposition.Token token,CorrectedSignatureAffinityWitness.RetainedSeat retained,CorrectedSignaturePaymentProof.Signed payment,byte[] reserved,byte[] reservedTag){}
 CorrectedSignaturePrivateAdmission(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOwnerCoordinatorCache c,Full43RuntimeCodeWitness.Witness code,CorrectedEquipmentNativeRead read,CorrectedSignatureOfferControl offers,CorrectedSignatureVisualControl visual,CorrectedCombatBondCompositionUnit combat,CorrectedOrdinaryGearMailbox mailbox,AttachmentType<Map<String,class_1799>> virtual,SecretKey request,SecretKey payment){
  if(s==null||w==null||f==null||c==null||code==null||read==null||offers==null||visual==null||combat==null||mailbox==null||!CorrectedGearNativeWriter.virtualDescriptor(virtual)||!CorrectedGearReadControl.distinct(request,payment)||!s.method_18854()||s.method_3788()!=0||!f.accepts(s,f.scope())||!code.matchesActualClassOrigin(getClass()))throw new IllegalArgumentException("exact actual private pilot source");
  server=s;world=w;fence=f;common=c;this.code=code;this.read=read;this.offers=offers;this.visual=visual;this.combat=combat;this.mailbox=mailbox;this.virtual=virtual;this.request=request;this.payment=payment;game=Thread.currentThread();playerdata=s.method_27050(class_5218.field_24182).toAbsolutePath().normalize();
 }
 private boolean live(class_3218 w,class_3222 p){return Thread.currentThread()==game&&w==world&&p!=null&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,w,p)&&!quarantine.contains(p.method_5667())&&!common.deathHeld(p.method_5667());}
 private Order exact(CorrectedSignatureCraftReceipt.Mark m){if(m==null)return null;var o=orders.get(m.scope().nonce());return o!=null&&o.proposal().mark().equals(m)?o:null;}
 private static boolean same(CorrectedSignatureAffinityWitness a,CorrectedSignatureCraftReceipt.Mark m){var d=m.craft();var r=CorrectedSignaturePilotPolicy.rule(d.recipe());return a!=null&&r!=null&&a.specimen().equals(d.specimen())&&a.nativeProfileSha().equals(d.profileSha())&&a.profileRevision()==d.profileRevision()&&a.level()==d.characterLevel()&&a.family().equals(r.family())&&a.species().equals(r.species())&&a.role().equalsIgnoreCase(r.role());}
 CorrectedSignatureAffinityWitness current(class_3218 w,class_3222 p,CorrectedWoodlandRuntimeComposition.Token token){return live(w,p)&&!fence.frozen(p.method_5667())?combat.currentSignatureAffinity(w,p,server.method_3780(),token):null;}
 boolean observe(class_3218 w,class_3222 p,CorrectedWoodlandRuntimeComposition.Token token){if(!live(w,p))return false;var o=offers.observation(w,p,token);return o!=null&&mailbox.offerSignature(UUID.randomUUID(),"SIG_OFFER",o.raw(),o.tag());}
 CorrectedSignatureCraftIngress.Offer offer(class_3218 w,class_3222 p,CorrectedSignaturePilotPolicy.Rule rule,CorrectedWoodlandRuntimeComposition.Token token){return live(w,p)?offers.offer(w,p,rule,token):null;}
 boolean eligible(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Proposal q,CorrectedWoodlandRuntimeComposition.Token token){return live(w,p)&&q!=null&&offers.request(w,p,q,token)!=null&&same(current(w,p,token),q.mark());}
 Stage33GearCommand.Result enqueue(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Proposal q,CorrectedWoodlandRuntimeComposition.Token token){
  if(!eligible(w,p,q,token)||orders.size()>=50)return Stage33GearCommand.Result.DENIED;if(orders.values().stream().anyMatch(o->o.actor()==p))return Stage33GearCommand.Result.BUSY;var frame=read.rawFrame(w,p);var m=q.mark();var wire=offers.request(w,p,q,token);if(frame==null||wire==null||!m.scope().matches(q.common(),CorrectedSignatureCraftReceipt.LANE,CorrectedSignatureCraftReceipt.planSha(m))||frame.ownerRevision()+1!=m.scope().revision())return Stage33GearCommand.Result.DENIED;
  var o=new Order(p,q,frame,token,null,null,null,null);if(orders.putIfAbsent(m.scope().nonce(),o)!=null)return Stage33GearCommand.Result.BUSY;if(!mailbox.offerSignature(m.scope().nonce(),"SIG_REQUEST",wire.raw(),wire.tag())){orders.remove(m.scope().nonce(),o);return Stage33GearCommand.Result.DENIED;}return Stage33GearCommand.Result.QUEUED;
 }
 private CorrectedSignaturePaymentProof.Signed payment(CorrectedOrdinaryGearMailbox.Reply r,Order o){if(r.admission()==null)return null;var a=new CorrectedSignaturePaymentProof.Signed(r.admission().raw(),r.admission().tag());return CorrectedSignaturePaymentProof.verify(a,o.proposal().mark(),payment,world.method_8510())!=null?a:null;}
 private boolean ack(Order o,String phase){try{var plan=o.proposal().common();var b=CorrectedGearReadControl.canonical(Map.of("nonce",plan.nonce().toString(),"observed",world.method_8510(),"phase",phase,"permit",HexFormat.of().formatHex(o.reserved()),"permitTag",HexFormat.of().formatHex(o.reservedTag())));return mailbox.offerSignature(plan.nonce(),"SIG_"+phase,b,CorrectedGearReadControl.tag(request,"origins/corrected-signature-native-freeze/1",b));}catch(Exception denied){return false;}}
 private boolean sameWire(CorrectedOwnerCoordinatorCache.Wire w,CorrectedOrdinaryGearMailbox.Wire p){return w!=null&&p!=null&&Arrays.equals(w.raw(),p.raw())&&Arrays.equals(w.tag(),p.tag());}
 boolean accept(CorrectedOrdinaryGearMailbox.Reply r,CorrectedEquipmentCompositionUnit unit,CorrectedWoodlandRuntimeComposition.Token token){
  if(Thread.currentThread()!=game||r==null||unit==null||!r.phase().startsWith("SIG_"))return false;
  if("SIG_OFFER".equals(r.phase())){long now=world.method_8510();mailbox.submit(()->offers.install(r.permit().raw(),r.permit().tag(),now));return true;}
  var o=orders.get(r.nonce());if(o==null||o.token()!=token)return false;var p=o.actor();var plan=o.proposal().common();var m=o.proposal().mark();
  if(!live(world,p))return false;
  try{
   if("SIG_REQUEST".equals(r.phase())){
    var retained=common.retainedActive(plan,"RESERVED");var pay=payment(r,o);if(!sameWire(retained,r.permit())||pay==null||o.retained()!=null)return false;var a=current(world,p,token);if(!same(a,m)||!CorrectedSignaturePilotPolicy.affinity(CorrectedSignaturePilotPolicy.rule(m.craft().recipe()),a,world,p))return false;
    var seat=combat.reserveSignatureAffinity(world,p,server.method_3780(),plan,a,token);if(seat==null||!fence.installReserved(r.permit().raw(),r.permit().tag(),p)||!fence.reservedExact(p,plan))return false;
    var next=new Order(p,o.proposal(),o.prior(),token,seat,pay,r.permit().raw(),r.permit().tag());if(!orders.replace(r.nonce(),o,next)||!ack(next,"FROZEN")){quarantine(m);return false;}return true;
   }
   if("SIG_FROZEN".equals(r.phase())){
    var retained=common.retainedActive(plan,"STARTED");var pay=payment(r,o);if(!sameWire(retained,r.permit())||o.retained()==null||pay==null||!Arrays.equals(pay.raw(),o.payment().raw())||!Arrays.equals(pay.tag(),o.payment().tag())||!fence.advanceExact(p,plan,r.permit().raw(),r.permit().tag()))return false;
    var work=unit.dispatchSignature(p,m,token);if(work==null||!mailbox.submit(()->{try{if(!unit.verifyAndCommitSignature(work,token))quarantine(m);}catch(Exception|LinkageError denied){quarantine(m);}})){quarantine(m);return false;}return true;
   }
   String phase="SIG_RECEIPT".equals(r.phase())?"SETTLED":"SIG_UNSTARTED".equals(r.phase())?"EXPIRED":null;if(phase==null)return false;var retained=common.retainedRelease(plan,phase);if(!sameWire(retained,r.permit())||!(o.retained()!=null?fence.releasePlanExact(plan,phase,r.permit().raw(),r.permit().tag()):"EXPIRED".equals(phase)&&!fence.frozen(p.method_5667())&&world.method_8510()>plan.expires()))return false;orders.remove(r.nonce(),o);read.invalidate(p.method_5667());offers.invalidate(p.method_5667());return true;
  }catch(Exception|LinkageError denied){quarantine(m);return false;}
 }
 void pump(CorrectedEquipmentCompositionUnit unit,CorrectedWoodlandRuntimeComposition.Token token){
  if(Thread.currentThread()!=game)return;
  for(var o:orders.values()){var plan=o.proposal().common();var p=o.actor();if(!live(world,p)||world.method_8510()<=plan.expires()||common.active(plan,"STARTED")||!common.ready())continue;var wire=common.retainedActive(plan,"RESERVED");if(wire!=null&& (o.retained()==null&&!fence.frozen(p.method_5667())||o.retained()!=null&&fence.expiredUnstartedExact(p,plan))){var q=new Order(p,o.proposal(),o.prior(),o.token(),o.retained(),o.payment(),wire.raw(),wire.tag());if(orders.replace(plan.nonce(),o,q))ack(q,"UNSTARTED");}}
  for(var e:new ArrayList<>(waiting.entrySet()))if(accept(e.getValue(),unit,token))waiting.remove(e.getKey(),e.getValue());
 }
 void reply(CorrectedOrdinaryGearMailbox.Reply r){if(Thread.currentThread()==game&&r!=null&&r.phase().startsWith("SIG_")&&waiting.size()<128)waiting.put(r.nonce(),r);}
 @Override public boolean exactReviewedSignatureWriter(CorrectedNativeOwnerFence.Scope s,Full43RuntimeCodeWitness.Witness c){return s.equals(fence.scope())&&c==code&&code.matchesActualClassOrigin(getClass())&&common.ready()&&visual.approvedProfile()!=null;}
 @Override public boolean exactRequest(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m,String intent){var o=exact(m);return live(w,p)&&o!=null&&o.actor()==p&&o.retained()!=null&&o.proposal().common().intent().equals(intent)&&common.active(o.proposal().common(),"STARTED");}
 @Override public boolean legacyMetadataAbsent(class_3218 w,class_3222 p){if(!live(w,p))return false;try{return CorrectedGearSavedProjection.legacyAbsent(p.method_5647(new class_2487()).method_10562("fabric:attachments"));}catch(Exception|LinkageError denied){return false;}}
 @Override public boolean priorSettled(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark ordinary,CorrectedSignatureCraftReceipt.Mark signature,CorrectedSignatureCraftReceipt.Mark next){var o=exact(next);if(!live(w,p)||o==null||o.actor()!=p)return false;String prior=ordinary==null?null:CorrectedGearReceipt.planSha(ordinary);long rev=ordinary==null?0:ordinary.scope().revision();if(signature!=null&&signature.scope().revision()>rev){prior=CorrectedSignatureCraftReceipt.planSha(signature);rev=signature.scope().revision();}return rev<next.scope().revision()&&(prior==null?o.prior().rows().isEmpty()&&"none".equals(o.prior().lastGearPlan()):prior.equals(o.prior().lastGearPlan()));}
 @Override public boolean freshVirtualInventory(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m){return priorSettled(w,p,null,null,m)&&((AttachmentTarget)p).getAttached(virtual)==null;}
 @Override public CorrectedSignatureAffinityWitness affinity(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m){return null;}
 @Override public CorrectedSignatureAffinityWitness retainedAffinity(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m,CorrectedNativeOwnerFence.WriteToken claim){var o=exact(m);if(!live(w,p)||o==null||o.actor()!=p||o.retained()==null||claim==null)return null;var a=combat.retainedSignatureAffinity(w,p,server.method_3780(),o.proposal().common(),claim,o.retained(),o.token());return same(a,m)?a:null;}
 @Override public CorrectedSignaturePaymentProof.Signed exactPaidSource(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m){var o=exact(m);return live(w,p)&&o!=null&&o.actor()==p?o.payment():null;}
 @Override public String reviewedSignatureVisualProfile(CorrectedNativeOwnerFence.Scope s){return s.equals(fence.scope())?visual.approvedProfile():null;}
 @Override public Stage33CompleteSignatureVisualFactory.Seat visualSeat(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m){return live(w,p)&&m!=null&&visual.approvedProfile().equals(m.loadedVisualProfile())?visual.seat(w,p):null;}
 @Override public Path playerdata(class_3218 w){return w==world?playerdata:null;}
 @Override public boolean durableStillFrozen(CorrectedSignatureCraftReceipt.Mark m,String intent){var o=exact(m);return o!=null&&o.retained()!=null&&!quarantine.contains(m.scope().owner())&&o.proposal().common().intent().equals(intent)&&common.active(o.proposal().common(),"STARTED");}
 @Override public boolean commitSignature(CorrectedSignatureNativeWriter.Proof p){return p!=null&&Thread.currentThread()!=game&&durableStillFrozen(p.mark(),CorrectedSignatureCraftReceipt.planSha(p.mark()))&&mailbox.awaitSignatureReceipt(p.mark().scope().nonce(),p.payload(),p.tag());}
 @Override public void quarantine(CorrectedSignatureCraftReceipt.Mark m){if(m!=null)quarantine.add(m.scope().owner());}
}
