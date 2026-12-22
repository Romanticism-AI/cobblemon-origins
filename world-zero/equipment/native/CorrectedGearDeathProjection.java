package origins.equipment;

import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_7225;

/** Detached death custody projection. Keeps actual marked physical title cells only;
 * non-marked loot follows stock death, virtual titles retain existing Fabric copyOnDeath.
 * Prior primary file and authenticated complete title/binding proof are separate host checks. */
final class CorrectedGearDeathProjection{
 record Plan(Stage33GearSlotProjection.Snapshot before,Stage33GearSlotProjection.Snapshot retained,Set<Integer> physical,CorrectedGearReconnectProjection.Envelope prior){
  Plan{physical=Set.copyOf(physical);}
 }
 static Plan plan(Stage33GearSlotProjection.Snapshot before,CorrectedGearReconnectProjection.Envelope prior,class_7225.class_7874 reg){
  if(before==null||!CorrectedGearReconnectProjection.reconcileCustody(before,prior,reg))return null;
  var cells=new class_1799[41];var marked=new TreeSet<Integer>();
  for(int i=0;i<41;i++){var item=before.stack(i);if(CorrectedGearTitle.correctedOrdinary(item)){marked.add(i);cells[i]=item;}else cells[i]=class_1799.field_8037;}
  if(marked.isEmpty()&&before.virtual().isEmpty())return null;
  var retained=new Stage33GearSlotProjection.Snapshot(before.owner(),before.selected(),cells,before.virtual());
  return CorrectedGearReconnectProjection.reconcileCustody(retained,prior,reg)?new Plan(before,retained,marked,prior):null;
 }
 static boolean physicalEquals(Stage33GearSlotProjection.Snapshot a,Stage33GearSlotProjection.Snapshot b){if(a==null||b==null||!a.owner().equals(b.owner())||a.selected()!=b.selected())return false;for(int i=0;i<41;i++)if(!class_1799.method_7973(a.stack(i),b.stack(i)))return false;return true;}
 static boolean oldAfter(Plan p,Stage33GearSlotProjection.Snapshot old,boolean stockKeep){return p!=null&&CorrectedGearSavedProjection.same(stockKeep?p.before():p.retained(),old);}
 /** A non-keep stock replacement must be empty except exact copied marked cells; unexpected ordinary stock quarantines rather than overwrites. */
 static Stage33GearSlotProjection.Snapshot replacement(Plan p,Stage33GearSlotProjection.Snapshot old,Stage33GearSlotProjection.Snapshot replacement,boolean stockKeep,class_7225.class_7874 reg){
  if(!oldAfter(p,old,stockKeep)||replacement==null||!old.owner().equals(replacement.owner()))return null;
  if(stockKeep)return physicalEquals(old,replacement)?new Stage33GearSlotProjection.Snapshot(old.owner(),old.selected(),cells(replacement),old.virtual()):null;
  var result=cells(replacement);var seen=new HashSet<Integer>();
  for(int i=0;i<41;i++){
   if(p.physical().contains(i)){if(!result[i].method_7960()&&!class_1799.method_7973(result[i],old.stack(i)))return null;result[i]=old.stack(i);seen.add(i);}
   else if(!result[i].method_7960())return null;
  }
  if(!seen.equals(p.physical()))return null;
  var next=new Stage33GearSlotProjection.Snapshot(old.owner(),old.selected(),result,old.virtual());return CorrectedGearReconnectProjection.reconcileCustody(next,p.prior(),reg)?next:null;
 }
 private static class_1799[] cells(Stage33GearSlotProjection.Snapshot s){var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=s.stack(i);return a;}
 private CorrectedGearDeathProjection(){}
}
