package origins.workshop;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.minecraft.class_155;
import net.minecraft.class_2487;
import net.minecraft.class_2509;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
final class NativeCaptureBarterReceiptTest{
 static void need(boolean b){if(!b)throw new AssertionError("typed native barter receipt");}
 static String id(int n){return new UUID(0,n).toString();}
 static NativeCaptureBarterReceipt.Mark mark(NativeCaptureBarterReceipt.Identity i,NativeCaptureBarterProjection.Side s,String prior,List<String> digests){
  var before=new NativeCaptureCreditHead.Head(i.owner(),i.world(),i.realm(),i.revision()-1,prior,s.creditsBefore(),digests);
  var after=new NativeCaptureCreditHead.Head(i.owner(),i.world(),i.realm(),i.revision(),i.nonce(),s.creditsAfter(),digests);
  return new NativeCaptureBarterReceipt.Mark(i,prior,NativeCaptureStockReceipt.inventoryDigest(s.before()),NativeCaptureStockReceipt.inventoryDigest(s.after()),s.creditsBefore(),s.creditsAfter(),digests,NativeCaptureCreditHead.digest(before),NativeCaptureCreditHead.digest(after));
 }
 static NativeCaptureStockReceipt.Mark old(int actor,int session,int nonce,List<Integer> before,List<Integer> after,List<String> stock,String action){
  var i=new NativeCaptureStockReceipt.Identity(id(actor),id(99),id(session),id(nonce),"Articuno",FinalPhysicalStageScope.GEOMETRY,FinalPhysicalStageScope.STAGE,NativeCaptureStockReceipt.SURVEY,NativeCaptureStockReceipt.RECIPE,NativeCaptureBallStock.RELEASE,8,90,0);
  return new NativeCaptureStockReceipt.Mark(i,action,"f".repeat(64),"1".repeat(64),"2".repeat(64),before,after,stock);
 }
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var type=AttachmentRegistry.<NativeCaptureBarterReceipt.Mark>create(class_2960.method_60654(NativeCaptureBarterReceipt.ID),b->b.persistent(NativeCaptureBarterReceipt.CODEC).copyOnDeath());
  var historical=AttachmentRegistry.<NativeCaptureStockReceipt.Mark>create(class_2960.method_60654(NativeCaptureStockReceipt.ID),b->b.persistent(NativeCaptureStockReceipt.CODEC).copyOnDeath());
  var v2=AttachmentRegistry.<NativeCaptureStockV2Receipt.Mark>create(class_2960.method_60654(NativeCaptureStockV2Receipt.ID),b->b.persistent(NativeCaptureStockV2Receipt.CODEC).copyOnDeath());
  var stock=Map.of(NativeCaptureBallStock.APR,"a".repeat(64),NativeCaptureBallStock.BALL,"b".repeat(64),NativeCaptureBallStock.RAW,NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.RAW,reg),NativeCaptureBallStock.METAL,NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.METAL,reg));
  var digests=NativeCaptureSupplyProjection.ITEMS.stream().map(stock::get).toList();String APR=NativeCaptureBallStock.APR,METAL=NativeCaptureBallStock.METAL;
  var a=new ArrayList<NativeCaptureSupplyProjection.Cell>(Collections.nCopies(41,null));var b=new ArrayList<NativeCaptureSupplyProjection.Cell>(Collections.nCopies(41,null));
  a.set(0,new NativeCaptureSupplyProjection.Cell(APR,stock.get(APR),8,true));b.set(3,new NativeCaptureSupplyProjection.Cell(METAL,stock.get(METAL),2,true));
  var aa=new ArrayList<>(a);aa.set(0,new NativeCaptureSupplyProjection.Cell(APR,stock.get(APR),4,true));aa.set(1,new NativeCaptureSupplyProjection.Cell(METAL,stock.get(METAL),1,true));
  var bb=new ArrayList<>(b);bb.set(3,new NativeCaptureSupplyProjection.Cell(METAL,stock.get(METAL),1,true));bb.set(0,new NativeCaptureSupplyProjection.Cell(APR,stock.get(APR),4,true));
  var x=new NativeCaptureBarterProjection.Side(id(1),List.of(8,0,0,0),List.of(4,0,1,0),a,aa);
  var y=new NativeCaptureBarterProjection.Side(id(2),List.of(0,0,2,0),List.of(4,0,1,0),b,bb);
  var priorA=old(1,6,11,List.of(7,0,0,0),x.creditsBefore(),digests,"harvest_apricorn");
  var priorB=old(2,7,12,List.of(0,1,1,0),y.creditsBefore(),digests,"blacksmith_refine");
  var ia=new NativeCaptureBarterReceipt.Identity(id(1),id(99),id(100),id(20),id(21),id(200),"Articuno","apricorn","9".repeat(64),"3".repeat(64),9,1,100,NativeCaptureBarterReceipt.STOCK_SOURCE);
  var ib=new NativeCaptureBarterReceipt.Identity(id(2),id(99),id(100),id(22),id(23),id(200),"Articuno","metal","9".repeat(64),"4".repeat(64),9,1,100,NativeCaptureBarterReceipt.STOCK_SOURCE);
  var ma=mark(ia,x,id(11),digests);var mb=mark(ib,y,id(12),digests);
  need(NativeCaptureBarterReceipt.pair(ma,mb)&&NativeCaptureBarterReceipt.previous(ma,ma.creditHeadBefore(),priorA,null)&&NativeCaptureBarterReceipt.previous(mb,mb.creditHeadBefore(),priorB,null));
  need(!NativeCaptureBarterReceipt.previous(ma,ma.creditHeadBefore(),priorB,null)&&!NativeCaptureBarterReceipt.previous(ma,ma.creditHeadAfter(),priorA,null));
  var next=NativeCaptureCreditHead.exact(ma.creditHeadAfter(),priorA,ma);need(next!=null&&next.revision()==9&&next.credits().equals(x.creditsAfter()));
  need(NativeCaptureCreditHead.exact(ma.creditHeadBefore(),priorA,ma)==null); // stale historical marker cannot become current
  var ops=reg.method_57093(class_2509.field_11560);var encoded=NativeCaptureBarterReceipt.CODEC.encodeStart(ops,ma).getOrThrow();
  need(ma.equals(NativeCaptureBarterReceipt.CODEC.parse(ops,encoded).getOrThrow()));
  need(NativeCaptureBarterReceipt.descriptor(type)&&NativeCaptureStockReceipt.descriptor(historical));
  var ta=new NativeCaptureBarterReceipt.SideTicket(ma,x,ma.creditHeadBefore(),priorA,null,null);var tb=new NativeCaptureBarterReceipt.SideTicket(mb,y,mb.creditHeadBefore(),priorB,null,null);
  var t=new NativeCaptureBarterReceipt.Ticket(ta,tb,null,reg,Thread.currentThread());
  need(NativeCaptureBarterReceipt.exactTicket(t)&&NativeCaptureBarterReceipt.readback(t,type,historical,v2,v->true)==null);
  need(!NativeCaptureBarterReceipt.sameRoot(new class_2487(),ta,type,historical,v2,reg)); // no genuine loaded Cobblemon registry or file
  var wrong=new NativeCaptureBarterReceipt.SideTicket(mb,y,mb.creditHeadBefore(),priorA,null,null);need(!NativeCaptureBarterReceipt.exactTicket(new NativeCaptureBarterReceipt.Ticket(ta,wrong,null,reg,Thread.currentThread())));
  need(NativeCaptureBarterWriter.explicitReview(false,null,null,null,null).begin(null,null,null,null)==null);
  try{NativeCaptureBarterWriter.explicitReview(true,null,type,historical,v2);throw new AssertionError("unapproved paired writer mounted");}catch(IllegalStateException accepted){}
  System.out.println("PASS typed separate native barter side marker, historical stock credit head exact / stale refusal, distinct joint receipt scope, literal native registry/file absence fail closed");
 }
}
