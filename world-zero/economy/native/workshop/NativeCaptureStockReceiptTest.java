package origins.workshop;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
final class NativeCaptureStockReceiptTest{
 static void need(boolean b){if(!b)throw new AssertionError("capture stock receipt fixture");}
 static String uuid(int n){return new UUID(0,n).toString();}
 static NativeCaptureStockReceipt.Identity id(int rev,int selected){return new NativeCaptureStockReceipt.Identity(uuid(1),uuid(2),uuid(3),uuid(10+rev),"Articuno",FinalPhysicalStageScope.GEOMETRY,FinalPhysicalStageScope.STAGE,NativeCaptureStockReceipt.SURVEY,NativeCaptureStockReceipt.RECIPE,NativeCaptureBallStock.RELEASE,rev,100+rev,selected);}
 static NativeCaptureStockReceipt.Mark mark(int rev,int selected,String action,List<Integer> credits,List<Integer> after,List<NativeCaptureSupplyProjection.Cell> before,List<NativeCaptureSupplyProjection.Cell> result,List<String> stock){return new NativeCaptureStockReceipt.Mark(id(rev,selected),action,"f".repeat(64),NativeCaptureStockReceipt.inventoryDigest(before),NativeCaptureStockReceipt.inventoryDigest(result),credits,after,stock);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var type=AttachmentRegistry.<NativeCaptureStockReceipt.Mark>create(class_2960.method_60654(NativeCaptureStockReceipt.ID),b->b.persistent(NativeCaptureStockReceipt.CODEC).copyOnDeath());
  var stock=Map.of(NativeCaptureBallStock.APR,"a".repeat(64),NativeCaptureBallStock.BALL,"b".repeat(64),NativeCaptureBallStock.RAW,NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.RAW,reg),NativeCaptureBallStock.METAL,NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.METAL,reg));var digests=NativeCaptureSupplyProjection.ITEMS.stream().map(stock::get).toList();
  var original=new class_1799[41];Arrays.fill(original,class_1799.field_8037);original[0]=NativeCaptureBallStock.stock(NativeCaptureBallStock.RAW,1);original[1]=WorkshopNativeProjectionTest.stack(WorkshopNativeProjection.outputText("cistern_fitting",1),reg);original[2]=NativeCaptureBallStock.stock(NativeCaptureBallStock.METAL,63);
  var result=original.clone();result[0]=class_1799.field_8037;result[2]=NativeCaptureBallStock.stock(NativeCaptureBallStock.METAL,64);
  var before=NativeCaptureSupplyProjection.read(original,reg,stock);var after=NativeCaptureSupplyProjection.read(result,reg,stock);
  var m=mark(2,0,"blacksmith_refine",List.of(0,1,0,0),List.of(0,0,1,0),before,after,digests);
  need(NativeCaptureStockReceipt.valid(m)&&after.equals(NativeCaptureStockReceipt.expected(m,before))&&!NativeCaptureStockReceipt.previous(null,m));
  var empty=original.clone();empty[0]=class_1799.field_8037;var previous=mark(1,0,"harvest_raw_copper",List.of(0,0,0,0),List.of(0,1,0,0),NativeCaptureSupplyProjection.read(empty,reg,stock),before,digests);need(NativeCaptureStockReceipt.previous(null,previous)&&NativeCaptureStockReceipt.previous(previous,m)&&!NativeCaptureStockReceipt.previous(m,m));
  var root=NativeCaptureStockReceipt.fixture(new class_2487(),m,type,reg);
  need(m.equals(NativeCaptureStockReceipt.extract(root,type,reg))&&!NativeCaptureStockReceipt.sameRoot(root,m,before,type,reg));
  var balls=new ArrayList<NativeCaptureSupplyProjection.Cell>(Collections.nCopies(41,null));var ball=new NativeCaptureSupplyProjection.Cell(NativeCaptureBallStock.BALL,stock.get(NativeCaptureBallStock.BALL),2,true);balls.set(0,ball);balls.set(3,ball);var thrown=new ArrayList<>(balls);thrown.set(3,new NativeCaptureSupplyProjection.Cell(ball.item(),ball.digest(),1,true));
  var throwMark=mark(3,3,"ball_throw",List.of(0,0,1,2),List.of(0,0,1,1),balls,thrown,digests);need(thrown.equals(NativeCaptureStockReceipt.expected(throwMark,balls)));
  var wrong=new ArrayList<>(balls);wrong.set(0,thrown.get(3));need(NativeCaptureStockReceipt.expected(mark(3,3,"ball_throw",throwMark.creditsBefore(),throwMark.creditsAfter(),balls,wrong,digests),balls)==null);
  need(NativeCaptureRecipeWriter.explicitReview(false,null,null).begin(null,null,null)==null);try{NativeCaptureRecipeWriter.explicitReview(true,null,type);throw new AssertionError("unapproved writer enabled");}catch(IllegalStateException expected){}
  System.out.println("PASS stock receipt shared earned credit/revision, exact detached native refinery, repair retained, selected-only throw debit, actual Cobblemon registry absence refused, writer OFF");
 }
}
