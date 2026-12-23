package origins.workshop;
import java.util.*;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.*;
/** Concrete starter issuing source from independently released ORIGIN
 * native profile and actual canonical court. No scoreboard-only class,
 * no legacy issued tag conversion, no unrelated profession authority. */
final class CorrectedStarterProvisionHost implements CorrectedProfessionNativeTransport.Host,CorrectedStarterToolCommonHost.Independent,CorrectedWorkshopCommonHost.Independent {
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;
 private final CorrectedOriginPrivateAdmission origin;private final Path dir;private CorrectedWorkshopNativeSource workshop;private final CorrectedOwnerCoordinatorCache cache;
 CorrectedStarterProvisionHost(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOriginPrivateAdmission origin,CorrectedOwnerCoordinatorCache cache){
  if(s==null||w==null||f==null||origin==null||cache==null||!s.method_18854()||w.method_8503()!=s||!f.accepts(s,f.scope()))throw new IllegalArgumentException("exact active Woodland starter source");
  server=s;world=w;fence=f;this.origin=origin;this.cache=cache;dir=s.method_27050(class_5218.field_24182).toAbsolutePath().normalize();
  if(!"playerdata".equals(dir.getFileName().toString()))throw new IllegalArgumentException("exact actual player data directory");
 }
 @Override public boolean retainedActualSession(class_3218 w,class_3222 p,UUID session){return w==world&&fence.accepts(server,fence.scope())&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,w,p)&&session!=null&&session.equals(p.method_45163().comp_1085());}
 @Override public Path playerData(class_3218 w){return w==world&&fence.accepts(server,fence.scope())?dir:null;}
 @Override public Path directory(class_3218 w){return playerData(w);}
 @Override public String exactApprovedRuntime(class_3218 w,class_3222 p){return p!=null&&p.method_45163()!=null&&retainedActualSession(w,p,p.method_45163().comp_1085())?fence.scope().runtime():null;}
 @Override public CorrectedProfessionNativeTransport.RepairWitness independentlyVerifiedRepair(class_3218 w,class_3222 p,String lane,int grade,boolean residual){return null;}
 private CorrectedProfessionNativeTransport.IssueWitness issue(class_3218 w,class_3222 player,CorrectedOriginPrivateAdmission.ReleasedProfile profile){
  try{
   if(profile==null||player==null||player.method_45163()==null||!retainedActualSession(w,player,player.method_45163().comp_1085())||!NativeCaptureStockReceipt.hash(profile.receiptSha()))return null;
   var f=profile.proof().fields();UUID session=player.method_45163().comp_1085();String owner=player.method_5667().toString().replace("-","");
   if(!owner.equals(f.get("actor"))||!session.toString().replace("-","").equals(f.get("session"))||!Set.of("CLASS","MOUTH","FIELD","PAID").contains(f.get("phase"))||!(f.get("role") instanceof Number role)||role.intValue()<1||role.intValue()>6||!(f.get("nativeProfileSha") instanceof String psha)||!NativeCaptureStockReceipt.hash(psha)||!(f.get("observed") instanceof Number tick)||tick.longValue()!=w.method_8510())return null;
   int realm=List.of("articuno","zapdos","moltres").indexOf(f.get("realm"))+1;if(realm<1)return null;
   var court=WorkshopAdmission.Realm.values()[realm-1];
   if(!WorkshopAdmission.exactCourt(w,court)||!CorrectedStarterToolWriter.near(court,player.method_23317(),player.method_23318(),player.method_23321())||NativeGatherCallback.score(w,player,"owz_realm")!=realm||NativeGatherCallback.score(w,player,"owpa_home")!=realm||NativeGatherCallback.score(w,player,"owz_entry_safe")!=0||!player.method_24828()||!CorrectedStarterToolWriter.oldOff(w))return null;
   // Stable single issuer identity, independent released origin receipt and
   // exact canonical issuer/court. Does not vary with request tick or slot.
   var sc=fence.scope();
   var b=new TreeMap<String,Object>();b.put("domain","ORIGINS-CORRECTED-STARTER-ISSUER-WITNESS-V1");b.put("stage",sc.stage());b.put("geometry",sc.geometry());b.put("packset",sc.packset());b.put("world",sc.world().toString());b.put("deployment",sc.deployment().toString());b.put("owner",player.method_5667().toString());b.put("realm",realm);b.put("role",role.intValue());b.put("originReceipt",profile.receiptSha());b.put("issuer",CorrectedStarterToolReceipt.ISSUER);
   String witness=FinalPhysicalStageScope.digest(new com.google.gson.Gson().toJson(b).getBytes(StandardCharsets.US_ASCII));
   return new CorrectedProfessionNativeTransport.IssueWitness(session,realm,role.intValue(),profile.receiptSha(),witness);
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 @Override public CorrectedProfessionNativeTransport.IssueWitness independentlyVerifiedStarterClassCourt(class_3218 w,class_3222 p){
  return p!=null&&!fence.frozen(p.method_5667())?issue(w,p,origin.currentProfile(p)):null;
 }
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedStarterToolWriter.Ticket ticket,String runtime){
  try{
   if(ticket==null||!CorrectedStarterToolWriter.exact(ticket)||!Objects.equals(runtime,exactApprovedRuntime(w,p)))return false;
   var m=ticket.mark();var i=m.identity();var e=m.evidence();
   var plan=cache.activePlan(p.method_5667(),UUID.fromString(i.nonce()),"STARTED");if(plan==null)return false;
   var now=issue(w,p,origin.retainedProfile(p,e.originClassProof(),plan));
   return now!=null&&now.session().toString().equals(i.session())&&p.method_5667().toString().equals(i.owner())&&now.realm()==e.realm()&&now.role()==e.role()&&now.originClassProof().equals(e.originClassProof())&&now.issuerWitness().equals(e.issuerWitness())&&fence.frozen(p.method_5667())&&m.scope().source().equals("5ee64492d5ad3d50c93c2df1ce9f3fe84cebbe89fc7a119e58b072b372b25173");
  }catch(RuntimeException|LinkageError refused){return false;}
 }
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedStarterToolWriter.Ticket ticket,String runtime,CorrectedNativeOwnerFence.WriteToken token){
  try{
   if(ticket==null||token==null||!fence.stillFrozen(token)||!CorrectedStarterToolWriter.exact(ticket)||!Objects.equals(runtime,exactApprovedRuntime(w,p)))return false;
   var m=ticket.mark();var i=m.identity();var e=m.evidence();var plan=token.plan();
   var now=issue(w,p,origin.retainedProfile(p,e.originClassProof(),token));
   return now!=null&&plan.nonce().toString().equals(i.nonce())&&plan.intent().equals(i.intent())&&now.session().toString().equals(i.session())&&p.method_5667().toString().equals(i.owner())&&now.realm()==e.realm()&&now.role()==e.role()&&now.originClassProof().equals(e.originClassProof())&&now.issuerWitness().equals(e.issuerWitness())&&m.scope().source().equals("5ee64492d5ad3d50c93c2df1ce9f3fe84cebbe89fc7a119e58b072b372b25173");
  }catch(RuntimeException|LinkageError refused){return false;}
 }

 boolean workshopBound(){return workshop!=null;}
 boolean bindWorkshop(CorrectedWorkshopNativeSource source){if(workshop!=null||source==null)return false;workshop=source;return true;}
 @Override public CorrectedProfessionNativeTransport.WorkshopWitness independentlyVerifiedWorkshop(class_3218 w,class_3222 p,String recipe,int grade){return workshop==null?null:workshop.request(w,p,recipe,grade);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedWorkshopPaidWriter.Ticket t,String runtime){return workshop!=null&&workshop.exactStageGateAndSource(w,p,t,runtime);}
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedWorkshopPaidWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){return workshop!=null&&workshop.exactStageGateAndSourceAfterClaim(w,p,t,runtime,token);}

}
