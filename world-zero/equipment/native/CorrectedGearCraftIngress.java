package origins.equipment;

import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Actual native command preflight. A host independently observes current home profile,
 * studio rank and credited materials, issues its own UUIDs, and performs durable reserve.
 * No command itself consumes stock or claims issuance. */
final class CorrectedGearCraftIngress{
 record Offer(CorrectedGearScope scope,UUID serial,int rank,Stage33BasicVisualStackFactory.Seat visual,String loadedProfile){}
 interface Access{
  boolean ready(class_3218 w,class_3222 p);
  long settledOwnerRevision(class_3218 w,class_3222 p);
  String currentHomeRealm(class_3218 w,class_3222 p);
  Stage33GearSlotProjection.Snapshot snapshot(class_3218 w,class_3222 p);
  Offer offer(class_3218 w,class_3222 p,Stage33BasicCraftProjection.Recipe recipe,int minimumGrade);
  /** Independently verified settled material source and exact credited per-grade debit; native physical inventory alone is insufficient. */
  boolean exactFrameDebitJournal(CorrectedNativeOwnerFence.Scope scope,String recipeIndex,String schema);
  default boolean independentCurrentRankFrame(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark mark){return false;}
  CorrectedGearAdmissionProof.Signed previewEarnedRank(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark mark);
  CorrectedGearAdmissionProof.Signed previewLoadedVisualProof(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark mark);
  String reviewedLoadedVisualProfile(CorrectedNativeOwnerFence.Scope scope);
  boolean exactCreditedFrameDebit(class_3218 w,class_3222 p,CorrectedGearReceipt.Mark mark,CorrectedGearFrameDebit.Detail materials);
  Stage33GearCommand.Result enqueueExactCraft(class_3218 w,class_3222 p,CorrectedGearPlanProjection.Proposal proposal,CorrectedGearFrameDebit.Detail materials);
 }
 private final CorrectedNativeOwnerFence fence;private final Stage33BasicCraftProjection.Index recipes;private final Stage33BasicNativeGear.Index gear;private final Access host;
 private final SecretKey quality,rankKey,visualKey;
 CorrectedGearCraftIngress(CorrectedNativeOwnerFence f,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,Access h,SecretKey quality,SecretKey rankKey,SecretKey visualKey){fence=Objects.requireNonNull(f);this.recipes=Objects.requireNonNull(recipes);this.gear=Objects.requireNonNull(gear);host=Objects.requireNonNull(h);this.quality=Objects.requireNonNull(quality);this.rankKey=Objects.requireNonNull(rankKey);this.visualKey=visualKey;}
 String atCourt(class_3218 w,class_3222 p){var c=CorrectedGearCraftCourt.current(w,p);return c!=null&&host.ready(w,p)&&!fence.frozen(p.method_5667())&&c.realm.equals(host.currentHomeRealm(w,p))?c.realm:null;}
 List<CorrectedGearCraftCommand.Recipe> recipes(class_3218 w,class_3222 p){
  String realm=atCourt(w,p);if(realm==null)return null;var out=new ArrayList<CorrectedGearCraftCommand.Recipe>();
  for(String id:new TreeSet<>(recipes.ids())){var r=recipes.recipe(id);if(!r.realm().equals(realm))continue;String slug=id.substring(id.lastIndexOf('/')+1);String label=gear.label(id);out.add(new CorrectedGearCraftCommand.Recipe(slug,label,r.profession(),r.tier(),r.frameCount(),r.frame(),r.commonCount(),r.common()));}
  return out.size()==42?List.copyOf(out):null;
 }
 Stage33GearCommand.Result request(class_3218 w,class_3222 p,String slug,int minimumGrade){
  if(w==null||p==null||slug==null||!slug.matches("[a-z0-9_]{1,64}")||minimumGrade<1||minimumGrade>3||!host.ready(w,p))return Stage33GearCommand.Result.DENIED;
  if(fence.frozen(p.method_5667()))return Stage33GearCommand.Result.BUSY;
  String realm=atCourt(w,p);if(realm==null||!host.exactFrameDebitJournal(fence.scope(),Stage33BasicCraftProjection.INDEX,CorrectedGearFrameDebit.SCHEMA))return Stage33GearCommand.Result.DENIED;
  var recipe=recipes.recipe("origins_equipment:"+realm.toLowerCase(Locale.ROOT)+"/"+slug);if(recipe==null||minimumGrade<recipe.tier())return Stage33GearCommand.Result.DENIED;
  long now=w.method_8510(),head=host.settledOwnerRevision(w,p);var offer=host.offer(w,p,recipe,minimumGrade);if(offer==null||offer.scope()==null||offer.serial()==null||offer.rank()<minimumGrade||offer.rank()>3||head<0||head==Long.MAX_VALUE)return Stage33GearCommand.Result.DENIED;
  var s=offer.scope();if(!s.valid()||!s.deployment(fence.scope())||!s.owner().equals(p.method_5667())||!s.session().equals(p.method_45163().comp_1085())||s.observed()!=now||s.expires()-now>40||s.revision()!=head+1)return Stage33GearCommand.Result.DENIED;
  var before=host.snapshot(w,p);var q=new Stage33BasicCraftProjection.Request(s.owner(),offer.serial(),recipe.id(),realm,recipe.profession(),offer.rank(),minimumGrade);
  var proposed=CorrectedGearPlanProjection.craft(s,before,recipes,gear,q,w.method_30349(),quality,offer.visual(),offer.loadedProfile());if(proposed==null)return Stage33GearCommand.Result.DENIED;
  var m=proposed.mark();var materials=CorrectedGearFrameDebit.project(m,recipes,before,proposed.projected().expected(),w.method_30349());
  var rank=CorrectedGearAdmissionProof.verify(host.previewEarnedRank(w,p,m),m,CorrectedGearAdmissionProof.PREVIEW_RANK,now,rankKey,false,null);boolean frameRank=host.independentCurrentRankFrame(w,p,m);if(materials==null||rank==null&&!frameRank)return Stage33GearCommand.Result.DENIED;
  CorrectedGearAdmissionProof visual=null;
  if(offer.visual()!=null){visual=CorrectedGearAdmissionProof.verify(host.previewLoadedVisualProof(w,p,m),m,CorrectedGearAdmissionProof.VISUAL,now,visualKey,false,host.reviewedLoadedVisualProfile(fence.scope()));if(visual==null)return Stage33GearCommand.Result.DENIED;}
  if(!host.exactCreditedFrameDebit(w,p,m,materials))return Stage33GearCommand.Result.DENIED;
  if(!realm.equals(atCourt(w,p))||w.method_8510()!=now||host.settledOwnerRevision(w,p)!=head||!CorrectedGearSavedProjection.same(before,host.snapshot(w,p)))return Stage33GearCommand.Result.BUSY;
  var rank2=CorrectedGearAdmissionProof.verify(host.previewEarnedRank(w,p,m),m,CorrectedGearAdmissionProof.PREVIEW_RANK,now,rankKey,false,null);if((rank!=null?rank2==null||!rank.same(rank2):!frameRank||!host.independentCurrentRankFrame(w,p,m))||!host.exactCreditedFrameDebit(w,p,m,materials))return Stage33GearCommand.Result.DENIED;
  if(visual!=null){var v2=CorrectedGearAdmissionProof.verify(host.previewLoadedVisualProof(w,p,m),m,CorrectedGearAdmissionProof.VISUAL,now,visualKey,false,host.reviewedLoadedVisualProfile(fence.scope()));if(v2==null||!visual.same(v2))return Stage33GearCommand.Result.DENIED;}
  var status=host.enqueueExactCraft(w,p,proposed,materials);return status==null?Stage33GearCommand.Result.DENIED:status;
 }
}
