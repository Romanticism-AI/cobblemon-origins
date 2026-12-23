package origins.equipment;

import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_7225;

/** Corrected atomic native pilot recipe projection: no old debit-then-genesis migration.
 * Exact real old pilot recipe templates, all41 physical/virtual snapshots and reserve retained.
 * Native host independently checks actual earned material/drop credit, practice, affinity and save. */
final class CorrectedSignatureCraftProjection{
 record Request(UUID owner,UUID serial,String recipe,int outputSlot){}
 record Debit(int slot,String key,int grade,int before,int after){}
 record Result(Stage33GearSlotProjection.Snapshot expected,class_1799 title,List<Debit> debits){Result{title=title.method_7972();debits=List.copyOf(debits);}@Override public class_1799 title(){return title.method_7972();}}
 private static boolean unit(class_1799 stack,class_1799 template){
  if(stack==null||stack.method_7960()||stack.method_7947()<1||stack.method_7947()>stack.method_7914())return false;
  var one=stack.method_7972();one.method_7939(1);return class_1799.method_31577(one,template);
 }
 static Result project(Request q,Stage33GearSlotProjection.Snapshot before,Stage33CompleteSignatureVisualFactory.Seat visual,UUID session,class_7225.class_7874 registry){
  if(q==null||before==null||!Stage33GearOperationReceipt.uuid(q.owner())||!Stage33GearOperationReceipt.uuid(q.serial())||q.owner().equals(q.serial())||!q.owner().equals(before.owner())||q.outputSlot()<0||q.outputSlot()>=36||!before.stack(q.outputSlot()).method_7960()||visual==null||registry==null||!visual.matches(q.owner(),session,registry))return null;
  var r=CorrectedSignaturePilotPolicy.rule(q.recipe());if(r==null)return null;
  try{var cells=new class_1799[41];for(int i=0;i<41;i++)cells[i]=before.stack(i);var all=new ArrayList<class_1799>(Arrays.asList(cells));all.addAll(before.virtual().values());var seen=new HashSet<UUID>();
   for(var s:all)if(Stage33GearSlotProjection.marked(s)){var id=Stage33GearSlotProjection.identity(s);if(id==null||!id.owner().equals(q.owner())||id.instance().equals(q.serial())||!seen.add(id.instance())||!CorrectedGearTitle.correctedAny(s))return null;}
   var debits=new ArrayList<Debit>();
   for(var charge:r.debits()){var template=NativePilotSignatureDebits.definition(charge.definition(),registry);int left=charge.units();
    for(int i=0;i<36&&left>0;i++)if(unit(cells[i],template)){int old=cells[i].method_7947(),take=Math.min(old,left),after=old-take;debits.add(new Debit(i,charge.key(),charge.grade(),old,after));left-=take;if(after==0)cells[i]=class_1799.field_8037;else cells[i].method_7939(after);}
    if(left!=0)return null;
   }
   int reserved=0;for(int def:r.reserveDefinitions()){var template=NativePilotSignatureDebits.definition(def,registry);for(int i=0;i<36;i++)if(unit(cells[i],template))reserved+=cells[i].method_7947();}
   if(reserved<r.reserveCount()||!cells[q.outputSlot()].method_7960())return null;
   var title=CorrectedSignatureTitle.expected(visual,r.item(),q.owner(),q.serial(),r.grade(),1);if(title==null)return null;cells[q.outputSlot()]=title;
   return new Result(new Stage33GearSlotProjection.Snapshot(before.owner(),before.selected(),cells,before.virtual()),title,debits);
  }catch(Exception|LinkageError refused){return null;}
 }
 private CorrectedSignatureCraftProjection(){}
}
