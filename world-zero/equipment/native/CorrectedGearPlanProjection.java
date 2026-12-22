package origins.equipment;

import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.class_1799;
import net.minecraft.class_7225;
import origins.qa.lifecycle.CorrectedOwnerPermit;

/** Deterministic, detached proposal builder. Neither reservation, admission, rank/title authorization,
 * issuance, inventory mutation nor loaded-profile approval is performed here. */
final class CorrectedGearPlanProjection{
 record Proposal(CorrectedGearReceipt.Mark mark,CorrectedOwnerPermit.Plan common,CorrectedGearReceipt.Projection projected){}
 private CorrectedGearPlanProjection(){}
 private static Proposal finish(CorrectedGearReceipt.Mark mark,Stage33GearSlotProjection.Snapshot before,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,Stage33GearSlotProjection.Authority titles,class_7225.class_7874 lookup,SecretKey quality,Stage33BasicVisualStackFactory.Seat seat){
  if(!CorrectedGearReceipt.valid(mark))return null;var projected=CorrectedGearReceipt.project(mark,before,recipes,gear,titles,lookup,quality,seat);String sha=CorrectedGearReceipt.planSha(mark);if(projected==null||sha==null)return null;
  var s=mark.scope();var common=new CorrectedOwnerPermit.Plan(s.stage(),s.geometry(),s.packset(),s.world(),s.deployment(),s.owner(),s.session(),s.nonce(),mark.lane(),s.revision(),s.observed(),s.expires(),sha);
  return s.matches(common,mark.lane(),sha)?new Proposal(mark,common,projected):null;
 }
 static Proposal craft(CorrectedGearScope scope,Stage33GearSlotProjection.Snapshot before,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,Stage33BasicCraftProjection.Request request,class_7225.class_7874 lookup,SecretKey quality,Stage33BasicVisualStackFactory.Seat visualSeat,String loadedProfile){
  if(scope==null||!scope.valid()||before==null||request==null||!scope.owner().equals(before.owner())||!scope.owner().equals(request.owner())||lookup==null||recipes==null||gear==null)return null;
  boolean visual=visualSeat!=null;if(visual?(!CorrectedGearReceipt.hash(loadedProfile)||scope.packset().equals(loadedProfile)||!visualSeat.accepts(gear)||!visualSeat.matches(scope.owner(),scope.session(),lookup)):!CorrectedGearReceipt.NONE.equals(loadedProfile))return null;
  var p=visual?Stage33BasicCraftProjection.projectVisual(recipes,gear,request,before,quality,visualSeat):Stage33BasicCraftProjection.project(recipes,gear,request,before,quality);if(p==null)return null;
  String appearance=visual?CorrectedGearTitle.VISUAL:CorrectedGearTitle.PLAIN;var title=CorrectedGearTitle.markOrdinary(p.output(),appearance);if(title==null)return null;
  var cells=p.inventory().clone();cells[p.outputSlot()]=title;var after=new Stage33GearSlotProjection.Snapshot(before.owner(),before.selected(),cells,before.virtual());
  String fp=CorrectedGearSlotProjection.fingerprint(title,lookup),a=CorrectedGearSavedProjection.digest(before,lookup),b=CorrectedGearSavedProjection.digest(after,lookup);
  if(fp==null||a==null||b==null)return null;
  var detail=new Stage33BasicCraftReceipt.Detail(request.id(),request.realm(),request.profession(),request.rank(),request.requestedGrade(),p.grade(),p.outputSlot(),request.instance(),scope.observed(),scope.revision(),a,b,Stage33BasicCraftProjection.INDEX,fp);
  var mark=new CorrectedGearReceipt.Mark(scope,CorrectedGearReceipt.CRAFT,appearance,loadedProfile,fp,Optional.of(detail),Optional.empty());
  return finish(mark,before,recipes,gear,null,lookup,quality,visualSeat);
 }
 static Proposal move(CorrectedGearScope scope,Stage33GearSlotProjection.Snapshot before,Stage33GearSlotProjection.Slot slot,int bag,boolean equip,Stage33GearSlotProjection.Authority titles,class_7225.class_7874 lookup,String loadedProfile){
  if(scope==null||!scope.valid()||before==null||!scope.owner().equals(before.owner())||slot==null||bag<0||bag>=36||titles==null||lookup==null)return null;
  var item=equip?before.stack(bag):before.slot(slot);var id=Stage33GearSlotProjection.identity(item);if(id==null||!CorrectedGearTitle.correctedOrdinary(item))return null;
  boolean visual=CorrectedGearReceipt.requiresLoadedVisual(item);if(visual?(!CorrectedGearReceipt.hash(loadedProfile)||scope.packset().equals(loadedProfile)):!CorrectedGearReceipt.NONE.equals(loadedProfile))return null;
  var after=CorrectedGearSlotProjection.move(before,slot,bag,equip,titles);if(after==null)return null;
  String fp=CorrectedGearSlotProjection.fingerprint(item,lookup),a=CorrectedGearSavedProjection.digest(before,lookup),b=CorrectedGearSavedProjection.digest(after,lookup);
  if(fp==null||a==null||b==null)return null;
  var detail=new Stage33GearOperationReceipt.Move(slot.name(),bag,before.selected(),equip,id.instance(),id.epoch(),scope.revision(),scope.observed(),a,b);
  return finish(new CorrectedGearReceipt.Mark(scope,CorrectedGearReceipt.MOVE,CorrectedGearReceipt.TITLE_MOVE,loadedProfile,fp,Optional.empty(),Optional.of(detail)),before,null,null,titles,lookup,null,null);
 }
}
