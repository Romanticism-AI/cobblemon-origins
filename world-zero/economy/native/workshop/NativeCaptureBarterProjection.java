package origins.workshop;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_7225;
/** Exact detached dual native capture stock projection. All real stock item
 * identities/fingerprints require full loaded Cobblemon+Minecraft registry.
 * No owner lock, actual inventory write, save, signer or registration. */
final class NativeCaptureBarterProjection{
 record Side(String owner,List<Integer> creditsBefore,List<Integer> creditsAfter,List<NativeCaptureSupplyProjection.Cell> before,List<NativeCaptureSupplyProjection.Cell> after){
  Side{creditsBefore=List.copyOf(creditsBefore);creditsAfter=List.copyOf(creditsAfter);before=Collections.unmodifiableList(new ArrayList<>(before));after=Collections.unmodifiableList(new ArrayList<>(after));}
 }
 record Plan(String world,String trade,Side apricorn,Side metal){}
 record Pair(class_1799[] apricornAfter,class_1799[] metalAfter){
  Pair{apricornAfter=apricornAfter.clone();metalAfter=metalAfter.clone();}
  @Override public class_1799[] apricornAfter(){return apricornAfter.clone();}
  @Override public class_1799[] metalAfter(){return metalAfter.clone();}
 }
 private NativeCaptureBarterProjection(){}
 static boolean scope(Plan p){
  return p!=null&&p.apricorn!=null&&p.metal!=null&&NativeCaptureStockReceipt.uuid(p.world)&&NativeCaptureStockReceipt.uuid(p.trade)&&
    NativeCaptureStockReceipt.uuid(p.apricorn.owner)&&NativeCaptureStockReceipt.uuid(p.metal.owner)&&
    new HashSet<>(List.of(p.world,p.trade,p.apricorn.owner,p.metal.owner)).size()==4;
 }
 static boolean stock(Map<String,String> s){return s!=null&&s.keySet().equals(Set.copyOf(NativeCaptureSupplyProjection.ITEMS))&&s.values().stream().distinct().count()==4&&s.values().stream().allMatch(NativeCaptureStockReceipt::hash);}
 static boolean valid(Plan p,Map<String,String> stock){
  if(!scope(p)||!stock(stock))return false;
  return Objects.equals(p.apricorn.after,expected(p.apricorn,NativeCaptureBallStock.APR,4,NativeCaptureBallStock.METAL,1,stock))&&
         Objects.equals(p.metal.after,expected(p.metal,NativeCaptureBallStock.METAL,1,NativeCaptureBallStock.APR,4,stock));
 }
 static List<NativeCaptureSupplyProjection.Cell> expected(Side s,String offer,int count,String receive,int amount,Map<String,String> stock){
  if(s==null||!stock(stock)||!NativeCaptureSupplyProjection.credits(s.creditsBefore)||!NativeCaptureSupplyProjection.credits(s.creditsAfter)||
     !Set.of(NativeCaptureBallStock.APR,NativeCaptureBallStock.METAL).contains(offer)||!Set.of(NativeCaptureBallStock.APR,NativeCaptureBallStock.METAL).contains(receive)||
     offer.equals(receive)||count!=(offer.equals(NativeCaptureBallStock.APR)?4:1)||amount!=(receive.equals(NativeCaptureBallStock.APR)?4:1)||
     s.before.size()!=41||s.after.size()!=41||NativeCaptureStockReceipt.inventoryDigest(s.before)==null||NativeCaptureStockReceipt.inventoryDigest(s.after)==null)return null;
  int a=NativeCaptureSupplyProjection.ITEMS.indexOf(offer),b=NativeCaptureSupplyProjection.ITEMS.indexOf(receive);
  if(s.creditsBefore.get(a)<count||(long)s.creditsBefore.get(b)+amount>Integer.MAX_VALUE)return null;
  var credits=new ArrayList<>(s.creditsBefore);credits.set(a,credits.get(a)-count);credits.set(b,credits.get(b)+amount);
  if(!credits.equals(s.creditsAfter))return null;
  var cells=new ArrayList<>(s.before);int remaining=count;
  for(int i=0;i<36&&remaining>0;i++){
   var c=cells.get(i);
   if(c==null||!c.plainStock()||!offer.equals(c.item())||!stock.get(offer).equals(c.digest()))continue;
   int n=Math.min(c.count(),remaining);remaining-=n;int left=c.count()-n;
   cells.set(i,left==0?null:new NativeCaptureSupplyProjection.Cell(c.item(),c.digest(),left,true));
  }
  if(remaining!=0)return null;
  remaining=amount;
  for(int i=0;i<36&&remaining>0;i++){
   var c=cells.get(i);
   if(c==null||!c.plainStock()||!receive.equals(c.item())||!stock.get(receive).equals(c.digest())||c.count()==64)continue;
   int n=Math.min(64-c.count(),remaining);remaining-=n;cells.set(i,new NativeCaptureSupplyProjection.Cell(c.item(),c.digest(),c.count()+n,true));
  }
  for(int i=0;i<36&&remaining>0;i++)if(cells.get(i)==null){
   int n=Math.min(64,remaining);remaining-=n;cells.set(i,new NativeCaptureSupplyProjection.Cell(receive,stock.get(receive),n,true));
  }
  return remaining==0?Collections.unmodifiableList(cells):null;
 }
 private static class_1799[] nativeSide(Side side,class_1799[] original,class_7225.class_7874 registry,Map<String,String> stock){
  if(!side.before.equals(NativeCaptureSupplyProjection.read(original,registry,stock)))return null;
  var out=original.clone();
  for(int i=0;i<36;i++){
   var a=side.before.get(i);var b=side.after.get(i);if(Objects.equals(a,b))continue;
   if(b==null){out[i]=class_1799.field_8037;continue;}
   if(!b.plainStock()||!stock.getOrDefault(b.item(),"").equals(b.digest()))return null;
   if(a!=null&&a.plainStock()&&a.item().equals(b.item())&&a.digest().equals(b.digest())){
    if(original[i].method_7914()<b.count())return null;
    out[i]=original[i].method_46651(b.count());
   }else{
    out[i]=NativeCaptureBallStock.stock(b.item(),b.count());if(out[i]==null)return null;
   }
  }
  return side.after.equals(NativeCaptureSupplyProjection.read(out,registry,stock))?out:null;
 }
 static Pair project(Plan p,class_1799[] apricorn,class_1799[] metal,class_7225.class_7874 registry){
  var stock=NativeCaptureBallStock.fingerprints(registry);if(!valid(p,stock))return null;
  var a=nativeSide(p.apricorn,apricorn,registry,stock);var b=nativeSide(p.metal,metal,registry,stock);
  return a==null||b==null?null:new Pair(a,b);
 }
}
