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
/** Actual paid Brace court + independently released per-grade Food custody. */
final class CorrectedBraceRuntimeSource implements CorrectedFrostironBraceCommonHost.Independent{
 private record Auth(String original,String current,boolean earned,int realm){}
 private record Retained(Auth auth,CorrectedBraceRuntimeCache.Owner row,CorrectedProfessionNativeTransport.RepairWitness witness,long tick){}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedOwnerCoordinatorCache coordinator;private final CorrectedOriginPrivateAdmission origin;private final CorrectedCharacterTalentUnit character;private final CorrectedBraceRuntimeCache cache;
 private final Map<UUID,Retained> retained=new HashMap<>();
 CorrectedBraceRuntimeSource(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOwnerCoordinatorCache coord,CorrectedOriginPrivateAdmission o,CorrectedCharacterTalentUnit ch,CorrectedBraceRuntimeCache c){
  if(s==null||w==null||f==null||coord==null||o==null||ch==null||c==null||!f.accepts(s,f.scope())||w.method_8503()!=s)throw new IllegalArgumentException("exact actual Brace source");server=s;world=w;fence=f;coordinator=coord;origin=o;character=ch;cache=c;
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
 private CorrectedProfessionNativeTransport.RepairWitness witness(class_3218 w,class_3222 p,int grade,Auth a,CorrectedBraceRuntimeCache.Owner row){
  if(a==null||a.realm()!=1||row==null||grade<1||grade>3||row.practice()<new int[]{0,1,3}[grade-1]||row.grade(grade)==null||row.grade(grade).commercial()==null||row.grade(grade).timber()==null||exactApprovedRuntime(w,p)==null||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||!CorrectedStarterHarvestWriter.oldOff(w)||!CorrectedWorkshopPaidWriter.oldOff(w)||p.field_7512!=p.field_7498||!p.field_7512.method_34255().method_7960()||p.method_6115()||p.method_5765()||!WorkshopAdmission.exactCourt(w,WorkshopAdmission.Realm.ARTICUNO)||!WorkshopAdmission.near(WorkshopAdmission.Realm.ARTICUNO,p.method_23317(),p.method_23318(),p.method_23321())||NativeGatherCallback.score(w,p,"owz_realm")!=1||NativeGatherCallback.score(w,p,"owpa_home")!=1||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
  var inv=WorkshopNativeProjection.read(CorrectedRecurringToolWriter.inventory(p),w.method_30349());if(inv==null||!inv.subList(0,36).contains(null))return null;boolean timber=false,ingot=false;for(var c:inv){if(c==null)continue;if("frostpine_timber".equals(c.key())&&Objects.equals(c.grade(),grade))timber=true;if("frostiron_ingot".equals(c.key())&&Objects.equals(c.grade(),grade))ingot=true;}if(!timber||!ingot)return null;
  return new CorrectedProfessionNativeTransport.RepairWitness(p.method_45163().comp_1085(),1,a.current(),row.grade(grade).commercial(),row.grade(grade).timber(),grade,false);
 }
 CorrectedProfessionNativeTransport.RepairWitness request(class_3218 w,class_3222 p,int grade){
  if(w!=world||p==null||fence.frozen(p.method_5667()))return null;try{var a=fresh(p);var row=cache.owner(p.method_5667(),w.method_8510());var proof=witness(w,p,grade,a,row);if(proof==null)return null;retained.entrySet().removeIf(e->!fence.frozen(e.getKey())&&w.method_8510()>=e.getValue().tick()&&w.method_8510()-e.getValue().tick()>60);if(retained.size()>=64&&!retained.containsKey(p.method_5667()))return null;retained.put(p.method_5667(),new Retained(a,row,proof,w.method_8510()));return proof;}catch(RuntimeException|LinkageError denied){return null;}
 }
 private boolean paid(class_3218 w,class_3222 p,CorrectedFrostironBraceWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken token){
  try{if(w!=world||p==null||!CorrectedFrostironBraceWriter.exact(t)||exactApprovedRuntime(w,p)==null)return false;var m=t.mark().body();var pp=m.getAsJsonObject("plan");var nonce=UUID.fromString(CorrectedFrostironBraceReceipt.s(pp,"nonce"));var r=retained.get(p.method_5667());if(r==null)return false;
   var plan=token==null?coordinator.activePlan(p.method_5667(),nonce,"STARTED"):token.plan();if(plan==null||!"FROSTIRON_BRACE".equals(plan.lane())||!plan.nonce().equals(nonce)||plan.observed()!=r.tick()||!plan.session().equals(r.witness().session())||!plan.intent().equals(CorrectedFrostironBraceReceipt.s(pp,"intent")))return false;
   var a=r.auth().earned()?earned(p,character.retainedEarnedProof(w,p,plan,token),r.auth().original()):original(p,token==null?origin.retainedProfile(p,r.auth().original(),plan):origin.retainedProfile(p,r.auth().original(),token));var row=r.row();int grade=CorrectedFrostironBraceReceipt.n(m,"grade");return r.auth().equals(a)&&r.witness().equals(witness(w,p,grade,a,row))&&r.witness().partSha().equals(CorrectedFrostironBraceReceipt.s(m,"commercialProof"))&&r.witness().partIssue().equals(CorrectedFrostironBraceReceipt.s(m,"timberProof"))&&row.practice()==CorrectedFrostironBraceReceipt.n(m,"practiceBefore")&&row.xp()==CorrectedFrostironBraceReceipt.n(m,"xpBefore")&&p.method_31548().field_7545==CorrectedFrostironBraceReceipt.n(m,"selected")&&(row.prior()==null?t.prior()==null:t.prior()!=null&&row.prior().equals(CorrectedFrostironBraceReceipt.s(t.prior().body().getAsJsonObject("plan"),"nonce")));
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 @Override public boolean exactPaidCommercialAndTimber(class_3218 w,class_3222 p,CorrectedFrostironBraceWriter.Ticket t){return paid(w,p,t,null);}
 @Override public boolean exactPaidCommercialAndTimberAfterClaim(class_3218 w,class_3222 p,CorrectedFrostironBraceWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken token){return token!=null&&fence.stillFrozen(token)&&paid(w,p,t,token);}
}
