package origins.workshop;

import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_7225;

/** One exact earned harvest material, detached native inventory projection.
 * No node registration, harvest authority, attachment write or inventory mutation.
 * Same shared capture-stock marker as recipe/throw; full loaded registry mandatory. */
final class NativeCaptureHarvestProjection {
 private NativeCaptureHarvestProjection(){}
 static class_1799[] project(NativeCaptureStockReceipt.Mark mark,class_1799[] inventory,class_7225.class_7874 registry){
  var stock=NativeCaptureBallStock.fingerprints(registry);
  return stock==null?null:projectExact(mark,inventory,registry,stock);
 }
 /** Explicit vanilla copper-only detached fixture: actual Copper registry required even here;
  * synthetic Apricorn/Ball digests cannot admit their stock or enter production projection. */
 static class_1799[] detachedCopperFixture(NativeCaptureStockReceipt.Mark mark,class_1799[] inventory,
                                           class_7225.class_7874 registry,Map<String,String> stock){
  if(mark==null||!"harvest_raw_copper".equals(mark.action())||stock==null||
     !Objects.equals(stock.get(NativeCaptureBallStock.RAW),NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.RAW,registry))||
     !Objects.equals(stock.get(NativeCaptureBallStock.METAL),NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.METAL,registry)))return null;
  return projectExact(mark,inventory,registry,stock);
 }
 private static class_1799[] projectExact(NativeCaptureStockReceipt.Mark mark,class_1799[] inventory,
                                          class_7225.class_7874 registry,Map<String,String> stock){
  if(!NativeCaptureStockReceipt.valid(mark)||!Set.of("harvest_apricorn","harvest_raw_copper").contains(mark.action())||
     !stock.equals(NativeCaptureStockReceipt.stock(mark)))return null;
  String item=mark.action().equals("harvest_apricorn")?NativeCaptureBallStock.APR:NativeCaptureBallStock.RAW;
  var before=NativeCaptureSupplyProjection.read(inventory,registry,stock);
  var after=NativeCaptureStockReceipt.expected(mark,before);
  if(after==null)return null;
  int slot=-1;
  for(int i=0;i<41;i++)if(!Objects.equals(before.get(i),after.get(i))){
   if(slot!=-1||i>=36)return null;
   slot=i;
  }
  if(slot<0)return null;
  var old=before.get(slot);var next=after.get(slot);
  if(next==null||!next.plainStock()||!item.equals(next.item())||
     !stock.get(item).equals(next.digest())||next.count()!=(old==null?1:old.count()+1))return null;
  var output=inventory.clone();
  if(old==null)output[slot]=NativeCaptureBallStock.stock(item,1);
  else{
   if(!old.plainStock()||!item.equals(old.item())||!stock.get(item).equals(old.digest())||inventory[slot].method_7914()<next.count())return null;
   output[slot]=inventory[slot].method_46651(next.count());
  }
  return output[slot]!=null&&after.equals(NativeCaptureSupplyProjection.read(output,registry,stock))?output:null;
 }
}
