package origins.workshop;
import java.util.*;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import origins.nativeproof.CorrectedOriginPrivateAdmission;
import origins.qa.lifecycle.*;
/** Concrete post-PAID Workshop source for independently earned regional
 * Stormfern Wrap / Blackglass Rivet. No old recipe writer, class score-only
 * gate, generated commercial credit or bypass of shared owner fence. */
final class CorrectedWorkshopNativeSource implements CorrectedWorkshopCommonHost.Independent {
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedOwnerCoordinatorCache coordinator;
 private final CorrectedOriginPrivateAdmission origin;private final CorrectedStarterCustodyCache custody;private final AttachmentType<CorrectedStarterToolReceipt.Mark> issue;
 CorrectedWorkshopNativeSource(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOwnerCoordinatorCache coordinator,CorrectedOriginPrivateAdmission origin,CorrectedStarterCustodyCache custody,AttachmentType<CorrectedStarterToolReceipt.Mark> type){
  if(s==null||w==null||f==null||coordinator==null||origin==null||custody==null||!CorrectedStarterToolReceipt.descriptor(type)||!f.accepts(s,f.scope())||w.method_8503()!=s)throw new IllegalArgumentException("exact actual post-PAID native Workshop source");
  server=s;world=w;fence=f;this.coordinator=coordinator;this.origin=origin;this.custody=custody;issue=type;
 }
 @Override public String exactApprovedRuntime(class_3218 w,class_3222 p){return w==world&&fence.accepts(server,fence.scope())&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,w,p)?fence.scope().runtime():null;}
 @Override public Path directory(class_3218 w){return w==world&&fence.accepts(server,fence.scope())?server.method_27050(class_5218.field_24182).toAbsolutePath().normalize():null;}
 private CorrectedProfessionNativeTransport.WorkshopWitness observe(class_3218 w,class_3222 p,String recipe,int grade,CorrectedOriginPrivateAdmission.ReleasedProfile profile){
  try{
   if(profile==null||!Set.of("stormfern_wrap","blackglass_rivet").contains(recipe)||grade<1||grade>3||exactApprovedRuntime(w,p)==null||!(p instanceof AttachmentTarget at)||!p.method_24828()||!CorrectedWorkshopPaidWriter.oldOff(w)||p.field_7512!=p.field_7498||!p.field_7512.method_34255().method_7960()||p.method_6115()||p.method_5765())return null;
   var f=profile.proof().fields();UUID session=p.method_45163().comp_1085();String realm=recipe.equals("stormfern_wrap")?"zapdos":"moltres";int realmId=realm.equals("zapdos")?2:3;
   if(!p.method_5667().toString().replace("-","").equals(f.get("actor"))||!session.toString().replace("-","").equals(f.get("session"))||!"PAID".equals(f.get("phase"))||!realm.equals(f.get("realm"))||!NativeCaptureStockReceipt.hash(profile.receiptSha())||!(f.get("observed") instanceof Number n)||n.longValue()!=w.method_8510())return null;
   var court=WorkshopAdmission.Realm.values()[realmId-1];if(!WorkshopAdmission.exactCourt(w,court)||!WorkshopAdmission.near(court,p.method_23317(),p.method_23318(),p.method_23321())||NativeGatherCallback.score(w,p,"owz_realm")!=realmId||NativeGatherCallback.score(w,p,"owpa_home")!=realmId||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
   var head=custody.head(p.method_5667(),w.method_8510());var issued=at.getAttached(issue);
   if(head==null||head.realm()!=realmId||!CorrectedStarterToolReceipt.valid(issued)||!head.issueSha().equals(FinalPhysicalStageScope.digest(CorrectedStarterToolReceipt.wire(issued,head.issueFileSha())))||!issued.identity().owner().equals(p.method_5667().toString())||!issued.identity().world().equals(fence.scope().world().toString())||!issued.identity().deployment().equals(fence.scope().deployment().toString())||!CorrectedStarterWearProjection.current(w,p,realmId,head.uses(),false))return null;
   // Native inventory must still contain exactly one actual owner-bound paid tool.
   var inv=CorrectedRecurringToolWriter.inventory(p);int count=0;for(var item:inv)if(CorrectedStarterToolReceipt.anyStarter(item))count+=item.method_7947();var cells=WorkshopNativeProjection.read(inv,w.method_30349());
   if(count!=1||cells==null||!cells.contains(new WorkshopNativeProjection.Cell(head.toolSha(),1,null,null)))return null;
   var sc=fence.scope();var station=new TreeMap<String,Object>();station.put("domain","ORIGINS-CORRECTED-POST-PAID-WORKSHOP-COURT-V1");station.put("world",sc.world().toString());station.put("deployment",sc.deployment().toString());station.put("stage",sc.stage());station.put("geometry",sc.geometry());station.put("packset",sc.packset());station.put("owner",p.method_5667().toString());station.put("session",session.toString());station.put("originReceipt",profile.receiptSha());station.put("realm",realm);station.put("recipe",recipe);station.put("grade",grade);station.put("issuedReceipt",head.issueSha());station.put("wear",head.uses());station.put("court",List.of(court.x,court.y,court.z,court.block));
   String stationSha=FinalPhysicalStageScope.digest(new com.google.gson.Gson().toJson(station).getBytes(StandardCharsets.US_ASCII));
   return new CorrectedProfessionNativeTransport.WorkshopWitness(session,realm,recipe,grade,profile.receiptSha(),stationSha,head.uses());
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 CorrectedProfessionNativeTransport.WorkshopWitness request(class_3218 w,class_3222 p,String recipe,int grade){return p==null||fence.frozen(p.method_5667())?null:observe(w,p,recipe,grade,origin.currentProfile(p));}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedWorkshopPaidWriter.Ticket t,String runtime){
  if(t==null||t.witness()==null||p==null||!CorrectedWorkshopPaidWriter.exact(t)||!Objects.equals(runtime,exactApprovedRuntime(w,p)))return false;
  var i=t.mark().identity();var plan=coordinator.activePlan(p.method_5667(),UUID.fromString(i.nonce()),"STARTED");if(plan==null||!plan.intent().equals(i.intent()))return false;
  return t.witness().equals(observe(w,p,i.recipe(),i.grade(),origin.retainedProfile(p,t.witness().originReceipt(),plan)));
 }
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedWorkshopPaidWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){
  if(t==null||t.witness()==null||token==null||p==null||!fence.stillFrozen(token)||!CorrectedWorkshopPaidWriter.exact(t)||!Objects.equals(runtime,exactApprovedRuntime(w,p)))return false;
  var i=t.mark().identity();if(!token.plan().nonce().toString().equals(i.nonce())||!token.plan().intent().equals(i.intent()))return false;
  return t.witness().equals(observe(w,p,i.recipe(),i.grade(),origin.retainedProfile(p,t.witness().originReceipt(),token)));
 }
}
