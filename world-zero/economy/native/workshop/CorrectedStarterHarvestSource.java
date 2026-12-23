package origins.workshop;
import java.util.*;
import net.minecraft.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import origins.qa.lifecycle.*;
/** Exact initial starter harvesting source. Independent cache never grants
 * material; actual observer and worker verify each stock native strike. */
final class CorrectedStarterHarvestSource implements CorrectedStarterHarvestObserver.Host,CorrectedStarterHarvestCommonHost.Independent {
 private final CorrectedNativeOwnerFence fence;private final CorrectedStarterCustodyCache custody;
 private final AttachmentType<CorrectedStarterToolReceipt.Mark> issueType;
 private CorrectedResourceMarkerHost markerHost;
 CorrectedStarterHarvestSource(CorrectedNativeOwnerFence f,CorrectedStarterCustodyCache cache,AttachmentType<CorrectedStarterToolReceipt.Mark> issueType){
  if(f==null||cache==null||!CorrectedStarterToolReceipt.descriptor(issueType))throw new IllegalArgumentException("exact durable starter source");fence=f;custody=cache;this.issueType=issueType;
 }
 boolean bindMarkerHost(CorrectedResourceMarkerHost host){if(host==null||markerHost!=null)return false;markerHost=host;return true;}
 @Override public CorrectedResourceMarkerHost markerHost(){return markerHost;}
 @Override public CorrectedStarterHarvestObserver.Seat exactSeat(class_3218 w,class_3222 p,class_8150 m){
  try{
   if(w==null||p==null||m==null||!(p instanceof AttachmentTarget at)||!fence.accepts(w.method_8503(),fence.scope())||!CorrectedLiveOwnerFenceHost.authenticatedNative(w.method_8503(),w,p)||p.method_45163()==null)return null;
   long t=w.method_8510();lastTick=t;var h=custody.head(p.method_5667(),t);var mark=custody.marker(m.method_5667(),t);var issue=at.getAttached(issueType);
   if(h==null||mark==null||!CorrectedStarterToolReceipt.valid(issue)||!issue.identity().owner().equals(p.method_5667().toString())||!issue.identity().serial().equals(h.serial().toString())||!issue.identity().world().equals(fence.scope().world().toString())||!issue.identity().deployment().equals(fence.scope().deployment().toString())||!issue.evidence().toolUnitSHA().equals(h.toolSha())||issue.evidence().realm()!=h.realm()||!h.issueSha().equals(FinalPhysicalStageScope.digest(CorrectedStarterToolReceipt.wire(issue,h.issueFileSha()))))return null;
   var site=CorrectedStarterHarvestSites.SITES.get(mark.seat().site());if(site==null||site.realm()!=h.realm()||h.uses()<3||!CorrectedStarterWearProjection.current(w,p,h.realm(),h.uses(),false))return null;
   int selected=p.method_31548().field_7545,leave=NativeGatherCallback.score(w,p,"owrp_leaves");if(selected<0||selected>8||leave<0)return null;
   var scope=fence.scope();var source=new CorrectedStarterHarvestReceipt.Scope(scope.stage(),scope.geometry(),scope.packset(),mark.seat().source(),mark.proof());
   return new CorrectedStarterHarvestObserver.Seat(source,p.method_5667(),scope.world(),scope.deployment(),p.method_45163().comp_1085(),m.method_5667(),h.serial(),mark.seat().site(),h.issueSha(),h.toolSha(),selected,h.uses(),leave,scope.runtime());
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 @Override public boolean exactCorrectedDurableMarkerAndIssuedHead(class_3218 w,class_3222 p,class_8150 m,CorrectedStarterHarvestObserver.Seat s){return s!=null&&s.equals(exactSeat(w,p,m));}
 @Override public CorrectedResourceMarkerHost.Seat markerSeat(CorrectedStarterHarvestObserver.Seat s){if(s==null)return null;var m=custody.marker(s.marker(),lastTick);return m==null?null:m.seat();}
 private long lastTick;
 @Override public byte[] markerSeal(CorrectedStarterHarvestObserver.Seat s){if(s==null)return null;var m=custody.marker(s.marker(),lastTick);return m==null?null:m.tag();}
 @Override public String exactApprovedRuntime(class_3218 w,class_3222 p){return w!=null&&p!=null&&fence.accepts(w.method_8503(),fence.scope())&&CorrectedLiveOwnerFenceHost.authenticatedNative(w.method_8503(),w,p)?fence.scope().runtime():null;}
 @Override public java.nio.file.Path directory(class_3218 w){return w!=null&&fence.accepts(w.method_8503(),fence.scope())?w.method_8503().method_27050(class_5218.field_24182).toAbsolutePath().normalize():null;}
 private boolean continuation(class_3218 w,class_3222 p,String runtime,String marker,String session,String owner,String serial,String site,String tool,String issued,int selected,int wear,long revision,int xp,List<Integer> stock,String prior,String proof){
  try{if(!Objects.equals(runtime,exactApprovedRuntime(w,p))||!fence.frozen(p.method_5667())||markerHost==null||!(w.method_14190(UUID.fromString(marker)) instanceof class_8150 entity))return false;var s=exactSeat(w,p,entity);var h=custody.head(p.method_5667(),w.method_8510());var m=custody.marker(UUID.fromString(marker),w.method_8510());
   return s!=null&&s.session().toString().equals(session)&&s.owner().toString().equals(owner)&&s.serial().toString().equals(serial)&&s.site().equals(site)&&s.toolSha().equals(tool)&&s.issueSha().equals(issued)&&s.selected()==selected&&s.uses()==wear&&h!=null&&h.revision()+1==revision&&h.xp()==xp&&h.stock().equals(stock)&&Objects.equals(h.prior()==null?"":h.prior(),prior)&&m!=null&&m.proof().equals(proof)&&markerHost.existing(w,m.seat(),m.tag(),m.proof())==entity;
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 boolean exactContinuation(class_3218 w,class_3222 p,CorrectedStarterHarvestContinuationWriter.Ticket t,String r){if(t==null||!CorrectedStarterHarvestContinuationWriter.exact(t)||t.hit()==null||!t.hit().matches(t.mark()))return false;var m=t.mark();var i=m.identity();var e=m.evidence();var g=m.progress();return continuation(w,p,r,i.marker(),i.session(),i.owner(),i.serial(),e.site(),e.toolSha(),e.issueSha(),e.selected(),g.usesBefore(),i.revision(),g.xpBefore(),g.stockBefore(),i.priorNonce(),m.scope().markerProof());}
 boolean exactRoutine(class_3218 w,class_3222 p,CorrectedRoutineHarvestWriter.Ticket t,String r){if(t==null||!CorrectedRoutineHarvestWriter.exact(t)||t.hit()==null||!t.hit().matches(t.mark()))return false;var m=t.mark();var i=m.identity();var e=m.evidence();var g=m.progress();return continuation(w,p,r,i.marker(),i.session(),i.owner(),i.serial(),e.site(),e.toolSha(),e.issueSha(),e.selected(),g.usesBefore(),i.revision(),g.xpBefore(),g.stockBefore(),i.priorNonce(),m.scope().markerProof());}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedStarterHarvestWriter.Ticket t,String runtime){
  try{
   if(t==null||!CorrectedStarterHarvestWriter.exact(t)||t.hit()==null||!t.hit().matches(t.mark())||!Objects.equals(runtime,exactApprovedRuntime(w,p))||!fence.frozen(p.method_5667())||markerHost==null)return false;
   var m=t.mark();var i=m.identity();var e=m.evidence();var progress=m.progress();
   if(!(w.method_14190(UUID.fromString(i.marker())) instanceof class_8150 marker))return false;
   var s=exactSeat(w,p,marker);if(s==null||!s.scope().equals(m.scope())||!s.session().toString().equals(i.session())||!s.owner().toString().equals(i.owner())||!s.serial().toString().equals(i.serial())||!s.site().equals(e.site())||!s.issueSha().equals(e.issueSha())||!s.toolSha().equals(e.toolSha())||s.selected()!=e.selected()||s.uses()!=progress.usesBefore())return false;
   var head=custody.head(p.method_5667(),w.method_8510());var mark=custody.marker(s.marker(),w.method_8510());
   return head!=null&&mark!=null&&head.revision()+1==i.revision()&&head.xp()==progress.xpBefore()&&head.stock().equals(progress.stockBefore())&&Objects.equals(head.prior()==null?"":head.prior(),i.priorNonce())&&markerHost.existing(w,mark.seat(),mark.tag(),mark.proof())==marker;
  }catch(RuntimeException|LinkageError refused){return false;}
 }

}
