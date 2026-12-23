package origins.equipment;

import java.util.*;
import java.nio.file.Path;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import origins.partybond.root.CorrectedSignatureAffinityWitness;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;

/** Actual typed corrected ordinary EQUIPMENT unit. No implicit signature issuance, optional
 * visual mount or death retention policy. No registration/writer until the exact active token. */
public final class CorrectedEquipmentCompositionUnit implements CorrectedWoodlandRuntimeComposition.Unit{
 public interface Admission extends CorrectedGearNativeWriter.Host,CorrectedEquipmentInteractionGate.Host,CorrectedPhysicalGearCustodyGate.Host,CorrectedGearCombatView.Authority{
  boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,String adapter);
  /** Independent exact common settled head for native actor in this authenticated session. */
  long settledOwnerRevision(class_3218 w,class_3222 actor);
  default CorrectedGearReconnectProjection.Actual cachedPrimary(class_3218 w,class_3222 p){return null;}
  default void invalidatePrimary(class_3218 w,class_3222 p){}
  CorrectedGearReconnectProjection.Signed reconnectProof(class_3218 w,class_3222 actor,CorrectedGearReconnectProjection.Actual actual,long revision,long observed);
  /** Fresh account: independent exact absence of corrected titles/bindings, no previous gear operation. */
  boolean independentlyFreshNoGear(class_3218 w,class_3222 actor,long revision,long observed);
  void quarantineReconnect(class_3218 w,class_3222 actor);
  default boolean commandReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope){return false;}
  default boolean craftCommandReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope){return false;}
  default boolean signatureCommandReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope){return false;}
  default boolean exactReviewedSignatureWriter(CorrectedNativeOwnerFence.Scope scope,Full43RuntimeCodeWitness.Witness code){return false;}
  default CorrectedSignatureAffinityWitness currentSignatureAffinity(class_3218 w,class_3222 p){return null;}
  default CorrectedSignatureAffinityWitness retainedSignatureAffinity(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m,CorrectedNativeOwnerFence.WriteToken claim){return null;}
  default Stage33CompleteSignatureVisualFactory.Seat currentSignatureVisual(class_3218 w,class_3222 p){return null;}
  default CorrectedSignatureCraftIngress.Offer signatureOffer(class_3218 w,class_3222 p,CorrectedSignaturePilotPolicy.Rule r){return null;}
  default boolean previewSignaturePaid(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Proposal proposal){return false;}
  default Stage33GearCommand.Result enqueueSignature(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Proposal proposal){return Stage33GearCommand.Result.DENIED;}
  default boolean exactSignatureRequest(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m,String intent){return false;}
  default boolean priorSignatureSettled(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark ordinary,CorrectedSignatureCraftReceipt.Mark signature,CorrectedSignatureCraftReceipt.Mark next){return false;}
  default boolean freshSignatureVirtual(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m){return false;}
  default CorrectedSignaturePaymentProof.Signed exactSignaturePaidSource(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m){return null;}
  default boolean durableSignatureFrozen(CorrectedSignatureCraftReceipt.Mark m,String intent){return false;}
  default boolean commitSignature(CorrectedSignatureNativeWriter.Proof proof){return false;}
  default void quarantineSignature(CorrectedSignatureCraftReceipt.Mark m){}
  default CorrectedEquippedSignatureView.Signed signatureBinding(class_3218 w,class_3222 p,Stage33GearSlotProjection.Slot slot,Stage33GearSlotProjection.Identity id,String fingerprint,CorrectedSignatureAffinityWitness affinity,long observed){return null;}
  default boolean exactReviewedDeathRetention(MinecraftServer s,CorrectedNativeOwnerFence.Scope scope,Full43RuntimeCodeWitness.Witness code){return false;}
  default boolean ownerDeathHeld(UUID owner){return true;}
  default long deathOwnerRevision(class_3218 w,class_3222 p){return -1;}
  default boolean enqueueDeathPrior(CorrectedGearDeathRetention.DeathStartWork work){return false;}
  default boolean beginNativeDeathHold(class_3218 w,class_3222 p,CorrectedGearReconnectProjection.Actual prior,CorrectedGearDeathProjection.Plan plan,UUID nonce,CorrectedGearDeathRetention.Proof start){return false;}
  default boolean nativeDeathHold(UUID nonce,class_3222 old,long revision){return false;}
  default boolean durableDeathHold(UUID nonce,UUID owner,UUID session,long revision){return false;}
  default void quarantineDeath(UUID owner,UUID nonce){}
  default void enqueueDeathReadback(CorrectedGearDeathRetention.Work work){}
  default boolean commitDeath(CorrectedGearDeathRetention.Proof proof){return false;}
  default String currentGearCraftHomeRealm(class_3218 w,class_3222 p){return null;}
  default CorrectedGearCraftIngress.Offer previewGearCraftOffer(class_3218 w,class_3222 p,Stage33BasicCraftProjection.Recipe recipe,int minimumGrade){return null;}
  default boolean independentCurrentRankFrame(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){return false;}
  default CorrectedGearAdmissionProof.Signed previewGearCraftRank(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark mark){return null;}
  default CorrectedGearAdmissionProof.Signed previewGearCraftVisual(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark mark){return null;}
  default Stage33GearCommand.Result enqueueExactCraft(class_3218 w,class_3222 p,CorrectedGearPlanProjection.Proposal proposal,CorrectedGearFrameDebit.Detail materials){return Stage33GearCommand.Result.DENIED;}
  default boolean directAuthenticatedGearCommand(class_2168 source,class_3222 actor){return false;}
  default Stage33GearSlotProjection.Authority planningTitles(class_3218 w,class_3222 actor){return null;}
  default CorrectedGearScope nextMoveScope(class_3218 w,class_3222 actor,Stage33GearSlotProjection.Slot slot,int bag,boolean equip){return null;}
  default Stage33GearCommand.Result enqueueExactMove(class_3218 w,class_3222 actor,CorrectedGearPlanProjection.Proposal proposal){return Stage33GearCommand.Result.DENIED;}
  /** Immutable native-verified plain request wire for the actual worker broker. */
  default Stage33GearCommand.Result enqueueSignedOrdinaryMove(class_3218 w,class_3222 actor,CorrectedGearPlanProjection.Proposal proposal,OrdinaryRequest wire){return Stage33GearCommand.Result.DENIED;}
  default Stage33GearCommand.Result enqueueSignedOrdinaryCraft(class_3218 w,class_3222 actor,CorrectedGearPlanProjection.Proposal proposal,CorrectedGearFrameDebit.Detail materials,OrdinaryRequest wire){return Stage33GearCommand.Result.DENIED;}
  void joined(MinecraftServer s,class_3222 actor,CorrectedEquipmentCompositionUnit unit,CorrectedWoodlandRuntimeComposition.Token exact);
  void left(MinecraftServer s,class_3222 actor,CorrectedEquipmentCompositionUnit unit,CorrectedWoodlandRuntimeComposition.Token exact);
  void pump(MinecraftServer s,CorrectedEquipmentCompositionUnit unit,CorrectedWoodlandRuntimeComposition.Token exact);
 }
 private record PreparedProof(String adapter,String catalog,String rolePolicy){}
 private record Ready(class_3222 actor,Object session,Object handler){}
 private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final String adapter;private final Admission adm;
 private final AttachmentType<Map<String,class_1799>> virtual;private final AttachmentType<CorrectedGearReceipt.Mark> receipt;private final AttachmentType<CorrectedSignatureCraftReceipt.Mark> signatureReceipt;
 private final Stage33BasicCraftProjection.Index recipes;private final Stage33BasicNativeGear.Index gear;private final CorrectedGearRolePolicy roles;
 private final SecretKey quality,receiptKey,rankKey,titleKey,visualKey,physicalKey,reconnectKey,roleKey,deathKey,signaturePaymentKey,signatureReceiptKey,signatureBindingKey;
 private boolean ordinaryOnly;private CorrectedEquipmentNativeRead concreteRead;private SecretKey ordinaryRequestKey;private MinecraftServer server;private class_3218 world;private CorrectedNativeOwnerFence.Scope scope;private CorrectedNativeOwnerFence fence;private CorrectedWoodlandRuntimeComposition.Token token;private CorrectedWoodlandRuntimeComposition.Prepared prepared;
 private com.mojang.brigadier.tree.CommandNode<class_2168> commandNode,craftNode,recipesNode,signatureNode;private CorrectedGearNativeWriter writer;private CorrectedGearCombatView combat;private CorrectedEquipmentInteractionGate carriers;private CorrectedPhysicalGearCustodyGate physical;private CorrectedGearDeathRetention death;private CorrectedSignatureNativeWriter signatureWriter;private CorrectedEquippedSignatureView signatureCombat;
 private final Map<UUID,Pending> ordinaryPending=new HashMap<>();private record Pending(class_3222 actor,CorrectedGearPlanProjection.Proposal proposal,OrdinaryRequest wire,byte[] reserve,byte[] seal,CorrectedGearAdmissionProof.Signed admission,boolean bound){}
 private final Map<UUID,Ready> actors=new HashMap<>();private final Map<UUID,Long> checked=new HashMap<>();private volatile boolean retired;
 CorrectedEquipmentCompositionUnit(Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,String adapter,Admission adm,AttachmentType<Map<String,class_1799>> virtual,AttachmentType<CorrectedGearReceipt.Mark> receipt,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,CorrectedGearRolePolicy roles,SecretKey quality,SecretKey receiptKey,SecretKey rankKey,SecretKey titleKey,SecretKey visualKey,SecretKey physicalKey,SecretKey reconnectKey,SecretKey roleKey){this(permit,files,code,adapter,adm,virtual,receipt,recipes,gear,roles,quality,receiptKey,rankKey,titleKey,visualKey,physicalKey,reconnectKey,roleKey,null);}
 CorrectedEquipmentCompositionUnit(Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,String adapter,Admission adm,AttachmentType<Map<String,class_1799>> virtual,AttachmentType<CorrectedGearReceipt.Mark> receipt,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,CorrectedGearRolePolicy roles,SecretKey quality,SecretKey receiptKey,SecretKey rankKey,SecretKey titleKey,SecretKey visualKey,SecretKey physicalKey,SecretKey reconnectKey,SecretKey roleKey,SecretKey deathKey){this(permit,files,code,adapter,adm,virtual,receipt,recipes,gear,roles,quality,receiptKey,rankKey,titleKey,visualKey,physicalKey,reconnectKey,roleKey,deathKey,null,null,null,null);}
 CorrectedEquipmentCompositionUnit(Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,String adapter,Admission adm,AttachmentType<Map<String,class_1799>> virtual,AttachmentType<CorrectedGearReceipt.Mark> receipt,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,CorrectedGearRolePolicy roles,SecretKey quality,SecretKey receiptKey,SecretKey rankKey,SecretKey titleKey,SecretKey visualKey,SecretKey physicalKey,SecretKey reconnectKey,SecretKey roleKey,SecretKey deathKey,AttachmentType<CorrectedSignatureCraftReceipt.Mark> signatureReceipt,SecretKey signaturePaymentKey,SecretKey signatureReceiptKey,SecretKey signatureBindingKey){this.signatureReceipt=signatureReceipt;this.signaturePaymentKey=signaturePaymentKey;this.signatureReceiptKey=signatureReceiptKey;this.signatureBindingKey=signatureBindingKey;this.deathKey=deathKey;this.permit=permit;this.files=files;this.code=code;this.adapter=adapter;this.adm=adm;this.virtual=virtual;this.receipt=receipt;this.recipes=recipes;this.gear=gear;this.roles=roles;this.quality=quality;this.receiptKey=receiptKey;this.rankKey=rankKey;this.titleKey=titleKey;this.visualKey=visualKey;this.physicalKey=physicalKey;this.reconnectKey=reconnectKey;this.roleKey=roleKey;}
 boolean ordinaryOnlyMode(){if(prepared!=null||retired)return false;ordinaryOnly=true;return true;}
 /** Exact actual unified profile and independently signed native custody reader. Bind once before prepare. */
 public boolean bindConcreteRead(CorrectedEquipmentNativeRead read){if(retired||prepared!=null||concreteRead!=null||read==null||!read.matchesKeys(quality,physicalKey,roleKey,receiptKey,rankKey,titleKey,visualKey,reconnectKey,deathKey,signaturePaymentKey,signatureReceiptKey,signatureBindingKey))return false;concreteRead=read;return true;}
 public record OrdinaryRequest(byte[] raw,byte[] tag){public OrdinaryRequest{raw=raw.clone();tag=tag.clone();}@Override public byte[] raw(){return raw.clone();}@Override public byte[] tag(){return tag.clone();}}
 public boolean bindOrdinaryRequestKey(SecretKey key,String independentReviewFingerprint){if(retired||prepared!=null||ordinaryRequestKey!=null||concreteRead==null||!CorrectedGearAdmissionProof.key(key)||!CorrectedGearCombatView.sha(key.getEncoded()).equals(independentReviewFingerprint)||!concreteRead.matchesKeys(quality,physicalKey,roleKey,key))return false;for(var prior:Arrays.asList(quality,receiptKey,rankKey,titleKey,visualKey,physicalKey,reconnectKey,roleKey,deathKey,signaturePaymentKey,signatureReceiptKey,signatureBindingKey)){if(prior!=null&&!CorrectedGearReadControl.distinct(prior,key))return false;}ordinaryRequestKey=key;return true;}
 private OrdinaryRequest signedOrdinaryRequest(class_3222 actor,CorrectedGearPlanProjection.Proposal request){if(!ready(actor)||ordinaryRequestKey==null||request==null||fence.frozen(actor.method_5667()))return null;var m=request.mark();long now=world.method_8510();if(m==null||!CorrectedGearReceipt.valid(m)||!(CorrectedGearReceipt.NONE.equals(m.loadedVisualProfile())||!ordinaryOnly&&CorrectedGearReceipt.MOVE.equals(m.lane())&&m.loadedVisualProfile().equals(adm.reviewedSignatureVisualProfile(scope)))||!m.scope().deployment(scope)||!m.scope().owner().equals(actor.method_5667())||!m.scope().session().equals(actor.method_45163().comp_1085())||m.scope().observed()!=now||m.scope().revision()!=concreteRead.settledRevision(world,actor)+1||!m.scope().matches(request.common(),m.lane(),CorrectedGearReceipt.planSha(m)))return null;try{byte[] raw=CorrectedGearReceipt.canonical(m,null,-1);return new OrdinaryRequest(raw,CorrectedGearReadControl.tag(ordinaryRequestKey,"origins/corrected-ordinary-gear-native-request/1",raw));}catch(Exception|LinkageError denied){return null;}}
 private Stage33GearCommand.Result queuedOrdinary(class_3222 p,CorrectedGearPlanProjection.Proposal proposal,CorrectedGearFrameDebit.Detail materials){if(ordinaryPending.containsKey(p.method_5667()))return Stage33GearCommand.Result.BUSY;var wire=signedOrdinaryRequest(p,proposal);if(wire==null)return Stage33GearCommand.Result.DENIED;var q=new Pending(p,proposal,wire,null,null,null,false);ordinaryPending.put(p.method_5667(),q);var result=materials==null?adm.enqueueSignedOrdinaryMove(world,p,proposal,wire):adm.enqueueSignedOrdinaryCraft(world,p,proposal,materials,wire);if(result!=Stage33GearCommand.Result.QUEUED)ordinaryPending.remove(p.method_5667(),q);return result==null?Stage33GearCommand.Result.DENIED:result;}
 /** Exact actual native RESERVED freeze. Called only from active native pump on game thread. */
 OrdinaryRequest acceptOrdinaryReserved(class_3222 p,byte[] raw,byte[] seal,byte[] admissionRaw,byte[] admissionTag,CorrectedWoodlandRuntimeComposition.Token token){if(!activated(token)||!ready(p)||!server.method_18854()||raw==null||seal==null)return null;var q=ordinaryPending.get(p.method_5667());if(q==null||q.actor()!=p)return null;var plan=q.proposal().common();var proof=new CorrectedGearAdmissionProof.Signed(admissionRaw,admissionTag);if(!validOrdinaryAdmission(q.proposal().mark(),proof))return null;if(q.reserve()==null){if(!exactReservedWire(raw,plan)||!fence.installReserved(raw,seal,p)||!fence.reservedExact(p,plan))return null;q=new Pending(p,q.proposal(),q.wire(),raw.clone(),seal.clone(),proof,true);ordinaryPending.put(p.method_5667(),q);}else if(!Arrays.equals(raw,q.reserve())||!Arrays.equals(seal,q.seal())||!Arrays.equals(proof.raw(),q.admission().raw())||!Arrays.equals(proof.tag(),q.admission().tag())||!fence.reservedExact(p,plan))return null;return ordinaryAck(q,"FROZEN");}
 OrdinaryRequest expiredOrdinaryUnstarted(class_3222 p,byte[] raw,byte[] seal,CorrectedWoodlandRuntimeComposition.Token token){if(!activated(token)||!server.method_18854()||!live(p)||raw==null||seal==null)return null;var q=ordinaryPending.get(p.method_5667());if(q==null||q.actor()!=p||world.method_8510()<=q.proposal().common().expires()||!exactReservedWire(raw,q.proposal().common()))return null;if(q.bound()){if(!Arrays.equals(raw,q.reserve())||!Arrays.equals(seal,q.seal())||!fence.expiredUnstartedExact(p,q.proposal().common()))return null;}else{if(fence.frozen(p.method_5667()))return null;q=new Pending(p,q.proposal(),q.wire(),raw.clone(),seal.clone(),null,false);ordinaryPending.put(p.method_5667(),q);}return ordinaryAck(q,"UNSTARTED");}
 private boolean exactReservedWire(byte[] raw,CorrectedOwnerPermit.Plan p){try{var o=com.google.gson.JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();if(!Arrays.equals(raw,CorrectedGearReadControl.canonical(o))||!o.keySet().equals(Set.of("plan","phase","tick"))||!"RESERVED".equals(o.get("phase").getAsString()))return false;var m=new TreeMap<String,Object>();m.put("schema","origins/corrected-owner-fence/1");m.put("stage",p.stage());m.put("geometry",p.geometry());m.put("packset",p.packset());m.put("world",p.world().toString());m.put("deployment",p.deployment().toString());m.put("owner",p.owner().toString());m.put("session",p.session().toString());m.put("nonce",p.nonce().toString());m.put("lane",p.lane());m.put("revision",p.revision());m.put("observed",p.observed());m.put("expires",p.expires());m.put("intent",p.intent());return Arrays.equals(CorrectedGearReadControl.canonical(o.get("plan")),CorrectedGearReadControl.canonical(m));}catch(Exception|LinkageError denied){return false;}}
 private boolean validOrdinaryAdmission(CorrectedGearReceipt.Mark m,CorrectedGearAdmissionProof.Signed proof){if(m==null||proof==null)return false;boolean craft=CorrectedGearReceipt.CRAFT.equals(m.lane());return CorrectedGearAdmissionProof.verify(proof,m,craft?CorrectedGearAdmissionProof.RANK:CorrectedGearAdmissionProof.TITLE,world.method_8510(),craft?rankKey:titleKey,false,null)!=null;}
 private Pending exactPending(class_3222 p,CorrectedGearReceipt.Mark m){var q=p==null?null:ordinaryPending.get(p.method_5667());return q!=null&&q.actor()==p&&q.proposal().mark().equals(m)&&q.reserve()!=null&&fence.frozen(p.method_5667())&&validOrdinaryAdmission(m,q.admission())?q:null;}
 private OrdinaryRequest ordinaryAck(Pending q,String phase){try{var plan=q.proposal().common();byte[] b=CorrectedGearReadControl.canonical(Map.of("nonce",plan.nonce().toString(),"observed",world.method_8510(),"phase",phase,"permit",HexFormat.of().formatHex(q.reserve()),"permitTag",HexFormat.of().formatHex(q.seal())));return new OrdinaryRequest(b,CorrectedGearReadControl.tag(ordinaryRequestKey,"origins/corrected-ordinary-gear-native-freeze/1",b));}catch(Exception|LinkageError denied){return null;}}
 CorrectedGearNativeWriter.Work acceptOrdinaryStarted(class_3222 p,byte[] raw,byte[] seal,CorrectedWoodlandRuntimeComposition.Token token)throws Exception{if(!activated(token)||!ready(p)||!server.method_18854()||raw==null||seal==null)return null;var q=ordinaryPending.get(p.method_5667());if(q==null||q.actor()!=p||q.reserve()==null||!validOrdinaryAdmission(q.proposal().mark(),q.admission())||!fence.advanceExact(p,q.proposal().common(),raw,seal))return null;return writer.dispatch(world,p,q.proposal().mark());}
 boolean releaseOrdinary(class_3222 p,String phase,byte[] raw,byte[] seal,CorrectedWoodlandRuntimeComposition.Token token){if(!activated(token)||!server.method_18854()||p==null)return false;var q=ordinaryPending.get(p.method_5667());if(q==null||q.actor()!=p||!(q.bound()?fence.releasePlanExact(q.proposal().common(),phase,raw,seal):"EXPIRED".equals(phase)&&fence.unboundExpiredReleaseExact(q.proposal().common(),raw,seal)))return false;ordinaryPending.remove(p.method_5667(),q);concreteRead.invalidate(p.method_5667());return true;}
 /** Exact already durable release may clean a lost session's original native fence;
  * never requires or constructs a new actor, never dispatches a writer. */
 boolean releaseOrdinaryDurable(CorrectedOwnerPermit.Plan plan,String phase,byte[] raw,byte[] seal,CorrectedWoodlandRuntimeComposition.Token token){if(!activated(token)||!server.method_18854()||plan==null||!Set.of("SETTLED","EXPIRED").contains(phase))return false;var q=ordinaryPending.get(plan.owner());if(q==null||!q.proposal().common().equals(plan)||!(q.bound()?fence.releasePlanExact(plan,phase,raw,seal):"EXPIRED".equals(phase)&&fence.unboundExpiredReleaseExact(plan,raw,seal)))return false;ordinaryPending.remove(plan.owner(),q);concreteRead.invalidate(plan.owner());return true;}
 boolean cancelOrdinaryNoReserve(class_3222 p,CorrectedOwnerPermit.Plan exact,CorrectedWoodlandRuntimeComposition.Token token){if(!activated(token)||!live(p)||fence.frozen(p.method_5667())||world.method_8510()<=exact.expires())return false;var q=ordinaryPending.get(p.method_5667());return q!=null&&q.actor()==p&&!q.bound()&&q.reserve()==null&&q.proposal().common().equals(exact)&&ordinaryPending.remove(p.method_5667(),q);}
 private boolean pin(){return code!=null&&code.matchesActualClassOrigin(getClass())&&code.fields().get("adapterPins") instanceof Map<?,?> pins&&adapter!=null&&adapter.equals(pins.get("EQUIPMENT"));}
 private boolean keys(){var keys=new ArrayList<SecretKey>(Arrays.asList(quality,receiptKey,rankKey,titleKey,physicalKey,reconnectKey,roleKey,deathKey,signaturePaymentKey,signatureReceiptKey,signatureBindingKey));if(visualKey!=null)keys.add(visualKey);var set=new HashSet<String>();for(var k:keys)if(!CorrectedGearAdmissionProof.key(k)||!set.add(HexFormat.of().formatHex(k.getEncoded())))return false;return true;}
 public CorrectedWoodlandRuntimeComposition.Prepared prepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedNativeOwnerFence f){
  if(retired||prepared!=null||s==null||w==null||exact==null||f==null||!f.accepts(s,exact)||adm==null||ordinaryRequestKey==null||concreteRead==null||!concreteRead.exact(s,w,f,code)||permit==null||files==null||roles==null||recipes==null||gear==null||!pin()||!code.matches(permit)||!keys()||!CorrectedGearNativeWriter.virtualDescriptor(virtual)||!CorrectedGearNativeWriter.receiptDescriptor(receipt)||!CorrectedSignatureNativeWriter.descriptor(signatureReceipt)||s.method_3734().method_9235().getRoot().getChild("originsgear")!=null||!adm.commandReady(s,w,exact)||!adm.craftCommandReady(s,w,exact)||!ordinaryOnly&&(!adm.signatureCommandReady(s,w,exact)||!adm.exactReviewedSignatureWriter(exact,code))||!adm.exactFrameDebitJournal(exact,Stage33BasicCraftProjection.INDEX,CorrectedGearFrameDebit.SCHEMA)||!CorrectedEquipmentInteractionGate.transformed()||!CorrectedPhysicalGearCustodyGate.transformed()||!CorrectedGearDeathRetention.transformed()||!adm.exactReviewedDeathRetention(s,exact,code)||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null)return null;
  var p=permit.scope();if(!p.exact()||!exact.world().equals(p.world())||!exact.deployment().equals(p.deployment())||!exact.stage().equals(p.reviewStage())||!exact.geometry().equals(p.geometry())||!exact.packset().equals(p.providerPackset())||!exact.runtime().equals(permit.candidateRuntimeSha())||!adm.readOnlyReady(s,w,exact,adapter))return null;
  server=s;world=w;scope=exact;fence=f;prepared=new CorrectedWoodlandRuntimeComposition.Prepared(CorrectedWoodlandRuntimeComposition.Kind.EQUIPMENT,scope,adapter,new PreparedProof(adapter,Stage33BasicNativeGear.INDEX,CorrectedGearRolePolicy.INDEX),f);return prepared;
 }
 public boolean attach(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token inactive,CorrectedWoodlandRuntimeComposition.Prepared own){if(retired||token!=null||s!=server||w!=world||inactive==null||inactive.active()||own!=prepared||!Stage33OwnerFreezeHooks.installedCorrectedExact(s,fence))return false;token=inactive;return true;}
 private boolean current(){return !retired&&token!=null&&token.current(server,scope);}
 private boolean worker(){return !retired&&token!=null&&token.active();}
 private boolean live(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&p.method_45163()!=null&&!p.method_45163().method_51466()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&server.method_3760().method_14602(p.method_5667())==p;}
 private boolean ready(class_3222 p){if(!current()||!live(p)||CorrectedGearDeathRetention.frozen(p))return false;var a=actors.get(p.method_5667());return a!=null&&a.actor()==p&&a.session()==p.method_45163()&&a.handler()==p.field_13987;}
 private Stage33GearSlotProjection.Snapshot capture(class_3222 p,boolean fresh){
  try{var map=((AttachmentTarget)p).getAttached(virtual);if(map==null&&!fresh)return null;var v=new EnumMap<Stage33GearSlotProjection.Slot,class_1799>(Stage33GearSlotProjection.Slot.class);if(map!=null)map.forEach((k,s)->v.put(Stage33GearSlotProjection.Slot.valueOf(k),s));var inv=p.method_31548();var raw=new class_1799[41];for(int i=0;i<41;i++)raw[i]=inv.method_5438(i);return new Stage33GearSlotProjection.Snapshot(p.method_5667(),inv.field_7545,raw,v);}catch(RuntimeException|LinkageError denied){return null;}
 }
 private boolean reconcile(class_3222 p){
  if(!current()||!live(p)||fence.frozen(p.method_5667()))return false;
  long now=world.method_8510(),head=concreteRead.settledRevision(world,p);if(head<0||!adm.legacyMetadataAbsent(world,p))return false;
  var nativeActor=(AttachmentTarget)p;boolean fresh=nativeActor.getAttached(virtual)==null&&nativeActor.getAttached(receipt)==null&&nativeActor.getAttached(signatureReceipt)==null;
  var before=capture(p,fresh);if(before==null)return false;
  if(fresh){var observed=CorrectedGearReconnectProjection.observed(before,world.method_30349());if(observed==null||!observed.isEmpty()||!before.virtual().isEmpty()||!concreteRead.independentlyFreshNoGear(world,p,head,now)||!concreteRead.independentlyFreshNoGear(world,p,head,now))return false;}
  else{
   var actual=adm.cachedPrimary(world,p);if(actual==null)return false;if(!CorrectedGearSavedProjection.same(before,actual.snapshot())){adm.invalidatePrimary(world,p);return false;}
   var proof=adm.reconnectProof(world,p,actual,head,now);if(proof==null||proof.envelope()==null)return false;long witness=proof.envelope().observed();if(witness>now||now-witness>(ordinaryOnly?12:0)||!CorrectedGearReconnectProjection.verify(actual,proof,p.method_5667(),p.method_45163().comp_1085(),scope,head,witness,world.method_30349(),reconnectKey))return false;
   var repeat=adm.cachedPrimary(world,p);if(repeat==null||!actual.fileSha().equals(repeat.fileSha())||!actual.inventoryDigest().equals(repeat.inventoryDigest())||!CorrectedGearReconnectProjection.verify(repeat,adm.reconnectProof(world,p,repeat,head,now),p.method_5667(),p.method_45163().comp_1085(),scope,head,witness,world.method_30349(),reconnectKey))return false;
  }
  return current()&&live(p)&&!fence.frozen(p.method_5667())&&world.method_8510()==now&&concreteRead.settledRevision(world,p)==head&&CorrectedGearSavedProjection.same(before,capture(p,fresh));
 }
 private void inspect(class_3222 p){if(!live(p)||ready(p)||!concreteRead.frameAvailable(world,p))return;UUID owner=p.method_5667();if(CorrectedGearDeathRetention.frozen(p)){actors.remove(owner);checked.remove(owner);return;}var prior=actors.get(owner);if(prior!=null&&prior.actor()!=p)checked.remove(owner);long now=world.method_8510();Long last=checked.get(owner);if(last!=null&&now-last<(ordinaryOnly?2:20))return;actors.remove(owner);checked.put(owner,now);if(!reconcile(p)){if(last==null)adm.quarantineReconnect(world,p);return;}actors.put(owner,new Ready(p,p.method_45163(),p.field_13987));adm.joined(server,p,this,token);}
 private String bindingState(class_3222 p,class_1799 item){
  var id=Stage33GearSlotProjection.identity(item);if(id==null||!CorrectedGearTitle.correctedAny(item)||!id.owner().equals(p.method_5667()))return null;long now=world.method_8510();String fp=CorrectedGearSlotProjection.fingerprint(item,world.method_30349());if(!CorrectedGearReceipt.hash(fp))return null;
  var proof=concreteRead.currentPhysicalStatus(world,p,id.instance(),id.epoch(),fp,now);if(proof==null||proof.status()==null)return null;var x=proof.status();String binding=x.binding();if(binding==null||!CorrectedGearReceipt.hash(x.titleReceipt()))return null;
  if("NONE".equals(binding)){if(!"none".equals(x.equipReceipt()))return null;}else{try{if(!Stage33GearSlotProjection.Slot.valueOf(binding).kind.equals(id.kind())||!CorrectedGearReceipt.hash(x.equipReceipt()))return null;}catch(IllegalArgumentException denied){return null;}}
  var wanted=new CorrectedPhysicalGearCustodyGate.Status(id.owner(),p.method_45163().comp_1085(),id.instance(),id.epoch(),fp,scope.stage(),scope.geometry(),scope.packset(),scope.world(),scope.deployment(),now,binding,x.titleReceipt(),x.equipReceipt());
  return CorrectedPhysicalGearCustodyGate.authenticate(proof,wanted,physicalKey)&&CorrectedPhysicalGearCustodyGate.authenticate(concreteRead.currentPhysicalStatus(world,p,id.instance(),id.epoch(),fp,now),wanted,physicalKey)&&world.method_8510()==now?binding:null;
 }
 private List<Stage33GearCommand.Row> gearRows(class_3222 p){
  if(!ready(p)||fence.frozen(p.method_5667()))return null;boolean fresh=((AttachmentTarget)p).getAttached(virtual)==null;var before=capture(p,fresh);var titles=concreteRead.planningTitles(world,p);var view=CorrectedGearSlotProjection.view(before,titles);if(view==null)return null;
  var out=new ArrayList<Stage33GearCommand.Row>();boolean weaponSeen=false;
  for(var v:view){var item=before.slot(v.slot());if(!CorrectedGearTitle.correctedAny(item))return null;String status=bindingState(p,item);if(status==null)return null;
   if("NONE".equals(status)&&v.slot()==Stage33GearSlotProjection.Slot.WEAPON)continue;
   if(!v.slot().name().equals(status))return null;
   if(v.slot()==Stage33GearSlotProjection.Slot.WEAPON)weaponSeen=true;
   out.add(new Stage33GearCommand.Row(v.slot(),item.method_7964().getString(),v.identity().grade()));
  }
  for(int i=0;i<9;i++)if(i!=before.selected()){
   var item=before.stack(i);var id=Stage33GearSlotProjection.identity(item);if(id==null||!CorrectedGearTitle.correctedAny(item)||!"weapon".equals(id.kind()))continue;
   String status=bindingState(p,item);if(status==null)return null;if("NONE".equals(status))continue;if(!"WEAPON".equals(status)||weaponSeen)return null;weaponSeen=true;
   out.add(new Stage33GearCommand.Row(Stage33GearSlotProjection.Slot.WEAPON,item.method_7964().getString()+" [select hotbar "+(i+1)+"]",id.grade()));
  }
  var after=capture(p,fresh);return ready(p)&&!fence.frozen(p.method_5667())&&CorrectedGearSavedProjection.same(before,after)&&view.equals(CorrectedGearSlotProjection.view(after,concreteRead.planningTitles(world,p)))?List.copyOf(out):null;
 }
 private Stage33GearCommand.Result requestMove(class_3222 p,Stage33GearSlotProjection.Slot slot,int bag,boolean equip){
  if(!ready(p)||slot==null||bag<0||bag>=36)return Stage33GearCommand.Result.DENIED;if(fence.frozen(p.method_5667()))return Stage33GearCommand.Result.BUSY;
  long now=world.method_8510(),head=concreteRead.settledRevision(world,p);var next=adm.nextMoveScope(world,p,slot,bag,equip);if(next==null||head<0||head==Long.MAX_VALUE||next.revision()!=head+1||!next.deployment(scope)||!next.owner().equals(p.method_5667())||!next.session().equals(p.method_45163().comp_1085())||next.observed()!=now||next.expires()-now>40)return Stage33GearCommand.Result.DENIED;
  boolean fresh=((AttachmentTarget)p).getAttached(virtual)==null;var before=capture(p,fresh);if(before==null)return Stage33GearCommand.Result.DENIED;var source=equip?before.stack(bag):before.slot(slot);String bound=bindingState(p,source);if(bound==null||equip&&!"NONE".equals(bound)||!equip&&!slot.name().equals(bound))return Stage33GearCommand.Result.DENIED;if(equip){var rows=gearRows(p);if(rows==null||rows.stream().anyMatch(r->r.slot()==slot))return Stage33GearCommand.Result.DENIED;}boolean sig=CorrectedSignatureTitle.valid(source);String visual=CorrectedGearReceipt.requiresLoadedVisual(source)?sig?adm.reviewedSignatureVisualProfile(scope):adm.reviewedLoadedVisualProfile(scope):CorrectedGearReceipt.NONE;
  var proposed=CorrectedGearPlanProjection.move(next,before,slot,bag,equip,concreteRead.planningTitles(world,p),world.method_30349(),visual);if(proposed==null)return Stage33GearCommand.Result.DENIED;
  CorrectedGearEquipAdmission.Context profile=null;CorrectedSignatureAffinityWitness affinity=null;if(equip){profile=concreteRead.exactCurrentEquipProfile(world,p,proposed.mark());if(sig)affinity=adm.signatureAffinity(world,p,proposed.mark());if(!CorrectedGearEquipAdmission.current(profile,world,p,proposed.mark(),proposed.projected().title(),roles,affinity,sig?adm.completeSignatureSeat(world,p,proposed.mark()):null))return Stage33GearCommand.Result.DENIED;}
  if(!ready(p)||fence.frozen(p.method_5667())||world.method_8510()!=now||concreteRead.settledRevision(world,p)!=head||!CorrectedGearSavedProjection.same(before,capture(p,fresh)))return Stage33GearCommand.Result.BUSY;
  if(equip){var repeat=concreteRead.exactCurrentEquipProfile(world,p,proposed.mark());var secondAffinity=sig?adm.signatureAffinity(world,p,proposed.mark()):null;if(!CorrectedGearEquipAdmission.current(repeat,world,p,proposed.mark(),proposed.projected().title(),roles,secondAffinity,sig?adm.completeSignatureSeat(world,p,proposed.mark()):null)||!CorrectedGearEquipAdmission.same(profile,repeat)||sig&&!affinity.same(secondAffinity))return Stage33GearCommand.Result.DENIED;}
  var status=queuedOrdinary(p,proposed,null);return status==null?Stage33GearCommand.Result.DENIED:status;
 }
 private boolean installCommand(){
  if(!current()||!adm.commandReady(server,world,scope)||!adm.craftCommandReady(server,world,scope)||!ordinaryOnly&&!adm.signatureCommandReady(server,world,scope))return false;var dispatcher=server.method_3734().method_9235();if(dispatcher.getRoot().getChild("originsgear")!=null)return false;
  Stage33GearCommand.installTree(dispatcher,new Stage33GearCommand.Access<class_2168>(){
   private class_3222 exact(class_2168 s){if(s==null||s.method_9211()!=server||s.method_9225()!=world)return null;var p=s.method_44023();return ready(p)&&adm.directAuthenticatedGearCommand(s,p)?p:null;}
   public boolean available(class_2168 s){return exact(s)!=null;}
   public List<Stage33GearCommand.Row> read(class_2168 s){var p=exact(s);return p==null?null:gearRows(p);}
   public Stage33GearCommand.Result request(class_2168 s,Stage33GearSlotProjection.Slot slot,int bag,boolean equip){var p=exact(s);return p==null?Stage33GearCommand.Result.DENIED:requestMove(p,slot,bag,equip);}
   public void feedback(class_2168 s,String message){if(exact(s)!=null)s.method_9226(()->class_2561.method_43470(message),false);}
  });commandNode=dispatcher.getRoot().getChild("originsgear");if(commandNode==null)return false;
  var ingress=new CorrectedGearCraftIngress(fence,recipes,gear,new CorrectedGearCraftIngress.Access(){
   public boolean ready(class_3218 w,class_3222 p){return w==world&&CorrectedEquipmentCompositionUnit.this.ready(p);}
   public long settledOwnerRevision(class_3218 w,class_3222 p){return ready(w,p)?concreteRead.settledRevision(w,p):-1;}
   public String currentHomeRealm(class_3218 w,class_3222 p){return ready(w,p)?adm.currentGearCraftHomeRealm(w,p):null;}
   public Stage33GearSlotProjection.Snapshot snapshot(class_3218 w,class_3222 p){return ready(w,p)?capture(p,((AttachmentTarget)p).getAttached(virtual)==null):null;}
   public CorrectedGearCraftIngress.Offer offer(class_3218 w,class_3222 p,Stage33BasicCraftProjection.Recipe r,int q){return ready(w,p)?adm.previewGearCraftOffer(w,p,r,q):null;}
   public boolean exactFrameDebitJournal(CorrectedNativeOwnerFence.Scope x,String index,String schema){return scope.equals(x)&&adm.exactFrameDebitJournal(x,index,schema);}
   public boolean independentCurrentRankFrame(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){return ready(w,p)&&ordinaryOnly&&adm.independentCurrentRankFrame(w,p,m);}
   public CorrectedGearAdmissionProof.Signed previewEarnedRank(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){return ready(w,p)?adm.previewGearCraftRank(w,p,m):null;}
   public CorrectedGearAdmissionProof.Signed previewLoadedVisualProof(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){return ready(w,p)?adm.previewGearCraftVisual(w,p,m):null;}
   public String reviewedLoadedVisualProfile(CorrectedNativeOwnerFence.Scope x){return scope.equals(x)?adm.reviewedLoadedVisualProfile(x):null;}
   public boolean exactCreditedFrameDebit(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m,CorrectedGearFrameDebit.Detail d){return ready(w,p)&&adm.exactCreditedFrameDebit(w,p,m,d);}
   public Stage33GearCommand.Result enqueueExactCraft(class_3218 w,class_3222 p,CorrectedGearPlanProjection.Proposal proposal,CorrectedGearFrameDebit.Detail d){return ready(w,p)&&d!=null?queuedOrdinary(p,proposal,d):Stage33GearCommand.Result.DENIED;}
  },quality,rankKey,visualKey);
  CorrectedGearCraftCommand.add(commandNode,new CorrectedGearCraftCommand.Access<class_2168>(){
   private class_3222 exact(class_2168 s){if(s==null||s.method_9211()!=server||s.method_9225()!=world)return null;var p=s.method_44023();return ready(p)&&adm.directAuthenticatedGearCommand(s,p)?p:null;}
   public boolean atCourt(class_2168 s){var p=exact(s);return p!=null&&ingress.atCourt(world,p)!=null;}
   public List<CorrectedGearCraftCommand.Recipe> recipes(class_2168 s){var p=exact(s);return p==null?null:ingress.recipes(world,p);}
   public Stage33GearCommand.Result request(class_2168 s,String item,int q){var p=exact(s);return p==null?Stage33GearCommand.Result.DENIED:ingress.request(world,p,item,q);}
   public void feedback(class_2168 s,String message){if(exact(s)!=null)s.method_9226(()->class_2561.method_43470(message),false);}
  });
  craftNode=commandNode.getChild("craft");recipesNode=commandNode.getChild("recipes");if(ordinaryOnly)return craftNode!=null&&recipesNode!=null;
  var signatureIngress=new CorrectedSignatureCraftIngress(fence,new CorrectedSignatureCraftIngress.Access(){
   public boolean ready(class_3218 w,class_3222 p){return w==world&&CorrectedEquipmentCompositionUnit.this.ready(p);}
   public String homeRealm(class_3218 w,class_3222 p){return ready(w,p)?adm.currentGearCraftHomeRealm(w,p):null;}
   public long settledOwnerRevision(class_3218 w,class_3222 p){return ready(w,p)?concreteRead.settledRevision(w,p):-1;}
   public Stage33GearSlotProjection.Snapshot snapshot(class_3218 w,class_3222 p){return ready(w,p)?capture(p,((AttachmentTarget)p).getAttached(virtual)==null):null;}
   public CorrectedSignatureAffinityWitness affinity(class_3218 w,class_3222 p){return ready(w,p)?adm.currentSignatureAffinity(w,p):null;}
   public CorrectedSignatureCraftIngress.Offer offer(class_3218 w,class_3222 p,CorrectedSignaturePilotPolicy.Rule r){return ready(w,p)?adm.signatureOffer(w,p,r):null;}
   public boolean previewPaidCoverage(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Proposal q){return ready(w,p)&&adm.previewSignaturePaid(w,p,q);}
   public Stage33GearCommand.Result enqueue(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Proposal q){return ready(w,p)?adm.enqueueSignature(w,p,q):Stage33GearCommand.Result.DENIED;}
  });
  CorrectedSignatureCraftCommand.add(commandNode,new CorrectedSignatureCraftCommand.Access<class_2168>(){
   private class_3222 exact(class_2168 s){if(s==null||s.method_9211()!=server||s.method_9225()!=world)return null;var p=s.method_44023();return ready(p)&&adm.directAuthenticatedGearCommand(s,p)?p:null;}
   public boolean atCourt(class_2168 s){var p=exact(s);return p!=null&&signatureIngress.atCourt(world,p);}
   public Set<String> available(class_2168 s){var p=exact(s);return p==null?Set.of():signatureIngress.available(world,p);}
   public Stage33GearCommand.Result request(class_2168 s,String recipe){var p=exact(s);return p==null?Stage33GearCommand.Result.DENIED:signatureIngress.request(world,p,recipe);}
   public void feedback(class_2168 s,String message){if(exact(s)!=null)s.method_9226(()->class_2561.method_43470(message),false);}
  });signatureNode=commandNode.getChild("signature");return craftNode!=null&&recipesNode!=null&&signatureNode!=null;
 }
 private void activate(){
  if(writer!=null&&combat!=null&&carriers!=null&&physical!=null&&death!=null&&(ordinaryOnly||signatureWriter!=null&&signatureCombat!=null))return;if(!current()||server.method_3788()!=0)throw new IllegalStateException("corrected EQUIPMENT zero-client activation refused");
  try{
   writer=CorrectedGearNativeWriter.candidate(true,fence,new CorrectedGearNativeWriter.Host(){
    public boolean exactWriterDeployment(CorrectedNativeOwnerFence.Scope x,Full43RuntimeCodeWitness.Witness c){return current()&&scope.equals(x)&&adm.exactWriterDeployment(x,c);}
    public boolean exactFrameDebitJournal(CorrectedNativeOwnerFence.Scope x,String index,String schema){return worker()&&scope.equals(x)&&adm.exactFrameDebitJournal(x,index,schema);}
    public boolean exactCreditedFrameDebit(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m,CorrectedGearFrameDebit.Detail d){return ready(p)&&w==world&&adm.exactCreditedFrameDebit(w,p,m,d);}
    public boolean exactCorrectedRequest(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m,String i){return ready(p)&&w==world&&exactPending(p,m)!=null&&CorrectedGearReceipt.planSha(m).equals(i);}
    public boolean legacyMetadataAbsent(class_3218 w,class_3222 p){return ready(p)&&adm.legacyMetadataAbsent(w,p);}
    public boolean priorSettled(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark a,CorrectedGearReceipt.Mark b){return ready(p)&&adm.priorSettled(w,p,a,b);}
    public boolean priorAllSettled(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark prior,CorrectedSignatureCraftReceipt.Mark signature,CorrectedGearReceipt.Mark next){return ready(p)&&adm.priorAllSettled(w,p,prior,signature,next);}
    public CorrectedSignatureAffinityWitness signatureAffinity(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){return ready(p)?adm.signatureAffinity(w,p,m):null;}
    public CorrectedSignatureAffinityWitness retainedSignatureMoveAffinity(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m,CorrectedNativeOwnerFence.WriteToken claim){return ready(p)?adm.retainedSignatureMoveAffinity(w,p,m,claim):null;}
    public Stage33CompleteSignatureVisualFactory.Seat completeSignatureSeat(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){return ready(p)?adm.completeSignatureSeat(w,p,m):null;}
    public String reviewedSignatureVisualProfile(CorrectedNativeOwnerFence.Scope x){return current()?adm.reviewedSignatureVisualProfile(x):null;}
    public boolean freshVirtualInventory(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){return ready(p)&&adm.freshVirtualInventory(w,p,m);}
    public Stage33GearSlotProjection.Authority correctedTitles(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){return ready(p)?adm.correctedTitles(w,p,m):null;}
    public Stage33GearSlotProjection.Authority retainedTitles(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m,CorrectedNativeOwnerFence.WriteToken claimed){return ready(p)&&claimed!=null&&m.scope().matches(claimed.plan(),m.lane(),CorrectedGearReceipt.planSha(m))&&fence.stillFrozen(claimed)?concreteRead.retainedTitles(w,p,m,claimed):null;}
    public CorrectedGearAdmissionProof.Signed earnedRank(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){var q=ready(p)&&w==world?exactPending(p,m):null;return q==null?null:q.admission();}
    public CorrectedGearAdmissionProof.Signed exactCurrentTitle(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){var q=ready(p)&&w==world?exactPending(p,m):null;return q==null?null:q.admission();}
    public CorrectedGearEquipAdmission.Context exactCurrentEquipProfile(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){return ready(p)?concreteRead.exactCurrentEquipProfile(w,p,m):null;}
    public CorrectedGearEquipAdmission.Context retainedEquipProfile(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m,CorrectedNativeOwnerFence.WriteToken claimed){return ready(p)&&claimed!=null&&m.scope().matches(claimed.plan(),m.lane(),CorrectedGearReceipt.planSha(m))&&fence.stillFrozen(claimed)?concreteRead.retainedEquipProfile(w,p,m,claimed):null;}
    public String reviewedLoadedVisualProfile(CorrectedNativeOwnerFence.Scope x){return current()?adm.reviewedLoadedVisualProfile(x):null;}
    public CorrectedGearAdmissionProof.Signed loadedVisualProof(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){return ready(p)?adm.loadedVisualProof(w,p,m):null;}
    public Stage33BasicVisualStackFactory.Seat completeVisualSeat(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m){return ready(p)?adm.completeVisualSeat(w,p,m):null;}
    public Path playerdata(class_3218 w){return current()?adm.playerdata(w):null;}
    public boolean durableStillFrozen(CorrectedGearReceipt.Mark m,String intent){return worker()&&adm.durableStillFrozen(m,intent);}
    public boolean commitNativeGear(CorrectedGearNativeWriter.Proof p){return worker()&&adm.commitNativeGear(p);}
    public void quarantine(CorrectedGearReceipt.Mark m){adm.quarantine(m);}
   },code,virtual,receipt,recipes,gear,quality,receiptKey,rankKey,titleKey,visualKey,roles,signatureReceipt);
   combat=CorrectedGearCombatView.candidate(true,new CorrectedGearCombatView.Authority(){
    public CorrectedGearCombatView.Admission current(class_3218 w,class_3222 p,long t){return ready(p)?concreteRead.current(w,p,t):null;}
    public CorrectedGearCombatView.Signed roleProof(CorrectedGearCombatView.Admission a,Stage33GearSlotProjection.Slot s,Stage33GearSlotProjection.Identity i,String fp){return CorrectedEquipmentCompositionUnit.this.current()?concreteRead.roleProof(a,s,i,fp):null;}
    public Stage33BasicVisualStackFactory.Seat visualSeat(CorrectedGearCombatView.Admission a){return CorrectedEquipmentCompositionUnit.this.current()?adm.visualSeat(a):null;}
    public boolean freshEmpty(CorrectedGearCombatView.Admission a){return CorrectedEquipmentCompositionUnit.this.current()&&concreteRead.freshEmpty(a);}
   },gear,roles,quality,roleKey,virtual);
   carriers=CorrectedEquipmentInteractionGate.candidate(true,server,fence,code,(s,x,c)->current()&&adm.exactReviewedCarrierGate(s,x,c));
   physical=CorrectedPhysicalGearCustodyGate.candidate(true,server,fence,code,new CorrectedPhysicalGearCustodyGate.Host(){
    public boolean exactReviewedPhysicalCustody(MinecraftServer s,CorrectedNativeOwnerFence.Scope x,Full43RuntimeCodeWitness.Witness c){return current()&&adm.exactReviewedPhysicalCustody(s,x,c);}
    public CorrectedPhysicalGearCustodyGate.Signed currentPhysicalStatus(class_3218 w,class_3222 p,UUID serial,long epoch,String fp,long t){return ready(p)?concreteRead.currentPhysicalStatus(w,p,serial,epoch,fp,t):null;}
   },physicalKey);
   if(!ordinaryOnly){signatureWriter=CorrectedSignatureNativeWriter.candidate(true,fence,new CorrectedSignatureNativeWriter.Host(){
    public boolean exactReviewedSignatureWriter(CorrectedNativeOwnerFence.Scope x,Full43RuntimeCodeWitness.Witness c){return current()&&scope.equals(x)&&adm.exactReviewedSignatureWriter(x,c);}
    public boolean exactRequest(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m,String i){return ready(p)&&w==world&&adm.exactSignatureRequest(w,p,m,i);}
    public boolean legacyMetadataAbsent(class_3218 w,class_3222 p){return ready(p)&&adm.legacyMetadataAbsent(w,p);}
    public boolean priorSettled(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark ordinary,CorrectedSignatureCraftReceipt.Mark signature,CorrectedSignatureCraftReceipt.Mark next){return ready(p)&&adm.priorSignatureSettled(w,p,ordinary,signature,next);}
    public boolean freshVirtualInventory(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m){return ready(p)&&adm.freshSignatureVirtual(w,p,m);}
    public CorrectedSignatureAffinityWitness affinity(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m){return ready(p)?adm.currentSignatureAffinity(w,p):null;}
    public CorrectedSignatureAffinityWitness retainedAffinity(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m,CorrectedNativeOwnerFence.WriteToken claim){return ready(p)?adm.retainedSignatureAffinity(w,p,m,claim):null;}
    public CorrectedSignaturePaymentProof.Signed exactPaidSource(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m){return ready(p)?adm.exactSignaturePaidSource(w,p,m):null;}
    public String reviewedSignatureVisualProfile(CorrectedNativeOwnerFence.Scope x){return current()?adm.reviewedSignatureVisualProfile(x):null;}
    public Stage33CompleteSignatureVisualFactory.Seat visualSeat(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Mark m){return ready(p)?adm.currentSignatureVisual(w,p):null;}
    public Path playerdata(class_3218 w){return current()?adm.playerdata(w):null;}
    public boolean durableStillFrozen(CorrectedSignatureCraftReceipt.Mark m,String intent){return worker()&&adm.durableSignatureFrozen(m,intent);}
    public boolean commitSignature(CorrectedSignatureNativeWriter.Proof proof){return worker()&&adm.commitSignature(proof);}
    public void quarantine(CorrectedSignatureCraftReceipt.Mark m){adm.quarantineSignature(m);}
   },code,virtual,receipt,signatureReceipt,signaturePaymentKey,signatureReceiptKey);
   signatureCombat=new CorrectedEquippedSignatureView(new CorrectedEquippedSignatureView.Authority(){
    public Stage33GearSlotProjection.Authority titles(class_3218 w,class_3222 p){return ready(p)?adm.planningTitles(w,p):null;}
    public CorrectedSignatureAffinityWitness affinity(class_3218 w,class_3222 p){return ready(p)?adm.currentSignatureAffinity(w,p):null;}
    public Stage33CompleteSignatureVisualFactory.Seat visual(class_3218 w,class_3222 p){return ready(p)?adm.currentSignatureVisual(w,p):null;}
    public CorrectedEquippedSignatureView.Signed currentBinding(class_3218 w,class_3222 p,Stage33GearSlotProjection.Slot slot,Stage33GearSlotProjection.Identity id,String fp,CorrectedSignatureAffinityWitness affinity,long observed){return ready(p)?adm.signatureBinding(w,p,slot,id,fp,affinity,observed):null;}
   },scope,virtual,signatureBindingKey);}
   death=CorrectedGearDeathRetention.install(true,server,fence,code,new CorrectedGearDeathRetention.Host(){
    public boolean exactReviewedDeathRetention(MinecraftServer s,CorrectedNativeOwnerFence.Scope x,Full43RuntimeCodeWitness.Witness c){return current()&&adm.exactReviewedDeathRetention(s,x,c);}
    public long settledOwnerRevision(class_3218 w,class_3222 p){return w==world&&current()?adm.deathOwnerRevision(w,p):-1;}
    public boolean enqueuePrior(CorrectedGearDeathRetention.DeathStartWork work){return current()&&adm.enqueueDeathPrior(work);}
    public Path playerdata(class_3218 w){return w==world&&current()?adm.playerdata(w):null;}
    public CorrectedGearReconnectProjection.Signed priorProof(class_3218 w,class_3222 p,CorrectedGearReconnectProjection.Actual prior,long revision,long observed){return w==world&&current()?adm.reconnectProof(w,p,prior,revision,observed):null;}
    public boolean beginDeathHold(class_3218 w,class_3222 p,CorrectedGearReconnectProjection.Actual prior,CorrectedGearDeathProjection.Plan plan,UUID nonce,CorrectedGearDeathRetention.Proof start){return w==world&&current()&&adm.beginNativeDeathHold(w,p,prior,plan,nonce,start);}
    public boolean nativeDeathHold(UUID nonce,class_3222 old,long revision){return current()&&adm.nativeDeathHold(nonce,old,revision);}
    public boolean durableDeathHold(UUID nonce,UUID owner,UUID session,long revision){return worker()&&adm.durableDeathHold(nonce,owner,session,revision);}
    public boolean ownerDeathHeld(UUID owner){return adm.ownerDeathHeld(owner);}
    public void quarantine(UUID owner,UUID nonce){adm.quarantineDeath(owner,nonce);}
    public void enqueueReadback(CorrectedGearDeathRetention.Work work){adm.enqueueDeathReadback(work);}
    public boolean commitDeath(CorrectedGearDeathRetention.Proof proof){return worker()&&adm.commitDeath(proof);}
   },virtual,receipt,signatureReceipt,reconnectKey,deathKey);
   if(writer==null||combat==null||carriers==null||physical==null||death==null||!ordinaryOnly&&(signatureWriter==null||signatureCombat==null)||!CorrectedEquipmentInteractionGate.install(carriers)||!CorrectedPhysicalGearCustodyGate.install(physical)||!installCommand())throw new IllegalStateException("corrected EQUIPMENT native gate arm failed");
  }catch(Exception|LinkageError ex){throw new IllegalStateException("corrected EQUIPMENT source arm",ex);}
 }
 public boolean activated(CorrectedWoodlandRuntimeComposition.Token active){return active==token&&current()&&writer!=null&&combat!=null&&CorrectedEquipmentInteractionGate.installedExact(server,carriers)&&CorrectedPhysicalGearCustodyGate.installedExact(server,physical)&&CorrectedGearDeathRetention.installedExact(server,death)&&(ordinaryOnly||signatureWriter!=null&&signatureCombat!=null)&&commandNode!=null&&server.method_3734().method_9235().getRoot().getChild("originsgear")==commandNode&&craftNode!=null&&recipesNode!=null&&commandNode.getChild("craft")==craftNode&&commandNode.getChild("recipes")==recipesNode&&(ordinaryOnly?commandNode.getChild("signature")==null:signatureNode!=null&&commandNode.getChild("signature")==signatureNode&&adm.signatureCommandReady(server,world,scope)&&adm.exactReviewedSignatureWriter(scope,code))&&adm.commandReady(server,world,scope)&&adm.craftCommandReady(server,world,scope)&&adm.exactReviewedDeathRetention(server,scope,code)&&adm.exactFrameDebitJournal(scope,Stage33BasicCraftProjection.INDEX,CorrectedGearFrameDebit.SCHEMA);}
 public void tick(MinecraftServer s,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||active!=token||!current())throw new IllegalStateException("incorrect active EQUIPMENT token");activate();for(var p:List.copyOf(server.method_3760().method_14571()))if(p.method_37908()==world){concreteRead.pumpObservation(world,p);inspect(p);}adm.pump(s,this,token);}
 public void join(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||!activated(active))throw new IllegalStateException("EQUIPMENT not armed before join");checked.remove(p.method_5667());inspect(p);}
 public void leave(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||p==null)return;Ready a=actors.remove(p.method_5667());checked.remove(p.method_5667());if(concreteRead!=null)concreteRead.invalidate(p.method_5667());if(a!=null&&a.actor()==p&&activated(active))adm.left(s,p,this,token);}
 CorrectedGearNativeWriter.Work dispatch(class_3222 p,CorrectedGearReceipt.Mark m,CorrectedWoodlandRuntimeComposition.Token exact)throws Exception{return activated(exact)&&ready(p)?writer.dispatch(world,p,m):null;}
 boolean verifyAndCommit(CorrectedGearNativeWriter.Work work,CorrectedWoodlandRuntimeComposition.Token exact)throws Exception{return exact==token&&worker()&&writer!=null&&writer.verifyAndCommit(work);}
 CorrectedGearReconnectProjection.Actual verifyDeathPrior(CorrectedGearDeathRetention.DeathStartWork work,CorrectedWoodlandRuntimeComposition.Token exact){return exact==token&&worker()&&death!=null?death.verifyPrior(work):null;}
 boolean acceptDeathPrior(UUID owner,UUID nonce,CorrectedGearReconnectProjection.Actual prior,CorrectedGearReconnectProjection.Signed proof,CorrectedWoodlandRuntimeComposition.Token exact){return activated(exact)&&server.method_18854()&&death.preparedPrior(owner,nonce,prior,proof);}
 boolean resumeDeath(UUID owner,UUID nonce,String startSha,CorrectedWoodlandRuntimeComposition.Token exact){return activated(exact)&&server.method_18854()&&death.durableReady(owner,nonce,startSha);}
 boolean acceptSettledDeath(UUID owner,UUID nonce,byte[] raw,byte[] tag,CorrectedWoodlandRuntimeComposition.Token exact){return activated(exact)&&server.method_18854()&&death.acceptSettled(owner,nonce,raw,tag);}
 boolean verifyAndCommitDeath(CorrectedGearDeathRetention.Work work,CorrectedWoodlandRuntimeComposition.Token exact){return exact==token&&worker()&&death!=null&&death.verifyAndCommit(work);}
 CorrectedSignatureNativeWriter.Work dispatchSignature(class_3222 p,CorrectedSignatureCraftReceipt.Mark m,CorrectedWoodlandRuntimeComposition.Token exact)throws Exception{return !ordinaryOnly&&activated(exact)&&ready(p)?signatureWriter.dispatch(world,p,m):null;}
 boolean verifyAndCommitSignature(CorrectedSignatureNativeWriter.Work work,CorrectedWoodlandRuntimeComposition.Token exact)throws Exception{return exact==token&&worker()&&signatureWriter!=null&&signatureWriter.verifyAndCommit(work);}
 public CorrectedEquippedSignatureView signatureCombat(CorrectedWoodlandRuntimeComposition.Token exact){return !ordinaryOnly&&activated(exact)?signatureCombat:null;}
 public CorrectedGearCombatView combat(CorrectedWoodlandRuntimeComposition.Token exact){return activated(exact)?combat:null;}
 public boolean actorReady(class_3222 p,CorrectedWoodlandRuntimeComposition.Token exact){return activated(exact)&&ready(p);}
 public void retire(){if(retired)return;retired=true;if(adm instanceof CorrectedEquipmentPrivateAdmission privateAdmission)privateAdmission.close();if(concreteRead!=null)concreteRead.close();actors.clear();checked.clear();ordinaryPending.clear();writer=null;combat=null;signatureWriter=null;signatureCombat=null;/* Installed marked-only gates remain fail-closed for stale physical titles. */}
}
