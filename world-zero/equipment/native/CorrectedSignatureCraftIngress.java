package origins.equipment;

import java.util.*;
import net.minecraft.*;
import origins.partybond.root.CorrectedSignatureAffinityWitness;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Exact corrected signature command ingress. Player supplies only one canonical recipe route;
 * owner, serial, level, rank/practice, visual seat and shared revision are independently read. */
final class CorrectedSignatureCraftIngress{
 record Offer(CorrectedGearScope scope,UUID serial,int rank,int paidPractice,String loadedVisualProfile,Stage33CompleteSignatureVisualFactory.Seat visuals){}
 interface Access{
  boolean ready(class_3218 w,class_3222 p);
  String homeRealm(class_3218 w,class_3222 p);
  long settledOwnerRevision(class_3218 w,class_3222 p);
  Stage33GearSlotProjection.Snapshot snapshot(class_3218 w,class_3222 p);
  CorrectedSignatureAffinityWitness affinity(class_3218 w,class_3222 p);
  Offer offer(class_3218 w,class_3222 p,CorrectedSignaturePilotPolicy.Rule recipe);
  /** Independent exact preview of current earned credits/rank/practice; NOT a reserved payment receipt. */
  boolean previewPaidCoverage(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Proposal proposal);
  Stage33GearCommand.Result enqueue(class_3218 w,class_3222 p,CorrectedSignatureCraftReceipt.Proposal proposal);
 }
 private final CorrectedNativeOwnerFence fence;private final Access host;
 CorrectedSignatureCraftIngress(CorrectedNativeOwnerFence f,Access h){fence=Objects.requireNonNull(f);host=Objects.requireNonNull(h);}
 boolean atCourt(class_3218 w,class_3222 p){var court=CorrectedGearCraftCourt.current(w,p);return court!=null&&host.ready(w,p)&&!fence.frozen(p.method_5667())&&court.realm.equals(host.homeRealm(w,p));}
 Set<String> available(class_3218 w,class_3222 p){if(!atCourt(w,p))return Set.of();var witness=host.affinity(w,p);var realm=host.homeRealm(w,p);var result=new TreeSet<String>();for(String id:CorrectedSignaturePilotPolicy.recipes()){var r=CorrectedSignaturePilotPolicy.rule(id);if(r.realm().equals(realm)&&CorrectedSignaturePilotPolicy.affinity(r,witness,w,p))result.add(id);}return Set.copyOf(result);}
 Stage33GearCommand.Result request(class_3218 w,class_3222 p,String recipe){
  if(w==null||p==null||!host.ready(w,p))return Stage33GearCommand.Result.DENIED;if(fence.frozen(p.method_5667()))return Stage33GearCommand.Result.BUSY;
  var r=CorrectedSignaturePilotPolicy.rule(recipe);if(r==null||!atCourt(w,p)||!r.realm().equals(host.homeRealm(w,p)))return Stage33GearCommand.Result.DENIED;var affinity=host.affinity(w,p);if(!CorrectedSignaturePilotPolicy.affinity(r,affinity,w,p))return Stage33GearCommand.Result.DENIED;
  long now=w.method_8510(),head=host.settledOwnerRevision(w,p);var before=host.snapshot(w,p);if(before==null||head<0||head==Long.MAX_VALUE)return Stage33GearCommand.Result.DENIED;int empty=-1;for(int i=0;i<36;i++)if(before.stack(i).method_7960()){empty=i;break;}if(empty<0)return Stage33GearCommand.Result.DENIED;
  var offer=host.offer(w,p,r);if(offer==null||offer.scope()==null||offer.serial()==null)return Stage33GearCommand.Result.DENIED;var s=offer.scope();if(!s.valid()||!s.deployment(fence.scope())||!s.owner().equals(p.method_5667())||!s.session().equals(p.method_45163().comp_1085())||s.revision()!=head+1||s.observed()!=now||s.expires()-now>40)return Stage33GearCommand.Result.DENIED;
  var q=new CorrectedSignatureCraftProjection.Request(s.owner(),offer.serial(),recipe,empty);var proposed=CorrectedSignatureCraftReceipt.propose(s,q,before,offer.visuals(),offer.loadedVisualProfile(),affinity,offer.rank(),offer.paidPractice(),w,p);if(proposed==null||!host.previewPaidCoverage(w,p,proposed))return Stage33GearCommand.Result.DENIED;
  var current=host.affinity(w,p);if(!atCourt(w,p)||w.method_8510()!=now||host.settledOwnerRevision(w,p)!=head||!CorrectedGearSavedProjection.same(before,host.snapshot(w,p))||!affinity.same(current))return Stage33GearCommand.Result.BUSY;
  var again=CorrectedSignatureCraftReceipt.propose(s,q,before,offer.visuals(),offer.loadedVisualProfile(),current,offer.rank(),offer.paidPractice(),w,p);
  if(again==null||!again.mark().equals(proposed.mark())||!CorrectedGearSavedProjection.same(again.expected().expected(),proposed.expected().expected())||!host.previewPaidCoverage(w,p,again))return Stage33GearCommand.Result.DENIED;
  var result=host.enqueue(w,p,proposed);return result==null?Stage33GearCommand.Result.DENIED:result;
 }
}
