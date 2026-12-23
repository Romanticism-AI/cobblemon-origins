package origins.workshop;
import java.nio.file.Path;
import java.util.*;
import com.google.gson.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.CorrectedOriginPrivateAdmission;
import origins.huntxp.CorrectedCharacterTalentUnit;
import origins.huntxp.FiftyCurrentHuntProfileProof;
import origins.qa.lifecycle.*;
/** Actual paid Salve court + independently released per-grade Food custody. */
final class CorrectedSalveRuntimeSource implements CorrectedSalveCommonHost.Independent{
 private record Auth(String original,String current,boolean earned,int realm){}
 private record Retained(Auth auth,CorrectedSalveRuntimeCache.Owner row,CorrectedProfessionNativeTransport.SalveWitness witness,long tick,int active,int leaves){}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedOwnerCoordinatorCache coordinator;private final CorrectedOriginPrivateAdmission origin;private final CorrectedCharacterTalentUnit character;private final CorrectedSalveRuntimeCache cache;
 private final origins.fishing.CorrectedMeltwaterPhysicalReview.Custody review;
 private final Map<UUID,Retained> retained=new HashMap<>();
 CorrectedSalveRuntimeSource(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOwnerCoordinatorCache coord,CorrectedOriginPrivateAdmission o,CorrectedCharacterTalentUnit ch,CorrectedSalveRuntimeCache c,origins.fishing.CorrectedMeltwaterPhysicalReview.Custody review){
  if(s==null||w==null||f==null||coord==null||o==null||ch==null||c==null||review==null||!f.accepts(s,f.scope())||w.method_8503()!=s)throw new IllegalArgumentException("exact actual Salve source");server=s;world=w;fence=f;coordinator=coord;origin=o;character=ch;cache=c;this.review=review;
 }
 @Override public String exactApprovedRuntime(class_3218 w,class_3222 p){return w==world&&fence.accepts(server,fence.scope())&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,w,p)?fence.scope().runtime():null;}
 @Override public Path directory(class_3218 w){return w==world&&fence.accepts(server,fence.scope())?server.method_27050(class_5218.field_24182).toAbsolutePath().normalize():null;}
 private Auth auth(class_3222 p,Map<String,Object> f,String original,boolean earned){
  if(f==null||!p.method_5667().toString().replace("-","").equals(f.get("actor"))||!p.method_45163().comp_1085().toString().replace("-","").equals(f.get("session"))||!(f.get("observed") instanceof Number tick)||tick.longValue()!=world.method_8510()||!(f.get("realm") instanceof String realm)||!(f.get("nativeProfileSha") instanceof String sha)||!NativeCaptureStockReceipt.hash(sha)||!NativeCaptureStockReceipt.hash(original)||!earned&&!"PAID".equals(f.get("phase"))||earned&&original.equals(sha))return null;
  int id=List.of("articuno","zapdos","moltres").indexOf(realm.toLowerCase(Locale.ROOT))+1;return id<1?null:new Auth(original,sha,earned,id);
 }
 private Auth original(class_3222 p,CorrectedOriginPrivateAdmission.ReleasedProfile r){return r==null?null:auth(p,r.proof().fields(),r.receiptSha(),false);}
 private Auth earned(class_3222 p,FiftyCurrentHuntProfileProof proof,String old){if(proof==null)return null;if(old==null){var l=origin.historicalPaidLineage(p,proof);if(l==null||!"PAID".equals(l.marker().phase())||!l.marker().owner().equals(p.method_5667()))return null;old=FinalPhysicalStageScope.digest(l.payload());}return auth(p,proof.fields(),old,true);}
 private Auth fresh(class_3222 p){var a=original(p,origin.currentProfile(p));return a!=null?a:earned(p,character.currentEarnedProof(world,p),null);}
 @Override public boolean verifiedCorrectedReview(class_3218 w,String stage,String geometry,String packset,String source,String region,String packet){return w==world&&review.verifiedCorrectedReview(w,stage,geometry,packset,source,region,packet);}
 private CorrectedProfessionNativeTransport.SalveWitness witness(class_3218 w,class_3222 p,int grade,Auth a,CorrectedSalveRuntimeCache.Owner row){
  if(a==null||a.realm()!=1||row==null||grade<1||grade>2||row.count(grade)<1||exactApprovedRuntime(w,p)==null||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||!CorrectedSalveUseWriter.oldOff(w)||p.field_7512!=p.field_7498||!p.field_7512.method_34255().method_7960()||p.method_6115()||p.method_5765()||!origins.fishing.CorrectedMeltwaterPhysicalReview.inspect(w,this)||NativeGatherCallback.score(w,p,"owz_realm")!=1||NativeGatherCallback.score(w,p,"owpa_home")!=1||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
  var recipe=CorrectedAlchemyPaidReceipt.RECIPES.get(10+grade);var cells=WorkshopNativeProjection.read(CorrectedRecurringToolWriter.inventory(p),w.method_30349());if(recipe==null||cells==null||!new WorkshopNativeProjection.Cell(WorkshopNativeProjection.digest(recipe.food()),1,null,null).equals(cells.get(40))||!p.method_6026().isEmpty())return null;
  String key=null;for(String k:List.of("pith_west","pith_south")){var site=CorrectedFoodHarvestReceipt.SITES.get(k);if((int)Math.floor(p.method_23317())==site.sx()&&(int)Math.floor(p.method_23318())==site.sy()&&(int)Math.floor(p.method_23321())==site.sz()&&CorrectedFoodNativeObserver.basicShape(w,site))key=k;}if(key==null)return null;
  var sc=fence.scope();var v=new TreeMap<String,Object>();v.put("domain","ORIGINS-CORRECTED-NATIVE-SALVE-FIELD-V1");v.put("stage",sc.stage());v.put("geometry",sc.geometry());v.put("packset",sc.packset());v.put("owner",p.method_5667().toString());v.put("world",sc.world().toString());v.put("deployment",sc.deployment().toString());v.put("session",p.method_45163().comp_1085().toString());v.put("origin",a.original());v.put("profile",a.current());v.put("realm",1);v.put("grade",grade);v.put("site",key);v.put("salveRevision",row.revision());String station=FinalPhysicalStageScope.digest(CorrectedFrostironCommercialReceipt.canonical(new Gson().toJsonTree(v)));
  return new CorrectedProfessionNativeTransport.SalveWitness(p.method_45163().comp_1085(),grade,key,row.custody(),station,a.current());
 }
 CorrectedProfessionNativeTransport.SalveWitness request(class_3218 w,class_3222 p,int grade){
  if(w!=world||p==null||fence.frozen(p.method_5667()))return null;
  try{var a=fresh(p);var row=cache.owner(p.method_5667(),w.method_8510());var out=witness(w,p,grade,a,row);int active=CorrectedSalveUseWriter.activeTicks(p),leaves=NativeGatherCallback.score(w,p,"owrp_leaves");if(out==null||active<0||active>2147482427||leaves<0||active<row.progress().lastActive()||active+20<row.progress().salveDueActive())return null;
   retained.entrySet().removeIf(e->!fence.frozen(e.getKey())&&w.method_8510()>=e.getValue().tick()&&w.method_8510()-e.getValue().tick()>60);if(retained.size()>=64&&!retained.containsKey(p.method_5667()))return null;retained.put(p.method_5667(),new Retained(a,row,out,w.method_8510(),active,leaves));return out;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 boolean retained(class_3218 w,class_3222 p,CorrectedProfessionNativeTransport.SalveWitness witness,CorrectedOwnerPermit.Plan plan){
  try{if(w!=world||p==null||witness==null||plan==null||!"ALCHEMY_USE".equals(plan.lane())||!plan.owner().equals(p.method_5667())||!plan.session().equals(witness.session()))return false;var r=retained.get(p.method_5667());if(r==null||r.tick()!=plan.observed()||!r.witness().equals(witness))return false;
   var a=r.auth().earned()?earned(p,character.retainedEarnedProof(w,p,plan,null),r.auth().original()):original(p,origin.retainedProfile(p,r.auth().original(),plan));return r.auth().equals(a)&&r.witness().equals(witness(w,p,witness.quality(),a,r.row()));
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 static String gate(CorrectedProfessionNativeTransport.SalveWitness w,CorrectedOwnerPermit.Plan p,long due,int active,int leaves){
  var q=new JsonObject();q.addProperty("owner",p.owner().toString());q.addProperty("world",p.world().toString());q.addProperty("session",p.session().toString());q.addProperty("nonce",p.nonce().toString());q.addProperty("tick",p.observed());q.addProperty("due",due);q.addProperty("realm",1);q.addProperty("quality",w.quality());q.addProperty("site",w.site());q.addProperty("observed_active",active);q.addProperty("active_ticks",active+20);q.addProperty("leave_count",leaves);
  var g=new JsonObject();g.add("request",q);g.addProperty("custody_sha",w.custodySha());g.addProperty("station_sha",w.stationSha());g.addProperty("profile_sha",w.profileSha());for(String k:List.of("authenticated","old_writers_off","earned_native_source"))g.addProperty(k,true);return FinalPhysicalStageScope.digest(CorrectedFrostironCommercialReceipt.canonical(g));
 }
 private boolean paid(class_3218 w,class_3222 p,CorrectedSalveUseWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){
  try{if(w!=world||p==null||!CorrectedSalveUseWriter.exact(t)||!Objects.equals(runtime,exactApprovedRuntime(w,p)))return false;var i=t.mark().identity();var c=t.mark().context();var r=retained.get(p.method_5667());if(r==null||r.tick()!=i.requestTick()||i.tick()!=r.tick()+20||r.active()!=c.observedActive()||c.activeTicks()!=r.active()+20||c.leaveCount()!=r.leaves()||CorrectedSalveUseWriter.activeTicks(p)!=c.activeTicks()||NativeGatherCallback.score(w,p,"owrp_leaves")!=c.leaveCount())return false;
   var plan=token==null?coordinator.activePlan(p.method_5667(),UUID.fromString(i.nonce()),"STARTED"):token.plan();if(plan==null||!"ALCHEMY_USE".equals(plan.lane())||plan.observed()!=r.tick()||!plan.nonce().toString().equals(i.nonce())||!plan.intent().equals(i.intent())||!plan.session().equals(r.witness().session()))return false;
   var a=r.auth().earned()?earned(p,character.retainedEarnedProof(w,p,plan,token),r.auth().original()):original(p,token==null?origin.retainedProfile(p,r.auth().original(),plan):origin.retainedProfile(p,r.auth().original(),token));var row=r.row();
   return r.auth().equals(a)&&r.witness().equals(witness(w,p,c.quality(),a,row))&&gate(r.witness(),plan,i.tick(),r.active(),r.leaves()).equals(t.mark().gateSha())&&i.revision()==row.revision()+1&&Objects.equals(i.priorNonce(),row.prior()==null?"":row.prior())&&t.mark().before().equals(row.progress())&&p.method_31548().field_7545==c.selected();
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedSalveUseWriter.Ticket t,String runtime){return paid(w,p,t,runtime,null);}
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedSalveUseWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){return token!=null&&fence.stillFrozen(token)&&paid(w,p,t,runtime,token);}
}
