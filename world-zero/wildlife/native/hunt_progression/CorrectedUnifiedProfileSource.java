package origins.huntxp;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** One actual class-profile source for early origin and earned progression.
 * A missing/expired earned proof is never replaced with old origin identity:
 * early facade independently refuses any actual earned or talent attachment. */
public final class CorrectedUnifiedProfileSource {
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedCharacterTalentUnit earned;private final CorrectedEarlyOriginCombatFacade early;
 private CorrectedUnifiedProfileSource(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedCharacterTalentUnit earned,CorrectedEarlyOriginCombatFacade early){server=s;world=w;fence=f;this.earned=earned;this.early=early;}
 public static CorrectedUnifiedProfileSource candidate(boolean requested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,Full43RuntimeCodeWitness.Witness code,CorrectedCharacterTalentUnit earned,CorrectedEarlyOriginCombatFacade early){
  if(!requested||s==null||w==null||fence==null||code==null||earned==null||early==null||!s.method_18854()||s.method_3788()!=0||!fence.accepts(s,fence.scope())||!code.matchesActualClassOrigin(CorrectedUnifiedProfileSource.class)||!code.matchesActualClassOrigin(CorrectedCharacterTalentUnit.class)||!code.matchesActualClassOrigin(CorrectedEarlyOriginCombatFacade.class))return null;
  return new CorrectedUnifiedProfileSource(s,w,fence,earned,early);
 }
 public CorrectedCaptureActorGate.Profile current(class_3218 w,class_3222 p,int tick){
  if(w!=world||p==null||!server.method_18854()||server.method_3780()!=tick||!fence.accepts(server,fence.scope())||fence.frozen(p.method_5667())||!CorrectedWoodlandRuntimeOperator.authenticatedNative(server,w,p))return null;
  var e=earned.earnedBinding(w,p,tick);var origin=early.profile(w,p,tick);if(e!=null&&origin!=null)return null;
  var q=e==null?origin:new CorrectedCaptureActorGate.Profile(e.profile(),e.session(),e.life(),e.combatProfile(),e.room());
  if(q==null||q.nativeProfile()==null||!q.nativeProfile().correctedSelected()||q.nativeProfile().retainedOnly()||!p.method_5667().equals(q.nativeProfile().account())||q.life()!=p||q.admittedSession()!=p.method_45163()||q.nativeProfile().originOnly()!=(e==null)||!q.nativeProfile().current(server,w,p,q.admittedSession(),q.life(),q.combatProfile(),q.room(),tick))return null;return q;
 }
 /** Exact frozen capture-stock read only. Never exposed via current().
  * Both early/earned native sources must refuse any contradictory marker. */
 public CorrectedCaptureActorGate.Profile retainedCapture(class_3218 w,class_3222 p,int tick,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write){
  if(w!=world||p==null||plan==null||!"CAPTURE_STOCK".equals(plan.lane())||!Stage33RetainedCaptureProfile.exactPlan(server,w,p,tick,fence,plan,write))return null;
  var a=earned.retainedCaptureBinding(w,p,tick,plan,write);var b=early.retainedCapture(w,p,tick,plan,write);
  if(a!=null&&b!=null)return null;var q=a!=null?a:b;
  if(q==null||q.nativeProfile()==null||!q.nativeProfile().captureOnly()||!q.nativeProfile().correctedSelected()||q.nativeProfile().originOnly()!=(a==null)||!q.nativeProfile().current(server,w,p,q.admittedSession(),q.life(),q.combatProfile(),q.room(),tick))return null;
  return q;
 }
 public CorrectedCaptureActorGate.Profile retainedGear(class_3218 w,class_3222 p,int tick,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write){
  if(w!=world||p==null||plan==null||!"GEAR".equals(plan.lane())||!Stage33RetainedCaptureProfile.exactPlan(server,w,p,tick,fence,plan,write))return null;
  var a=earned.retainedGearBinding(w,p,tick,plan,write);var b=early.retainedGear(w,p,tick,plan,write);if(a!=null&&b!=null)return null;var q=a!=null?a:b;
  return q==null||q.nativeProfile()==null||!q.nativeProfile().gearOnly()||!q.nativeProfile().correctedSelected()||q.nativeProfile().originOnly()!=(a==null)||!q.nativeProfile().current(server,w,p,q.admittedSession(),q.life(),q.combatProfile(),q.room(),tick)?null:q;
 }
 /** Claimed exact signature plan only; no ordinary gear/capture/current
  * fallback. The independent bond authority still has to join this profile. */
 public CorrectedCaptureActorGate.Profile retainedSignature(class_3218 w,class_3222 p,int tick,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write){
  if(w!=world||p==null||plan==null||write==null||!"SIGNATURE_CRAFT".equals(plan.lane())||!Stage33RetainedCaptureProfile.exactPlan(server,w,p,tick,fence,plan,write))return null;
  var a=earned.retainedSignatureBinding(w,p,tick,plan,write);var b=early.retainedSignature(w,p,tick,plan,write);
  if(a!=null&&b!=null)return null;var q=a!=null?a:b;
  return q==null||q.nativeProfile()==null||!q.nativeProfile().signatureOnly()||!q.nativeProfile().correctedSelected()||q.nativeProfile().role()!=3||q.nativeProfile().level()<3||q.nativeProfile().originOnly()!=(a==null)||!q.nativeProfile().current(server,w,p,q.admittedSession(),q.life(),q.combatProfile(),q.room(),tick)?null:q;
 }

}
