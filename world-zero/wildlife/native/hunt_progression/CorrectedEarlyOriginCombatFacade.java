package origins.huntxp;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.fabricmc.fabric.impl.attachment.AttachmentRegistryImpl;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Explicit selected L1–3 origin combat adapter. Actor/session/life/profile
 * objects come from actual retained native actor and durable original marker;
 * independently reviewed room source must supply actual room identity. No
 * earned fallback, caller-crafted profile, or early talent writer. */
public final class CorrectedEarlyOriginCombatFacade {
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedOriginPrivateAdmission admission;private final CorrectedCharacterProfileFactory.RoomSource rooms;
 private final AttachmentType<CorrectedOriginMarker> origin;private final AttachmentType<FiftyHuntXpPersistentProfile> earned;private final AttachmentType<CorrectedNineTalentBudget.Mark> selected;private final AttachmentType<Stage33NineTalentBudget.Mark> old;
 private final Stage33CorrectedOriginCombatView.Host host;
 @SuppressWarnings("unchecked")
 private CorrectedEarlyOriginCombatFacade(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOriginPrivateAdmission a,CorrectedCharacterProfileFactory.RoomSource rooms,AttachmentType<CorrectedOriginMarker> origin,CorrectedCharacterProfileFactory.Descriptors d){
  server=s;world=w;fence=f;admission=a;this.rooms=rooms;this.origin=origin;earned=(AttachmentType<FiftyHuntXpPersistentProfile>)d.earned();selected=(AttachmentType<CorrectedNineTalentBudget.Mark>)d.talent();old=(AttachmentType<Stage33NineTalentBudget.Mark>)d.legacyNine();
  host=new Stage33CorrectedOriginCombatView.Host(){
   public Stage33NineTalentCombatView.Identity exactClassIdentity(class_3218 w,class_3222 a,int tick){var b=binding(w,a,tick);return b==null?null:identity(w,a,b,tick);}
   public boolean legacyTalentWriterOff(class_3218 w,class_3222 a){return w==world&&a!=null&&CorrectedOriginGateAuthority.current(server,w,fence)&&((AttachmentTarget)a).getAttached(old)==null;}
   public boolean exactSelectedEmptyTalentCustody(class_3218 w,class_3222 a,CorrectedOriginNativeSave.DurableProof current,int tick){var b=binding(w,a,tick);return b!=null&&b.durable()==current&&b.emptyTalent()&&((AttachmentTarget)a).getAttached(selected)==null;}
   public CorrectedOriginNativeSave.DurableProof correctedGuardianClassLineage(class_3218 w,class_3222 a,CorrectedOriginNativeSave.DurableProof current,int tick){var b=binding(w,a,tick);return b!=null&&b.durable()==current?b.guardianClass():null;}
  };
 }
 public static CorrectedEarlyOriginCombatFacade candidate(boolean requested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness code,CorrectedOriginPrivateAdmission a,CorrectedCharacterProfileFactory.RoomSource room,AttachmentType<CorrectedOriginMarker> origin,CorrectedCharacterProfileFactory.Descriptors d){
  if(!requested||s==null||w==null||f==null||code==null||a==null||room==null||d==null||!d.exact()||!CorrectedOriginNativeSave.descriptor(origin)||AttachmentRegistryImpl.get(origin.identifier())!=origin||!s.method_18854()||s.method_3788()!=0||!f.accepts(s,f.scope())||!room.exactReviewed(s,w,f.scope())||!code.matchesActualClassOrigin(CorrectedEarlyOriginCombatFacade.class)||!code.matchesActualClassOrigin(Stage33CorrectedOriginCombatView.class))return null;
  return new CorrectedEarlyOriginCombatFacade(s,w,f,a,room,origin,d);
 }
 private CorrectedOriginPrivateAdmission.CombatBinding binding(class_3218 w,class_3222 a,int tick){
  if(w!=world||a==null||!server.method_18854()||server.method_3780()!=tick||a.method_37908()!=w||fence.frozen(a.method_5667())||!rooms.exactReviewed(server,w,fence.scope())||!CorrectedOriginGateAuthority.current(server,w,fence)||!origins.qa.lifecycle.CorrectedLiveOwnerFenceHost.authenticatedNative(server,w,a)||AttachmentRegistryImpl.get(origin.identifier())!=origin||AttachmentRegistryImpl.get(earned.identifier())!=earned||AttachmentRegistryImpl.get(selected.identifier())!=selected||AttachmentRegistryImpl.get(old.identifier())!=old)return null;
  var target=(AttachmentTarget)a;if(target.getAttached(earned)!=null||target.getAttached(selected)!=null||target.getAttached(old)!=null)return null;
  var b=admission.currentCombat(a);return b!=null&&b.emptyTalent()&&b.durable().marker().equals(target.getAttached(origin))?b:null;
 }
 private Stage33NineTalentCombatView.Identity identity(class_3218 w,class_3222 a,CorrectedOriginPrivateAdmission.CombatBinding b,int tick){
  Object room=rooms.originalRoom(w,a,tick);var sess=a.method_45163();if(room==null||sess==null||sess.comp_1085()==null)return null;return new Stage33NineTalentCombatView.Identity(sess,a,b.durable().marker(),room);
 }
 public Stage33CorrectedOriginCombatView view(class_3218 w,class_3222 a,int tick){
  var b=binding(w,a,tick);return b==null?null:Stage33CorrectedOriginCombatView.observe(w,a,b.reader(),b.durable(),origin,earned,old,host);
 }
 /** Exact frozen CAPTURE_STOCK-only retained profile. Never returned by
  * normal current combat view; actual origin PAID, no native earned/talent
  * attachment or selected talent operation, exact original actor and room. */
 public CorrectedCaptureActorGate.Profile retainedCapture(class_3218 w,class_3222 a,int tick,origins.qa.lifecycle.CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken claimed){
  return plan==null||!"CAPTURE_STOCK".equals(plan.lane())?null:retainedLane(w,a,tick,plan,claimed,"CAPTURE_STOCK");
 }
 /** Separate frozen GEAR-only actual native readback. Never capture/combat. */
 public CorrectedCaptureActorGate.Profile retainedGear(class_3218 w,class_3222 a,int tick,origins.qa.lifecycle.CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken claimed){
  return plan==null||!"GEAR".equals(plan.lane())?null:retainedLane(w,a,tick,plan,claimed,"GEAR");
 }
 /** Separate claimed early paid Hunter Lv3 signature-only source. */
 public CorrectedCaptureActorGate.Profile retainedSignature(class_3218 w,class_3222 a,int tick,origins.qa.lifecycle.CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken claimed){
  return plan==null||claimed==null||!"SIGNATURE_CRAFT".equals(plan.lane())?null:retainedLane(w,a,tick,plan,claimed,"SIGNATURE_CRAFT");
 }
 private CorrectedCaptureActorGate.Profile retainedLane(class_3218 w,class_3222 a,int tick,origins.qa.lifecycle.CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken claimed,String lane){
  return Stage33RetainedCaptureProfile.observe(server,w,a,tick,fence,plan,claimed,(world,p,t,q,token)->{
   if(world!=this.world||p==null||!server.method_18854()||server.method_3780()!=t||!rooms.exactReviewed(server,w,fence.scope())||!CorrectedOriginGateAuthority.current(server,w,fence)||AttachmentRegistryImpl.get(origin.identifier())!=origin||AttachmentRegistryImpl.get(earned.identifier())!=earned||AttachmentRegistryImpl.get(selected.identifier())!=selected||AttachmentRegistryImpl.get(old.identifier())!=old)return null;
   var target=(AttachmentTarget)p;if(target.getAttached(earned)!=null||target.getAttached(selected)!=null||target.getAttached(old)!=null)return null;
   var b=switch(lane){case "GEAR"->admission.retainedGearProfile(p,q,token);case "CAPTURE_STOCK"->admission.retainedCaptureProfile(p,q,token);case "SIGNATURE_CRAFT"->admission.retainedSignatureProfile(p,q,token);default->null;};if(b==null||!b.durable().marker().equals(target.getAttached(origin)))return null;var room=rooms.originalRoom(w,p,t);var session=p.method_45163();return room==null||session==null?null:new Stage33RetainedCaptureProfile.State(b.proof().fields(),Collections.nCopies(9,0),0,session,p,b.durable().marker(),room,true);
  });
 }
 /** Shared exact cross-package combat/capture view + native identity tuple. */
 public CorrectedCaptureActorGate.Profile profile(class_3218 w,class_3222 a,int tick){
  var b=binding(w,a,tick);if(b==null)return null;var id=identity(w,a,b,tick);var v=view(w,a,tick);return id!=null&&v!=null&&v.current(server,w,a,id.admittedSession(),id.life(),id.combatProfile(),id.room(),tick)?new CorrectedCaptureActorGate.Profile(v,id.admittedSession(),id.life(),id.combatProfile(),id.room()):null;
 }
}
