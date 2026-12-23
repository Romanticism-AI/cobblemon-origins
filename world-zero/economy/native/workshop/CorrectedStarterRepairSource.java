package origins.workshop;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import origins.nativeproof.CorrectedOriginPrivateAdmission;
import origins.qa.lifecycle.*;
/** Articuno first paid repair kit; FIELD origin and actual worn tool, not a
 * legacy tutorial score. Separate worker owns earned grade debits. */
final class CorrectedStarterRepairSource implements CorrectedStarterKitCommonHost.Independent{
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedOwnerCoordinatorCache coordinator;private final CorrectedOriginPrivateAdmission origin;private final CorrectedStarterCustodyCache custody;private final AttachmentType<CorrectedStarterToolReceipt.Mark> issue;
 CorrectedStarterRepairSource(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOwnerCoordinatorCache c,CorrectedOriginPrivateAdmission o,CorrectedStarterCustodyCache stocks,AttachmentType<CorrectedStarterToolReceipt.Mark> i){
  if(s==null||w==null||f==null||c==null||o==null||stocks==null||!CorrectedStarterToolReceipt.descriptor(i)||!f.accepts(s,f.scope())||w.method_8503()!=s)throw new IllegalArgumentException("exact actual first repair source");
  server=s;world=w;fence=f;coordinator=c;origin=o;custody=stocks;issue=i;
 }
 @Override public String exactApprovedRuntime(class_3218 w,class_3222 p){return w==world&&fence.accepts(server,fence.scope())&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,w,p)?fence.scope().runtime():null;}
 @Override public Path directory(class_3218 w){return w==world&&fence.accepts(server,fence.scope())?server.method_27050(class_5218.field_24182).toAbsolutePath().normalize():null;}
 private CorrectedStarterCustodyCache.Head exact(class_3218 w,class_3222 p,CorrectedOriginPrivateAdmission.ReleasedProfile profile){
  try{
   if(profile==null||exactApprovedRuntime(w,p)==null||!(p instanceof AttachmentTarget at)||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||!CorrectedStarterKitWriter.oldOff(w)||!WorkshopAdmission.exactCourt(w,WorkshopAdmission.Realm.ARTICUNO)||!CorrectedStarterKitWriter.near(WorkshopAdmission.Realm.ARTICUNO,p.method_23317(),p.method_23318(),p.method_23321())||NativeGatherCallback.score(w,p,"owz_realm")!=1||NativeGatherCallback.score(w,p,"owpa_home")!=1||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
   var d=profile.proof().fields();if(!"FIELD".equals(d.get("phase"))||!"articuno".equals(d.get("realm"))||!p.method_5667().toString().replace("-","").equals(d.get("actor"))||!p.method_45163().comp_1085().toString().replace("-","").equals(d.get("session"))||!NativeCaptureStockReceipt.hash(profile.receiptSha()))return null;
   var h=custody.head(p.method_5667(),w.method_8510());var m=at.getAttached(issue);if(h==null||h.realm()!=1||h.uses()>3||h.stock().stream().mapToInt(Integer::intValue).sum()<2||!CorrectedStarterWearProjection.current(w,p,1,h.uses(),false)||!CorrectedStarterToolReceipt.valid(m)||!h.serial().toString().equals(m.identity().serial())||!h.owner().toString().equals(m.identity().owner())||!h.issueSha().equals(FinalPhysicalStageScope.digest(CorrectedStarterToolReceipt.wire(m,h.issueFileSha()))))return null;
   var inv=CorrectedRecurringToolWriter.inventory(p);var cells=WorkshopNativeProjection.read(inv,w.method_30349());int sel=p.method_31548().field_7545,total=0;for(var item:inv)if(CorrectedStarterToolReceipt.anyStarter(item))total+=item.method_7947();
   return total==1&&sel>=0&&sel<=8&&cells!=null&&new WorkshopNativeProjection.Cell(h.toolSha(),1,null,null).equals(cells.get(sel))?h:null;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 CorrectedProfessionNativeTransport.RepairWitness request(class_3218 w,class_3222 p,String lane,int grade,boolean residual){
  if(p==null||fence.frozen(p.method_5667())||!"STARTER_REPAIR_CRAFT".equals(lane)||grade!=0||residual)return null;
  var profile=origin.currentProfile(p);return exact(w,p,profile)==null?null:new CorrectedProfessionNativeTransport.RepairWitness(p.method_45163().comp_1085(),1,profile.receiptSha(),null,null,0,false);
 }
 private boolean paid(class_3218 w,class_3222 p,CorrectedStarterKitWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){
  try{if(t==null||p==null||!CorrectedStarterKitWriter.exact(t)||!Objects.equals(runtime,exactApprovedRuntime(w,p)))return false;
   var i=t.mark().identity();var e=t.mark().evidence();var plan=token==null?coordinator.activePlan(p.method_5667(),UUID.fromString(i.nonce()),"STARTED"):token.plan();
   if(plan==null||!"STARTER_REPAIR_CRAFT".equals(plan.lane())||!plan.nonce().toString().equals(i.nonce())||!plan.intent().equals(i.intent())||!plan.session().toString().equals(i.session()))return false;
   var profile=token==null?origin.retainedProfile(p,e.fieldProof(),plan):origin.retainedProfile(p,e.fieldProof(),token);var h=exact(w,p,profile);
   return h!=null&&p.method_31548().field_7545==e.selected()&&h.serial().toString().equals(i.serial())&&h.toolSha().equals(e.toolSha())&&h.issueSha().equals(e.issueSha())&&h.uses()==e.wear()&&h.stock().equals(e.stockBefore());
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedStarterKitWriter.Ticket t,String runtime){return paid(w,p,t,runtime,null);}
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedStarterKitWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){return token!=null&&fence.stillFrozen(token)&&paid(w,p,t,runtime,token);}
}
