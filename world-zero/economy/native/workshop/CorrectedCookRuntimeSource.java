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
/** Actual paid Cook court + independently released per-grade Food custody. */
final class CorrectedCookRuntimeSource implements CorrectedCookCommonHost.Independent{
 private record Auth(String original,String current,boolean earned,int realm){}
 private record Retained(Auth auth,CorrectedCookRuntimeCache.Owner row,CorrectedProfessionNativeTransport.CookWitness witness,long tick){}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedOwnerCoordinatorCache coordinator;private final CorrectedOriginPrivateAdmission origin;private final CorrectedCharacterTalentUnit character;private final CorrectedCookRuntimeCache cache;
 private final Map<UUID,Retained> retained=new HashMap<>();
 CorrectedCookRuntimeSource(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOwnerCoordinatorCache coord,CorrectedOriginPrivateAdmission o,CorrectedCharacterTalentUnit ch,CorrectedCookRuntimeCache c){
  if(s==null||w==null||f==null||coord==null||o==null||ch==null||c==null||!f.accepts(s,f.scope())||w.method_8503()!=s)throw new IllegalArgumentException("exact actual Cook source");server=s;world=w;fence=f;coordinator=coord;origin=o;character=ch;cache=c;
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
 private CorrectedProfessionNativeTransport.CookWitness witness(class_3218 w,class_3222 p,int realm,int grade,Auth a,CorrectedCookRuntimeCache.Owner row){
  if(a==null||row==null||realm!=a.realm()||realm<1||realm>3||grade<1||grade>3||exactApprovedRuntime(w,p)==null||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||!CorrectedCookPaidWriter.oldOff(w)||p.field_7512!=p.field_7498||!p.field_7512.method_34255().method_7960()||p.method_6115()||p.method_5765())return null;
  var court=WorkshopAdmission.Realm.values()[realm-1];var recipe=CorrectedCookPaidReceipt.RECIPES.get(realm*10+grade);
  if(recipe==null||row.count(realm,grade)<recipe.cost()||!WorkshopAdmission.exactCourt(w,court)||!CorrectedCookPaidWriter.near(court,p.method_23317(),p.method_23318(),p.method_23321())||NativeGatherCallback.score(w,p,"owz_realm")!=realm||NativeGatherCallback.score(w,p,"owpa_home")!=realm||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
  var cells=WorkshopNativeProjection.read(CorrectedRecurringToolWriter.inventory(p),w.method_30349());if(cells==null||!cells.subList(0,36).contains(new WorkshopNativeProjection.Cell(WorkshopNativeProjection.digest(recipe.raw()),recipe.cost(),null,null)))return null;
  var s=fence.scope();var v=new TreeMap<String,Object>();v.put("domain","ORIGINS-CORRECTED-NATIVE-COOK-COURT-V1");v.put("stage",s.stage());v.put("geometry",s.geometry());v.put("packset",s.packset());v.put("owner",p.method_5667().toString());v.put("world",s.world().toString());v.put("deployment",s.deployment().toString());v.put("session",p.method_45163().comp_1085().toString());v.put("origin",a.original());v.put("profile",a.current());v.put("realm",realm);v.put("grade",grade);v.put("court",List.of(court.x,court.y,court.z,court.block));v.put("cookRevision",row.revision());String station=FinalPhysicalStageScope.digest(new Gson().toJson(v).getBytes(java.nio.charset.StandardCharsets.US_ASCII));
  return new CorrectedProfessionNativeTransport.CookWitness(p.method_45163().comp_1085(),realm,grade,row.custody(),station,a.current());
 }
 CorrectedProfessionNativeTransport.CookWitness request(class_3218 w,class_3222 p,int realm,int grade){
  if(w!=world||p==null||fence.frozen(p.method_5667()))return null;
  try{var a=fresh(p);var row=cache.owner(p.method_5667(),w.method_8510());var out=witness(w,p,realm,grade,a,row);if(out==null)return null;
   retained.entrySet().removeIf(e->!fence.frozen(e.getKey())&&w.method_8510()>=e.getValue().tick()&&w.method_8510()-e.getValue().tick()>60);if(retained.size()>=64&&!retained.containsKey(p.method_5667()))return null;retained.put(p.method_5667(),new Retained(a,row,out,w.method_8510()));return out;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 static String gate(CorrectedProfessionNativeTransport.CookWitness w,CorrectedOwnerPermit.Plan p){
  var q=new JsonObject();q.addProperty("owner",p.owner().toString());q.addProperty("world",p.world().toString());q.addProperty("session",p.session().toString());q.addProperty("nonce",p.nonce().toString());q.addProperty("tick",p.observed());q.addProperty("realm",w.realm());q.addProperty("quality",w.quality());
  var g=new JsonObject();g.add("request",q);g.addProperty("custody_sha",w.custodySha());g.addProperty("station_sha",w.stationSha());g.addProperty("profile_sha",w.profileSha());for(String k:List.of("authenticated","old_writers_off","earned_native_source"))g.addProperty(k,true);
  return FinalPhysicalStageScope.digest(CorrectedFrostironCommercialReceipt.canonical(g));
 }
 private boolean paid(class_3218 w,class_3222 p,CorrectedCookPaidWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){
  try{if(w!=world||p==null||t==null||t.witness()==null||!CorrectedCookPaidWriter.exact(t)||!Objects.equals(runtime,exactApprovedRuntime(w,p)))return false;var i=t.mark().identity();var r=retained.get(p.method_5667());if(r==null||!r.witness().equals(t.witness()))return false;
   var plan=token==null?coordinator.activePlan(p.method_5667(),UUID.fromString(i.nonce()),"STARTED"):token.plan();if(plan==null||!"COOK".equals(plan.lane())||plan.observed()!=r.tick()||!plan.nonce().toString().equals(i.nonce())||!plan.intent().equals(i.intent())||!plan.session().equals(r.witness().session()))return false;
   var a=r.auth().earned()?earned(p,character.retainedEarnedProof(w,p,plan,token),r.auth().original()):original(p,token==null?origin.retainedProfile(p,r.auth().original(),plan):origin.retainedProfile(p,r.auth().original(),token));var row=r.row();
   return r.auth().equals(a)&&r.witness().equals(witness(w,p,i.realm(),i.quality(),a,row))&&gate(r.witness(),plan).equals(t.mark().gateSha())&&i.revision()==row.revision()+1&&Objects.equals(i.priorNonce(),row.prior()==null?"":row.prior())&&t.mark().before().equals(row.progress())&&p.method_31548().field_7545==t.mark().selected();
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedCookPaidWriter.Ticket t,String runtime){return paid(w,p,t,runtime,null);}
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedCookPaidWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){return token!=null&&fence.stillFrozen(token)&&paid(w,p,t,runtime,token);}
}
