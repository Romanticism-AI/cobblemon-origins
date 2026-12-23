package origins.workshop;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import origins.nativeproof.CorrectedOriginPrivateAdmission;
import origins.huntxp.CorrectedCharacterTalentUnit;
import origins.huntxp.FiftyCurrentHuntProfileProof;
import origins.qa.lifecycle.*;
/** Current actual regional offhand part and independently settled unspent
 * receipt. During exact shared freeze retain only the original native request
 * and independently revalidate current character/stock/court. */
final class CorrectedRecurringRuntimeSource implements CorrectedRecurringToolCommonHost.Independent{
 private record Auth(String originalReceipt,String currentProfile,boolean earned,String realm){}
 private record Retained(Auth auth,CorrectedRecurringRuntimeCache.Owner row,CorrectedProfessionNativeTransport.RepairWitness witness,String lane,long observed){}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedOwnerCoordinatorCache coordinator;private final CorrectedOriginPrivateAdmission origin;private final CorrectedCharacterTalentUnit character;private final CorrectedStarterCustodyCache custody;private final CorrectedRecurringRuntimeCache cache;private final AttachmentType<CorrectedStarterToolReceipt.Mark> issue;
 private final Map<UUID,Retained> retained=new HashMap<>();
 CorrectedRecurringRuntimeSource(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOwnerCoordinatorCache coord,CorrectedOriginPrivateAdmission o,CorrectedCharacterTalentUnit ch,CorrectedStarterCustodyCache stocks,CorrectedRecurringRuntimeCache c,AttachmentType<CorrectedStarterToolReceipt.Mark> i){
  if(s==null||w==null||f==null||coord==null||o==null||ch==null||stocks==null||c==null||!CorrectedStarterToolReceipt.descriptor(i)||!f.accepts(s,f.scope())||w.method_8503()!=s)throw new IllegalArgumentException("exact actual recurring runtime source");
  server=s;world=w;fence=f;coordinator=coord;origin=o;character=ch;custody=stocks;cache=c;issue=i;
 }
 @Override public String exactApprovedRuntime(class_3218 w,class_3222 p){return w==world&&fence.accepts(server,fence.scope())&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,w,p)?fence.scope().runtime():null;}
 @Override public Path directory(class_3218 w){return w==world&&fence.accepts(server,fence.scope())?server.method_27050(class_5218.field_24182).toAbsolutePath().normalize():null;}
 private Auth auth(class_3222 p,Map<String,Object> fields,String original,boolean earned){
  if(fields==null||!p.method_5667().toString().replace("-","").equals(fields.get("actor"))||!p.method_45163().comp_1085().toString().replace("-","").equals(fields.get("session"))||!(fields.get("observed") instanceof Number tick)||tick.longValue()!=world.method_8510()||!(fields.get("realm") instanceof String realm)||!(fields.get("nativeProfileSha") instanceof String sha)||!NativeCaptureStockReceipt.hash(sha)||!NativeCaptureStockReceipt.hash(original)||(!earned&&!"PAID".equals(fields.get("phase")))||earned&&original.equals(sha))return null;
  return new Auth(original,sha,earned,realm.toLowerCase(Locale.ROOT));
 }
 private Auth original(class_3222 p,CorrectedOriginPrivateAdmission.ReleasedProfile r){return r==null?null:auth(p,r.proof().fields(),r.receiptSha(),false);}
 private Auth earned(class_3222 p,FiftyCurrentHuntProfileProof proof,String prior){
  if(proof==null)return null;
  if(prior==null){var lineage=origin.historicalPaidLineage(p,proof);if(lineage==null||!"PAID".equals(lineage.marker().phase())||!lineage.marker().owner().equals(p.method_5667()))return null;prior=FinalPhysicalStageScope.digest(lineage.payload());}
  return auth(p,proof.fields(),prior,true);
 }
 private Auth fresh(class_3222 p){var a=original(p,origin.currentProfile(p));return a!=null?a:earned(p,character.currentEarnedProof(world,p),null);}
 private boolean exact(class_3218 w,class_3222 p,Auth a,CorrectedRecurringRuntimeCache.Owner r,boolean craft,int grade,boolean residual){
  if(a==null||r==null||exactApprovedRuntime(w,p)==null||!(p instanceof AttachmentTarget at)||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||!CorrectedStarterHarvestWriter.oldOff(w)||!CorrectedWorkshopPaidWriter.oldOff(w)||r.wear()>3||!List.of("articuno","zapdos","moltres").get(r.realm()-1).equals(a.realm()))return false;
  var court=WorkshopAdmission.Realm.values()[r.realm()-1];if(!WorkshopAdmission.exactCourt(w,court)||!WorkshopAdmission.near(court,p.method_23317(),p.method_23318(),p.method_23321())||NativeGatherCallback.score(w,p,"owz_realm")!=r.realm()||NativeGatherCallback.score(w,p,"owpa_home")!=r.realm()||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return false;
  var h=custody.head(p.method_5667(),w.method_8510());var m=at.getAttached(issue);
  if(h==null||h.realm()!=r.realm()||!h.serial().equals(r.serial())||h.uses()!=r.wear()||h.xp()!=r.xp()||h.revision()!=r.revision()||!h.stock().equals(r.stock())||!Objects.equals(h.prior(),r.prior())||!h.toolSha().equals(r.toolSha())||!h.issueSha().equals(r.issueSha())||!CorrectedStarterToolReceipt.valid(m)||!m.identity().owner().equals(p.method_5667().toString())||!m.identity().serial().equals(h.serial().toString())||!r.issueSha().equals(FinalPhysicalStageScope.digest(CorrectedStarterToolReceipt.wire(m,h.issueFileSha())))||!CorrectedStarterWearProjection.current(w,p,r.realm(),r.wear(),false))return false;
  var inv=CorrectedRecurringToolWriter.inventory(p);var cells=WorkshopNativeProjection.read(inv,w.method_30349());int sel=p.method_31548().field_7545,total=0;for(var item:inv)if(CorrectedStarterToolReceipt.anyStarter(item))total+=item.method_7947();
  if(total!=1||sel<0||sel>8||cells==null||!new WorkshopNativeProjection.Cell(h.toolSha(),1,null,null).equals(cells.get(sel)))return false;
  if(craft)return r.realm()==1&&grade==0&&!residual&&r.craft()!=null&&cells.subList(0,36).contains(null);
  var part=r.parts().get(grade);var off=cells.get(40);if(part==null||off==null||!off.digest().equals(part.partSha()))return false;
  if(r.realm()==1){if(grade!=0||residual||off.count()!=1||off.key()!=null||off.grade()!=null)return false;}
  else if(!Objects.equals(off.key(),r.realm()==2?"stormfern_wrap":"cistern_fitting")||!Objects.equals(off.grade(),grade)||r.realm()==2&&residual)return false;
  int gain=r.realm()==1?9:r.realm()==2?6+2*grade:residual?12-r.wear():grade==1?10:12;
  return (!residual||r.realm()==3&&grade>=2&&r.wear()>=1&&r.wear()<=2)&&r.wear()<=12-gain;
 }
 CorrectedProfessionNativeTransport.RepairWitness request(class_3218 w,class_3222 p,String lane,int grade,boolean residual){
  try{if(p==null||fence.frozen(p.method_5667())||!Set.of("TOOL_REPAIR_CRAFT","TOOL_REPAIR_USE").contains(lane))return null;boolean craft=lane.equals("TOOL_REPAIR_CRAFT");var a=fresh(p);var row=cache.owner(p.method_5667(),w.method_8510());if(!exact(w,p,a,row,craft,grade,residual))return null;
   var part=craft?new CorrectedRecurringRuntimeCache.Part(0,WorkshopNativeProjection.digest(CorrectedRecurringToolReceipt.part(1,0)),row.craft()):row.parts().get(grade);var witness=new CorrectedProfessionNativeTransport.RepairWitness(p.method_45163().comp_1085(),row.realm(),null,part.partSha(),part.partIssue(),grade,residual);
   retained.entrySet().removeIf(e->!fence.frozen(e.getKey())&&w.method_8510()>=e.getValue().observed()&&w.method_8510()-e.getValue().observed()>60);if(retained.size()>=64&&!retained.containsKey(p.method_5667()))return null;retained.put(p.method_5667(),new Retained(a,row,witness,lane,w.method_8510()));return witness;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 private boolean paid(class_3218 w,class_3222 p,CorrectedRecurringToolWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken token){
  try{if(w!=world||p==null||t==null||!CorrectedRecurringToolWriter.exact(t))return false;var m=t.mark().body();var scope=m.getAsJsonObject("plan");var r=retained.get(p.method_5667());if(r==null)return false;
   var plan=token==null?coordinator.activePlan(p.method_5667(),UUID.fromString(CorrectedRecurringToolReceipt.s(scope,"nonce")),"STARTED"):token.plan();
   if(plan==null||!plan.lane().equals(r.lane())||plan.observed()!=r.observed()||!plan.intent().equals(CorrectedRecurringToolReceipt.s(scope,"intent"))||!plan.nonce().toString().equals(CorrectedRecurringToolReceipt.s(scope,"nonce"))||!plan.session().equals(r.witness().session()))return false;
   var a=r.auth().earned()?earned(p,character.retainedEarnedProof(w,p,plan,token),r.auth().originalReceipt()):original(p,token==null?origin.retainedProfile(p,r.auth().originalReceipt(),plan):origin.retainedProfile(p,r.auth().originalReceipt(),token));
   var row=r.row();var witness=r.witness();boolean craft=r.lane().equals("TOOL_REPAIR_CRAFT");
   if(!r.auth().equals(a)||!exact(w,p,a,row,craft,witness.grade(),witness.residual())||!row.serial().toString().equals(CorrectedRecurringToolReceipt.s(m,"serial"))||!row.issueSha().equals(CorrectedRecurringToolReceipt.s(m,"issueSha"))||!row.toolSha().equals(CorrectedRecurringToolReceipt.s(m,"toolSha"))||!row.prior().equals(CorrectedRecurringToolReceipt.s(m,"priorHarvest"))||row.revision()!=CorrectedRecurringToolReceipt.l(m,"harvestRevision")||row.wear()!=CorrectedRecurringToolReceipt.n(m,"wearBefore")||row.xp()!=CorrectedRecurringToolReceipt.n(m,"xp")||!witness.partSha().equals(CorrectedRecurringToolReceipt.s(m,"partSha"))||!witness.partIssue().equals(CorrectedRecurringToolReceipt.s(m,"partIssue"))||witness.grade()!=CorrectedRecurringToolReceipt.n(m,"grade")||witness.residual()!=m.get("residual").getAsBoolean()||!row.stock().equals(m.getAsJsonArray("earnedStock").asList().stream().map(com.google.gson.JsonElement::getAsInt).toList()))return false;
   return witness.partIssue().equals(CorrectedRecurringToolReceipt.s(m,"sourceProof"));
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 @Override public boolean exactPaidSourceAndPriorWear(class_3218 w,class_3222 p,CorrectedRecurringToolWriter.Ticket t){return paid(w,p,t,null);}
 @Override public boolean exactPaidSourceAfterClaim(class_3218 w,class_3222 p,CorrectedRecurringToolWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken token){return token!=null&&fence.stillFrozen(token)&&paid(w,p,t,token);}
}
