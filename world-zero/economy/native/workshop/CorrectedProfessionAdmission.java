package origins.workshop;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.fabricmc.fabric.impl.attachment.AttachmentRegistryImpl;
import origins.nativeproof.*;
import origins.huntxp.CorrectedCharacterTalentUnit;
import origins.qa.lifecycle.*;
/** Concrete independent admission; unsupported lanes explicitly fail closed.
 * No marker, stock, balance, profile, source, or receipt is inferred. */
final class CorrectedProfessionAdmission implements CorrectedProfessionEconomyUnit.Admission{
 private record Actor(class_3222 player,Object session,Object handler){}
 private record Harvest(long revision,String prior,String owner,String serial,String tool,String issue,int xp,int wear,List<Integer> stock){}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedOwnerCoordinatorCache coordinator;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final String adapter;private final CorrectedOriginPrivateAdmission origin;private final CorrectedCharacterTalentUnit character;private final CorrectedStarterProvisionHost source;private final CorrectedProfessionEconomyUnit.Attachments types;private final CorrectedProfessionAdmissionCache admission;private final CorrectedProfessionMarkerRuntime markers;
 private final Map<UUID,Actor> ready=new HashMap<>();private CorrectedCaptureFactory.Assembly capture;private CorrectedProfessionEconomyFactory.Procurement procurement;private CorrectedCaptureNurserySource nursery;
 CorrectedProfessionAdmission(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOwnerCoordinatorCache coord,Woodland43NativeDeploymentPrerequisite.Permit p,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,String adapter,CorrectedOriginPrivateAdmission origin,CorrectedCharacterTalentUnit character,CorrectedStarterProvisionHost source,CorrectedProfessionEconomyUnit.Attachments types,CorrectedProfessionAdmissionCache admission,CorrectedProfessionMarkerRuntime markers){
  server=s;world=w;fence=f;coordinator=coord;permit=p;this.files=files;this.code=code;this.adapter=adapter;this.origin=origin;this.character=character;this.source=source;this.types=types;this.admission=admission;this.markers=markers;
 }
 boolean capture(CorrectedCaptureFactory.Assembly c){if(capture!=null||c==null||!server.method_18854()||server.method_3788()!=0)return false;capture=c;return true;}
 void closeProcurement(){if(procurement instanceof AutoCloseable c)try{c.close();}catch(Exception ignored){}}
 boolean procurement(CorrectedProfessionEconomyFactory.Procurement p){if(procurement!=null||p==null||!server.method_18854()||server.method_3788()!=0)return false;procurement=p;return true;}
 boolean nursery(CorrectedCaptureNurserySource c){if(nursery!=null||c==null||!server.method_18854()||server.method_3788()!=0||c.commonFence()!=fence||!c.exactCompleteNativeProtection(world,fence,CorrectedCaptureStockReceipt.SOURCE))return false;nursery=c;return true;}
 @Override public CorrectedNativeOwnerFence commonFence(){return fence;}
 @Override public String exactApprovedRuntime(class_3218 w,class_3222 p){return w==world&&fence.accepts(server,fence.scope())&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,w,p)?fence.scope().runtime():null;}
 @Override public Path directory(class_3218 w){return w==world&&fence.accepts(server,fence.scope())?server.method_27050(class_5218.field_24182).toAbsolutePath().normalize():null;}
 @Override public CorrectedStarterHarvestObserver.Host starterHitSource(){return source.starterHitSource();}
 @Override public CorrectedFoodNativeObserver.Host foodHitSource(){return source.foodHitSource();}
 @Override public boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,String id){
  var v=admission.current(w.method_8510());return s==server&&w==world&&scope.equals(fence.scope())&&id.equals(adapter)&&server.method_18854()&&server.method_3788()==0&&coordinator.ready()&&v!=null&&v.actors().isEmpty()&&v.markers().size()==22&&v.markers().values().stream().noneMatch(m->m.phase().equals("HELD"))&&source.workshopBound()&&source.frostiron()!=null&&source.starterHitSource()!=null&&source.foodHitSource()!=null&&code.matches(permit)&&code.matchesActualClassOrigin(getClass());
 }
 @Override public boolean exactCurrentOwner(class_3218 w,class_3222 p,CorrectedNativeOwnerFence.Scope scope){
  if(w!=world||p==null||!scope.equals(fence.scope())||exactApprovedRuntime(w,p)==null)return false;
  if(fence.frozen(p.method_5667())){var a=ready.get(p.method_5667());return a!=null&&a.player()==p&&a.session()==p.method_45163()&&a.handler()==p.field_13987;}
  var a=origin.currentProfile(p);var b=character.currentEarnedProof(w,p);if((a==null)==(b==null))return false;
  var f=a!=null?a.proof().fields():b.fields();return p.method_5667().toString().replace("-","").equals(f.get("actor"))&&p.method_45163().comp_1085().toString().replace("-","").equals(f.get("session"))&&(a==null||Set.of("CLASS","FIELD","PAID").contains(f.get("phase")));
 }
 private static Harvest harvest(CorrectedStarterHarvestReceipt.Mark m){if(m==null||!CorrectedStarterHarvestReceipt.valid(m))return null;var i=m.identity();var e=m.evidence();var q=m.progress();return new Harvest(i.revision(),i.nonce(),i.owner(),i.serial(),e.toolSha(),e.issueSha(),q.xpAfter(),q.usesAfter(),q.stockAfter());}
 private static Harvest harvest(CorrectedStarterHarvestContinuationReceipt.Mark m){if(m==null||!CorrectedStarterHarvestContinuationReceipt.valid(m))return null;var i=m.identity();var e=m.evidence();var q=m.progress();return new Harvest(i.revision(),i.nonce(),i.owner(),i.serial(),e.toolSha(),e.issueSha(),q.xpAfter(),q.usesAfter(),q.stockAfter());}
 private static Harvest harvest(CorrectedRoutineHarvestReceipt.Mark m){if(m==null||!CorrectedRoutineHarvestReceipt.valid(m))return null;var i=m.identity();var e=m.evidence();var q=m.progress();return new Harvest(i.revision(),i.nonce(),i.owner(),i.serial(),e.toolSha(),e.issueSha(),q.xpAfter(),q.usesAfter(),q.stockAfter());}
 private static Object attached(AttachmentTarget target,String id){var t=AttachmentRegistryImpl.get(class_2960.method_60654(id));return t==null?null:target.getAttached(t);}
 private boolean starterHead(class_3222 p,AttachmentTarget at,CorrectedProfessionAdmissionCache.Actor actor,long tick){
  var h=source.starterHead(p.method_5667(),tick);var issue=at.getAttached(types.issue());var initial=at.getAttached(types.harvest());var continuation=at.getAttached(types.continuation());var routine=at.getAttached(types.routineHarvest());
  var nativeService=attached(at,CorrectedStarterServiceWriter.ID);var nativeRepair=at.getAttached(types.routineRepair());var nativeKit=at.getAttached(types.routineKit());var kit=at.getAttached(types.kit());int tools=0;var inv=CorrectedRecurringToolWriter.inventory(p);for(var x:inv)if(CorrectedStarterToolReceipt.anyStarter(x))tools+=x.method_7947();
  if(h==null)return issue==null&&initial==null&&continuation==null&&routine==null&&nativeService==null&&nativeRepair==null&&nativeKit==null&&kit==null&&tools==0&&actor.first()==null;
  if(!CorrectedStarterToolReceipt.valid(issue)||!h.owner().toString().equals(issue.identity().owner())||!h.serial().toString().equals(issue.identity().serial())||!h.toolSha().equals(issue.evidence().toolUnitSHA())||!h.issueSha().equals(FinalPhysicalStageScope.digest(CorrectedStarterToolReceipt.wire(issue,h.issueFileSha())))||!CorrectedStarterWearProjection.current(world,p,h.realm(),h.uses(),false)||tools!=1)return false;
  var cells=WorkshopNativeProjection.read(inv,world.method_30349());if(cells==null||!cells.contains(new WorkshopNativeProjection.Cell(h.toolSha(),1,null,null)))return false;
  var first=actor.first();var latest=actor.latest();
  if(first==null){if(nativeService!=null||nativeRepair!=null||continuation!=null||routine!=null||nativeKit!=null)return false;}
  else if(!(nativeService instanceof CorrectedStarterServiceWriter.Mark paid)||!paid.valid()||!paid.owner().equals(p.method_5667())||!paid.toolSerial().equals(h.serial())||!paid.digest().equals(first.proof())||paid.tick()!=first.tick()||paid.wearBefore()!=first.before()||paid.wearAfter()!=first.after()||!paid.toolIssueSha().equals(h.issueSha())||!paid.toolSha().equals(h.toolSha()))return false;
  if(latest!=null&&latest.routine()){
   if(!CorrectedRecurringToolReceipt.valid(nativeRepair)||!nativeRepair.digest().equals(latest.proof())||CorrectedRecurringToolReceipt.l(nativeRepair.body(),"tick")!=latest.tick()||CorrectedRecurringToolReceipt.n(nativeRepair.body(),"wearAfter")!=latest.after())return false;
  }else if(nativeRepair!=null)return false;
  if(h.revision()==0)return initial==null&&continuation==null&&routine==null&&first==null&&h.prior()==null;
  var q=routine!=null?harvest(routine):continuation!=null?harvest(continuation):harvest(initial);
  if(q==null||q.revision()!=h.revision()||!q.prior().equals(h.prior())||!q.owner().equals(h.owner().toString())||!q.serial().equals(h.serial().toString())||!q.tool().equals(h.toolSha())||!q.issue().equals(h.issueSha())||q.xp()!=h.xp()||!q.stock().equals(h.stock()))return false;
  return latest!=null&&latest.revision()==h.revision()?q.wear()==latest.before()&&h.uses()==latest.after():q.wear()==h.uses();
 }
 @Override public boolean independentlyReconciledProfessionHead(class_3218 w,class_3222 p,CorrectedNativeOwnerFence.Scope scope,long tick){
  try{if(w!=world||tick!=w.method_8510()||p==null||fence.frozen(p.method_5667())||!(p instanceof AttachmentTarget at)||!exactCurrentOwner(w,p,scope))return false;UUID id=p.method_5667();var roster=admission.actor(id,tick);if(roster==null||!starterHead(p,at,roster,tick))return false;
   var fh=source.foodHead(id,tick);var food=at.getAttached(types.food());if(fh==null||!(fh.revision()==0?food==null:CorrectedFoodHarvestReceipt.valid(food)&&food.identity().owner().equals(id.toString())&&food.identity().nonce().equals(fh.prior())&&food.identity().sharedRevision()==fh.revision()))return false;
   var c=source.cookHead(id,tick);var cm=at.getAttached(types.cook());if(c==null||!(c.revision()==0?cm==null:CorrectedCookPaidReceipt.valid(cm)&&cm.identity().owner().equals(id.toString())&&cm.identity().nonce().equals(c.prior())&&cm.identity().revision()==c.revision()&&cm.after().equals(c.progress())))return false;
   var rank=source.frostironHead(id,tick);var fm=at.getAttached(types.commercial());if(rank==null||!(rank.serial()==null?fm==null:CorrectedFrostironCommercialReceipt.valid(fm)&&CorrectedFrostironCommercialReceipt.s(fm.body(),"owner").equals(id.toString())&&CorrectedFrostironCommercialReceipt.s(fm.body(),"serial").equals(rank.serial().toString())&&CorrectedFrostironCommercialReceipt.l(fm.body(),"revision")==rank.revision()&&CorrectedFrostironCommercialReceipt.n(fm.body(),"wearAfter")==rank.uses()&&CorrectedFrostironCommercialReceipt.nums(fm.body(),"creditsAfter").equals(rank.credits())))return false;
   var ws=roster.workshop();var wm=at.getAttached(types.workshop());if(at.getAttached(types.legacyWorkshop())!=null||at.getAttached(types.historicalWorkshop())!=null||!(ws==null||ws.revision()==0?wm==null:CorrectedWorkshopPaidReceipt.valid(wm)&&wm.identity().owner().equals(id.toString())&&wm.identity().nonce().equals(ws.prior())&&wm.identity().revision()==ws.revision()&&wm.after().equals(ws.progress())))return false;
   // No stock approval is synthesized by general reconciliation; the capture
   // assembly independently checks exact current 41-cell before-state.
   var al=source.alchemyHead(id,tick);var am=at.getAttached(types.alchemy());if(al!=null?!(al.revision()==0?am==null:CorrectedAlchemyPaidReceipt.valid(am)&&am.identity().owner().equals(id.toString())&&am.identity().revision()==al.revision()&&am.identity().nonce().equals(al.prior())&&am.after().equals(al.progress())):am!=null)return false;
   var sv=source.salveHead(id,tick);var sm=at.getAttached(types.salve());if(sv!=null?!(sv.revision()==0?sm==null:CorrectedSalveUseReceipt.valid(sm)&&sm.identity().owner().equals(id.toString())&&sm.identity().revision()==sv.revision()&&sm.identity().nonce().equals(sv.prior())&&sm.after().equals(sv.progress())):sm!=null)return false;
   return at.getAttached(types.lockbank())==null&&at.getAttached(types.brace())==null;
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 @Override public void quarantineReconnect(class_3218 w,class_3222 p){if(w==world&&p!=null)ready.remove(p.method_5667());}
 @Override public void joined(MinecraftServer s,class_3222 p,CorrectedProfessionEconomyUnit u,CorrectedWoodlandRuntimeComposition.Token active){if(s==server&&active.current(s,fence.scope())&&p!=null)ready.put(p.method_5667(),new Actor(p,p.method_45163(),p.field_13987));}
 @Override public void left(MinecraftServer s,class_3222 p,CorrectedProfessionEconomyUnit u,CorrectedWoodlandRuntimeComposition.Token active){if(s==server&&p!=null)ready.remove(p.method_5667());}
 @Override public void pump(MinecraftServer s,CorrectedProfessionEconomyUnit u,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||!active.current(s,fence.scope()))return;var r=u.runtime(active);if(r==null)return;markers.tick(active,r.marker());if(nursery!=null)nursery.tick(s,u,active);if(procurement!=null)procurement.tick(u,active);}
 @Override public boolean exactAuthorizedSource(MinecraftServer s,class_3218 w,CorrectedResourceMarkerHost.Seat q){return markers.exactAuthorizedSource(s,w,q);}
 @Override public boolean claimNativeInsertion(CorrectedResourceMarkerHost.Seat q){return markers.claimNativeInsertion(q);}
 @Override public String durableMarkerProof(CorrectedResourceMarkerHost.Seat q){return markers.durableMarkerProof(q);}
 @Override public void observedInserted(CorrectedResourceMarkerHost.Seat q){markers.observedInserted(q);}
 @Override public void quarantine(CorrectedResourceMarkerHost.Seat q){markers.quarantine(q);}
 @Override public boolean exactCompleteNativeProtection(class_3218 w,CorrectedNativeOwnerFence f,String s){return w==world&&f==fence&&CorrectedCaptureStockReceipt.SOURCE.equals(s)&&fence.accepts(server,fence.scope())&&code.matches(permit)&&code.matchesActualClassOrigin(NativeCaptureNurseryProtection.class)&&code.matchesActualClassOrigin(NativeCaptureNurseryTerrainGuard.class)&&code.matchesActualClassOrigin(NativeCaptureStockProductionGuard.class)&&CorrectedCaptureStockWriter.oldOff(w)&&Full43NativeInventory.currentWoodlandRuntimeReadOnly(server,w,files,permit)&&NativeCaptureNurseryProtection.ApricornMounted.class.isAssignableFrom(com.cobblemon.mod.common.block.ApricornBlock.class)&&NativeCaptureNurseryProtection.BreakMounted.class.isAssignableFrom(class_3225.class)&&NativeCaptureNurseryProtection.WorldMounted.class.isAssignableFrom(class_1937.class)&&NativeCaptureNurseryProtection.PistonMounted.class.isAssignableFrom(class_2665.class)&&NativeCaptureNurseryProtection.ExplosionMounted.class.isAssignableFrom(class_1927.class)&&NativeCaptureStockProductionGuard.CraftMounted.class.isAssignableFrom(class_1714.class)&&NativeCaptureStockProductionGuard.FurnaceMounted.class.isAssignableFrom(class_2609.class)&&NativeCaptureStockProductionGuard.CrafterMounted.class.isAssignableFrom(class_8886.class)&&CorrectedCaptureStockRegistryProof.observe(w,f)!=null;}
 @Override public boolean consumeOneDurableInstall(class_3218 w,String site,String source){return nursery!=null&&nursery.consumeOneDurableInstall(w,site,source);}
 @Override public boolean retainDurableInstallReadback(class_3218 w,String site,NativeCaptureNurserySite.Witness proof){return nursery!=null&&nursery.retainDurableInstallReadback(w,site,proof);}
 @Override public boolean observeInstalledNativeNursery(class_3218 w,String site,NativeCaptureNurserySite.Witness proof){return nursery!=null&&nursery.observeInstalledNativeNursery(w,site,proof);}
 @Override public void quarantineInstall(class_3218 w,String site){if(nursery!=null)nursery.quarantineInstall(w,site);}
 @Override public CorrectedCaptureNurseryHarvestObserver.Seat independentSeat(class_3218 w,class_3222 p,class_8150 m){return nursery==null?null:nursery.independentSeat(w,p,m);}
 @Override public boolean exactMarkerCount(class_3218 w,class_8150 m,CorrectedCaptureNurseryHarvestObserver.Seat q){return nursery!=null&&nursery.exactMarkerCount(w,m,q);}
 @Override public boolean durableInstalledNativeNursery(class_3218 w,CorrectedCaptureNurseryHarvestObserver.Seat q,NativeCaptureNurserySite.Witness proof){return nursery!=null&&nursery.durableInstalledNativeNursery(w,q,proof);}
 @Override public boolean historicalStockMarkersAbsent(class_3222 p){if(!(p instanceof AttachmentTarget a))return false;for(String id:List.of(NativeCaptureStockReceipt.ID,NativeCaptureStockV2Receipt.ID,NativeCaptureBarterReceipt.ID,NativeCaptureStockReturnReceipt.ID))if(AttachmentRegistryImpl.get(class_2960.method_60654(id))==null||attached(a,id)!=null)return false;return true;}
 @Override public boolean exactNativePaidThrowClaim(class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan q,int sel,class_1799 stack,String witness,long tick){return capture!=null&&capture.exactNativePaidThrowClaim(w,p,q,sel,stack,witness,tick);}
 @Override public boolean exactNativePaidReturnClaim(class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan q,class_1542 item,String prior,long tick){return capture!=null&&capture.exactNativePaidReturnClaim(w,p,q,item,prior,tick);}
 @Override public boolean exactNativePaidThrowDebit(class_3218 w,class_3222 p,CorrectedCaptureStockWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){return capture!=null&&Objects.equals(runtime,exactApprovedRuntime(w,p))&&capture.dispatch().exactThrowTicket(t,token);}
 @Override public boolean exactNativePaidReturnPickup(class_3218 w,class_3222 p,CorrectedCaptureReturnWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){return capture!=null&&Objects.equals(runtime,exactApprovedRuntime(w,p))&&capture.dispatch().exactReturnTicket(t,token);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedCaptureStockWriter.Ticket t,String runtime){return capture!=null&&capture.dispatch().exactStageThrowTicket(w,p,t,runtime)||procurement!=null&&procurement.exactStageStockProcurementTicket(w,p,t,runtime);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedCaptureReturnWriter.Ticket t,String runtime){return capture!=null&&capture.dispatch().exactStageReturnTicket(w,p,t,runtime);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedStarterToolWriter.Ticket t,String r){return source.exactStageGateAndSource(w,p,t,r);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedStarterHarvestWriter.Ticket t,String r){return source.starterHitSource().exactStageGateAndSource(w,p,t,r);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedStarterKitWriter.Ticket t,String r){return source.exactStageGateAndSource(w,p,t,r);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedWorkshopPaidWriter.Ticket t,String r){return source.exactStageGateAndSource(w,p,t,r);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedCookPaidWriter.Ticket t,String r){return source.exactStageGateAndSource(w,p,t,r);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedFoodHarvestWriter.Ticket t,String r){return source.exactStageGateAndSource(w,p,t,r);}
 @Override public boolean exactPaidSourceAndPriorWear(class_3218 w,class_3222 p,CorrectedRecurringToolWriter.Ticket t){return source.exactPaidSourceAndPriorWear(w,p,t);}
 @Override public boolean exactNativeCommercialQualificationAndSource(class_3218 w,class_3222 p,CorrectedFrostironCommercialWriter.Ticket t){return source.frostiron().exactNativeCommercialQualificationAndSource(w,p,t);}
 @Override public CorrectedFrostironNativeObserver.SampleSeat exactSampleSeat(class_3218 w,class_3222 p,class_8150 m){return source.frostiron().exactSampleSeat(w,p,m);}
 @Override public boolean exactDurableSampleMarkerAndProfile(class_3218 w,class_3222 p,class_8150 m,CorrectedFrostironNativeObserver.SampleSeat q){return source.frostiron().exactDurableSampleMarkerAndProfile(w,p,m,q);}
 @Override public CorrectedFrostironNativeObserver.CommercialSeat exactCommercialSeat(class_3218 w,class_3222 p,class_8150 m,String action,int grade){return source.frostiron().exactCommercialSeat(w,p,m,action,grade);}
 @Override public boolean exactDurableCommercialQualificationAndMarker(class_3218 w,class_3222 p,class_8150 m,CorrectedFrostironNativeObserver.CommercialSeat q){return source.frostiron().exactDurableCommercialQualificationAndMarker(w,p,m,q);}
 // Initial service continuation and routine harvest are checked below by the
 // same actual starter source, plus independently released exact service edge.
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedStarterHarvestContinuationWriter.Ticket t,String r){return source.starterHitSource().exactContinuation(w,p,t,r)&&exactDurablyReleasedFirstRepair(w,p,t);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedRoutineHarvestWriter.Ticket t,String r){return source.starterHitSource().exactRoutine(w,p,t,r)&&exactDurablyReleasedRoutineRepair(w,p,t);}
 @Override public boolean exactDurablyReleasedFirstRepair(class_3218 w,class_3222 p,CorrectedStarterHarvestContinuationWriter.Ticket t){var a=admission.actor(p.method_5667(),w.method_8510());var s=t.mark().service();return a!=null&&a.first()!=null&&a.latest().equals(a.first())&&a.first().equals(new CorrectedProfessionAdmissionCache.Service(s.proof(),s.file(),s.tick(),s.wearBefore(),s.wearAfter(),s.revision(),false));}
 @Override public boolean exactDurablyReleasedRoutineRepair(class_3218 w,class_3222 p,CorrectedRoutineHarvestWriter.Ticket t){var a=admission.actor(p.method_5667(),w.method_8510());var s=t.mark().service();return a!=null&&a.latest()!=null&&a.latest().routine()&&a.latest().equals(new CorrectedProfessionAdmissionCache.Service(s.proof(),s.file(),s.tick(),s.wearBefore(),s.wearAfter(),s.revision(),true));}
 // Explicitly unavailable native lanes; no legacy scoreboard or fabricated
 // source may provide these independently. The factory feature roster omits them.
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedAlchemyPaidWriter.Ticket t,String r){return source.exactStageGateAndSource(w,p,t,r);}
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedAlchemyPaidWriter.Ticket t,String r,CorrectedNativeOwnerFence.WriteToken token){return source.exactStageGateAndSourceAfterClaim(w,p,t,r,token);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedSalveUseWriter.Ticket t,String r){return source.exactStageGateAndSource(w,p,t,r);}
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedSalveUseWriter.Ticket t,String r,CorrectedNativeOwnerFence.WriteToken token){return source.exactStageGateAndSourceAfterClaim(w,p,t,r,token);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedLockbankPaidWriter.Ticket t,String r){return false;}
 @Override public boolean exactPaidCommercialAndTimber(class_3218 w,class_3222 p,CorrectedFrostironBraceWriter.Ticket t){return false;}
 @Override public boolean verifiedCorrectedReview(class_3218 w,String stage,String geometry,String packset,String source,String region,String packet){return w==world&&server.method_18854()&&permit.current()&&code.matches(permit)&&fence.accepts(server,fence.scope())&&stage.equals(origins.fishing.CorrectedMeltwaterPhysicalReview.STAGE)&&geometry.equals(origins.fishing.CorrectedMeltwaterPhysicalReview.GEOMETRY)&&packset.equals(origins.fishing.CorrectedMeltwaterPhysicalReview.PACKSET)&&source.equals(origins.fishing.CorrectedMeltwaterPhysicalReview.SOURCE)&&region.equals(origins.fishing.CorrectedMeltwaterPhysicalReview.REGION)&&packet.equals(origins.fishing.CorrectedMeltwaterPhysicalReview.WATER_PACKET)&&files.reviewStage().equals(stage)&&files.initialGeometry().equals(geometry)&&files.providerSet().equals(packset)&&region.equals(Woodland43NativeRoster.REGIONS.get("r.-3.-1.mca"));}
}
