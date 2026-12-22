package origins.workshop;
import java.util.*;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
final class NativeCaptureBarterProjectionTest{
 static void need(boolean b){if(!b)throw new AssertionError("native capture barter projection");}
 static String uid(int n){return new UUID(0,n).toString();}
 static NativeCaptureSupplyProjection.Cell cell(String item,String digest,int n){return new NativeCaptureSupplyProjection.Cell(item,digest,n,true);}
 public static void main(String[] args){
  class_155.method_36208();class_2966.method_12851();var registry=class_7887.method_46817();
  var stock=Map.of(NativeCaptureBallStock.APR,"a".repeat(64),NativeCaptureBallStock.BALL,"b".repeat(64),NativeCaptureBallStock.RAW,NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.RAW,registry),NativeCaptureBallStock.METAL,NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.METAL,registry));
  String apr=NativeCaptureBallStock.APR,metal=NativeCaptureBallStock.METAL;
  var a=new ArrayList<NativeCaptureSupplyProjection.Cell>(Collections.nCopies(41,null));var b=new ArrayList<NativeCaptureSupplyProjection.Cell>(Collections.nCopies(41,null));
  a.set(0,cell(apr,stock.get(apr),8));b.set(3,cell(metal,stock.get(metal),2));
  var custom=new NativeCaptureSupplyProjection.Cell(metal,"e".repeat(64),1,false);a.set(40,custom);b.set(38,custom);
  var aa=new ArrayList<>(a);aa.set(0,cell(apr,stock.get(apr),4));aa.set(1,cell(metal,stock.get(metal),1));
  var bb=new ArrayList<>(b);bb.set(3,cell(metal,stock.get(metal),1));bb.set(0,cell(apr,stock.get(apr),4));
  var x=new NativeCaptureBarterProjection.Side(uid(1),List.of(8,0,0,0),List.of(4,0,1,0),a,aa);var y=new NativeCaptureBarterProjection.Side(uid(2),List.of(0,0,2,0),List.of(4,0,1,0),b,bb);
  var p=new NativeCaptureBarterProjection.Plan(uid(3),uid(4),x,y);need(NativeCaptureBarterProjection.valid(p,stock));
  need(!NativeCaptureBarterProjection.valid(new NativeCaptureBarterProjection.Plan(uid(3),uid(4),x,x),stock));
  var noCredit=new NativeCaptureBarterProjection.Side(uid(1),List.of(0,0,0,0),x.creditsAfter(),x.before(),x.after());
  need(!NativeCaptureBarterProjection.valid(new NativeCaptureBarterProjection.Plan(uid(3),uid(4),noCredit,y),stock));
  var shifted=new ArrayList<>(aa);shifted.set(1,null);shifted.set(2,cell(metal,stock.get(metal),1));
  need(!NativeCaptureBarterProjection.valid(new NativeCaptureBarterProjection.Plan(uid(3),uid(4),new NativeCaptureBarterProjection.Side(uid(1),x.creditsBefore(),x.creditsAfter(),a,shifted),y),stock));
  var full=new ArrayList<NativeCaptureSupplyProjection.Cell>(Collections.nCopies(41,new NativeCaptureSupplyProjection.Cell("minecraft:stone","f".repeat(64),64,false)));full.set(0,a.get(0));
  need(NativeCaptureBarterProjection.expected(new NativeCaptureBarterProjection.Side(uid(1),x.creditsBefore(),x.creditsAfter(),full,full),apr,4,metal,1,stock)==null);
  var nativeA=new class_1799[41];var nativeB=new class_1799[41];Arrays.fill(nativeA,class_1799.field_8037);Arrays.fill(nativeB,class_1799.field_8037);nativeB[3]=NativeCaptureBallStock.stock(metal,2);
  need(NativeCaptureBarterProjection.project(p,nativeA,nativeB,registry)==null);need(nativeB[3].method_7947()==2);
  System.out.println("PASS detached exact dual 4 Apricorn↔1 refined copper cell/credit projections, no capacity/alias/unearned bypass, full native mod registry absent refuses actual stack projection");
 }
}
