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
/** Exact native FOOD source: independently retained original or earned
 * character, actual marker/shape, empty hand or unique issued Stillwing axe,
 * no stock mint or inferred scoreboard authority. */
final class CorrectedFoodRuntimeSource implements CorrectedFoodNativeObserver.Host,CorrectedFoodCommonHost.Independent{
 private record Auth(String original,String nativeProfile,boolean earned,int realm){}
 private record Retained(CorrectedFoodNativeObserver.Seat seat,CorrectedFoodRuntimeCache.Marker marker,CorrectedFoodRuntimeCache.Head head,Auth auth,long tick){}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedOwnerCoordinatorCache coordinator;private final CorrectedOriginPrivateAdmission origin;private final CorrectedCharacterTalentUnit character;private final CorrectedStarterCustodyCache starter;private final CorrectedFoodRuntimeCache cache;private final AttachmentType<CorrectedStarterToolReceipt.Mark> issue;
 private CorrectedResourceMarkerHost marks;private final Map<UUID,Retained> retained=new HashMap<>();
 CorrectedFoodRuntimeSource(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOwnerCoordinatorCache coord,CorrectedOriginPrivateAdmission o,CorrectedCharacterTalentUnit ch,CorrectedStarterCustodyCache st,CorrectedFoodRuntimeCache c,AttachmentType<CorrectedStarterToolReceipt.Mark> i){
  if(s==null||w==null||f==null||coord==null||o==null||ch==null||st==null||c==null||!CorrectedStarterToolReceipt.descriptor(i)||!f.accepts(s,f.scope())||w.method_8503()!=s)throw new IllegalArgumentException("exact actual FOOD runtime source");server=s;world=w;fence=f;coordinator=coord;origin=o;character=ch;starter=st;cache=c;issue=i;
 }
 boolean bindMarkerHost(CorrectedResourceMarkerHost source){if(source==null||marks!=null)return false;marks=source;return true;}
 @Override public CorrectedResourceMarkerHost markerHost(){return marks;}
 @Override public String exactApprovedRuntime(class_3218 w,class_3222 p){return w==world&&fence.accepts(server,fence.scope())&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,w,p)?fence.scope().runtime():null;}
 @Override public Path directory(class_3218 w){return w==world&&fence.accepts(server,fence.scope())?server.method_27050(class_5218.field_24182).toAbsolutePath().normalize():null;}
 private Auth auth(class_3222 p,Map<String,Object> f,String original,boolean earned){
  if(f==null||!p.method_5667().toString().replace("-","").equals(f.get("actor"))||!p.method_45163().comp_1085().toString().replace("-","").equals(f.get("session"))||!(f.get("observed") instanceof Number tick)||tick.longValue()!=world.method_8510()||!(f.get("realm") instanceof String realm)||!(f.get("nativeProfileSha") instanceof String sha)||!NativeCaptureStockReceipt.hash(sha)||!NativeCaptureStockReceipt.hash(original)||!earned&&!Set.of("CLASS","FIELD","PAID").contains(f.get("phase"))||earned&&original.equals(sha))return null;
  int id=List.of("articuno","zapdos","moltres").indexOf(realm.toLowerCase(Locale.ROOT))+1;return id<1?null:new Auth(original,sha,earned,id);
 }
 private Auth original(class_3222 p,CorrectedOriginPrivateAdmission.ReleasedProfile r){return r==null?null:auth(p,r.proof().fields(),r.receiptSha(),false);}
 private Auth earned(class_3222 p,FiftyCurrentHuntProfileProof proof,String old){
  if(proof==null)return null;if(old==null){var line=origin.historicalPaidLineage(p,proof);if(line==null||!"PAID".equals(line.marker().phase())||!line.marker().owner().equals(p.method_5667()))return null;old=FinalPhysicalStageScope.digest(line.payload());}
  return auth(p,proof.fields(),old,true);
 }
 private Auth fresh(class_3222 p){var a=original(p,origin.currentProfile(p));return a!=null?a:earned(p,character.currentEarnedProof(world,p),null);}
 private boolean axe(class_3218 w,class_3222 p){
  if(!(p instanceof AttachmentTarget a))return false;var h=starter.head(p.method_5667(),w.method_8510());var m=a.getAttached(issue);if(h==null||h.realm()!=1||!CorrectedStarterToolReceipt.valid(m)||!h.serial().toString().equals(m.identity().serial())||!h.owner().toString().equals(m.identity().owner())||!h.issueSha().equals(FinalPhysicalStageScope.digest(CorrectedStarterToolReceipt.wire(m,h.issueFileSha()))))return false;
  int selected=p.method_31548().field_7545,count=0;var inv=CorrectedRecurringToolWriter.inventory(p);var cells=WorkshopNativeProjection.read(inv,w.method_30349());for(var x:inv)if(CorrectedStarterToolReceipt.anyStarter(x))count+=x.method_7947();return selected>=0&&selected<=8&&count==1&&cells!=null&&new WorkshopNativeProjection.Cell(h.toolSha(),1,null,null).equals(cells.get(selected));
 }
 private boolean site(class_3218 w,class_3222 p,class_8150 marker,CorrectedFoodRuntimeCache.Marker m,CorrectedFoodNativeObserver.Seat seat,Auth auth){
  if(auth==null||marker==null||m==null||seat==null||marks==null||exactApprovedRuntime(w,p)==null||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||!CorrectedFoodHarvestWriter.oldOff(w)||!seat.owner().equals(p.method_5667())||!seat.session().equals(p.method_45163().comp_1085())||seat.leaveCount()!=NativeGatherCallback.score(w,p,"owrp_leaves"))return false;
  var s=CorrectedFoodHarvestReceipt.SITES.get(seat.site());if(s==null||auth.realm()!=s.realm()||NativeGatherCallback.score(w,p,"owz_realm")!=s.realm()||NativeGatherCallback.score(w,p,"owpa_home")!=s.realm()||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0||!CorrectedFoodNativeObserver.basicShape(w,s)||!NativeGatherCallback.close(p.method_23317()-s.sx()-.5,p.method_23318()-s.sy(),p.method_23321()-s.sz()-.5,s.realm()==1?.79:.76)||!p.method_6057(marker)||marks.existing(w,m.seat(),m.tag(),m.proof())!=marker)return false;
  int selected=p.method_31548().field_7545;if(selected<0||selected>8)return false;return seat.hand().equals("EMPTY")?p.method_31548().method_5438(selected).method_7960():seat.hand().equals("ISSUED_STILLWING_AXE")&&s.realm()==1&&axe(w,p);
 }
 @Override public CorrectedFoodNativeObserver.Seat exactSeat(class_3218 w,class_3222 p,class_8150 marker){
  if(w!=world||p==null||marker==null||fence.frozen(p.method_5667()))return null;
  try{var a=fresh(p);var m=cache.marker(marker.method_5667(),w.method_8510());var h=cache.head(p.method_5667(),w.method_8510());if(a==null||m==null||h==null)return null;var scope=fence.scope();int sel=p.method_31548().field_7545;if(sel<0||sel>8)return null;
   var q=new CorrectedFoodNativeObserver.Seat(new CorrectedFoodHarvestReceipt.Scope(scope.stage(),scope.geometry(),scope.packset(),m.seat().source(),m.proof()),scope.deployment(),p.method_5667(),scope.world(),p.method_45163().comp_1085(),m.seat().site(),marker.method_5667(),NativeGatherCallback.score(w,p,"owrp_leaves"),p.method_31548().method_5438(sel).method_7960()?"EMPTY":"ISSUED_STILLWING_AXE",scope.runtime());
   if(!site(w,p,marker,m,q,a))return null;retained.entrySet().removeIf(e->!fence.frozen(e.getKey())&&w.method_8510()>=e.getValue().tick()&&w.method_8510()-e.getValue().tick()>60);
   if(retained.size()>=64&&!retained.containsKey(p.method_5667()))return null;retained.put(p.method_5667(),new Retained(q,m,h,a,w.method_8510()));return q;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 @Override public boolean exactProviderShapeAndSingleMarker(class_3218 w,class_3222 p,class_8150 m,CorrectedFoodNativeObserver.Seat q){var r=p==null?null:retained.get(p.method_5667());return r!=null&&r.seat().equals(q)&&site(w,p,m,r.marker(),q,r.auth());}
 @Override public boolean actualIssuedStillwingAxe(class_3218 w,class_3222 p,CorrectedFoodNativeObserver.Seat q){return q!=null&&q.owner().equals(p.method_5667())&&"ISSUED_STILLWING_AXE".equals(q.hand())&&axe(w,p);}
 @Override public CorrectedResourceMarkerHost.Seat markerSeat(CorrectedFoodNativeObserver.Seat q){var r=q==null?null:retained.get(q.owner());return r!=null&&r.seat().equals(q)?r.marker().seat():null;}
 @Override public byte[] markerSeal(CorrectedFoodNativeObserver.Seat q){var r=q==null?null:retained.get(q.owner());return r!=null&&r.seat().equals(q)?r.marker().tag():null;}
 private boolean paid(class_3218 w,class_3222 p,CorrectedFoodHarvestWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){
  try{if(w!=world||p==null||t==null||t.hit()==null||!CorrectedFoodHarvestWriter.exact(t)||!t.hit().matches(t.mark())||!Objects.equals(runtime,exactApprovedRuntime(w,p)))return false;var i=t.mark().identity();var e=t.mark().evidence();var r=retained.get(p.method_5667());
   if(r==null||r.tick()!=i.hitTick()||!r.seat().scope().equals(t.mark().scope())||!r.seat().site().equals(e.site())||!r.seat().marker().toString().equals(i.marker())||!r.head().prior().equals(i.priorEvent())||r.head().revision()!=i.priorSharedRevision()||!r.seat().hand().equals(t.hit().fields().get("hand").getAsString())||!(w.method_14190(r.seat().marker()) instanceof class_8150 marker))return false;
   var plan=token==null?coordinator.activePlan(p.method_5667(),UUID.fromString(i.nonce()),"STARTED"):token.plan();if(plan==null||!"FOOD_HARVEST".equals(plan.lane())||!plan.nonce().toString().equals(i.nonce())||!plan.intent().equals(i.intent())||!plan.session().equals(r.seat().session())||plan.observed()!=r.tick())return false;
   var a=r.auth().earned()?earned(p,character.retainedEarnedProof(w,p,plan,token),r.auth().original()):original(p,token==null?origin.retainedProfile(p,r.auth().original(),plan):origin.retainedProfile(p,r.auth().original(),token));
   return r.auth().equals(a)&&site(w,p,marker,r.marker(),r.seat(),a)&&p.method_31548().field_7545==e.selected();
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedFoodHarvestWriter.Ticket t,String runtime){return paid(w,p,t,runtime,null);}
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedFoodHarvestWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){return token!=null&&fence.stillFrozen(token)&&paid(w,p,t,runtime,token);}
}
