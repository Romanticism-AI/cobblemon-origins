package origins.workshop;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.minecraft.class_155;
import net.minecraft.class_2487;
import net.minecraft.class_2509;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
final class NativeCaptureStockV2ReceiptTest{
 static void need(boolean b){if(!b)throw new AssertionError("v2 stock continuation fixture");}
 static String id(int n){return new UUID(0,n).toString();}
 static NativeCaptureStockReceipt.Mark transition(int rev,int nonce,String action,List<Integer> before,List<Integer> after,List<NativeCaptureSupplyProjection.Cell> inv,List<NativeCaptureSupplyProjection.Cell> out,List<String> digests){
  var i=new NativeCaptureStockReceipt.Identity(id(1),id(99),id(20),id(nonce),"Articuno",FinalPhysicalStageScope.GEOMETRY,FinalPhysicalStageScope.STAGE,NativeCaptureStockReceipt.SURVEY,NativeCaptureStockReceipt.RECIPE,NativeCaptureBallStock.RELEASE,rev,150+rev,3);
  return new NativeCaptureStockReceipt.Mark(i,action,"9".repeat(64),NativeCaptureStockReceipt.inventoryDigest(inv),NativeCaptureStockReceipt.inventoryDigest(out),before,after,digests);
 }
 static NativeCaptureStockV2Receipt.Mark v2(NativeCaptureStockReceipt.Mark t,String priorNonce,long shared){
  var i=t.identity();var before=new NativeCaptureCreditHead.Head(i.owner(),i.world(),i.realm(),i.revision()-1,priorNonce,t.creditsBefore(),t.stockDigests());
  var after=new NativeCaptureCreditHead.Head(i.owner(),i.world(),i.realm(),i.revision(),i.nonce(),t.creditsAfter(),t.stockDigests());
  return new NativeCaptureStockV2Receipt.Mark(t,id(100),shared,"7".repeat(64),priorNonce,i.revision()==1?NativeCaptureStockV2Receipt.GENESIS:NativeCaptureCreditHead.digest(before),NativeCaptureCreditHead.digest(after));
 }
 static NativeCaptureSupplyProjection.Cell cell(String item,String digest,int n){return new NativeCaptureSupplyProjection.Cell(item,digest,n,true);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var type=AttachmentRegistry.<NativeCaptureStockV2Receipt.Mark>create(class_2960.method_60654(NativeCaptureStockV2Receipt.ID),b->b.persistent(NativeCaptureStockV2Receipt.CODEC).copyOnDeath());
  var historical=AttachmentRegistry.<NativeCaptureStockReceipt.Mark>create(class_2960.method_60654(NativeCaptureStockReceipt.ID),b->b.persistent(NativeCaptureStockReceipt.CODEC).copyOnDeath());
  var barter=AttachmentRegistry.<NativeCaptureBarterReceipt.Mark>create(class_2960.method_60654(NativeCaptureBarterReceipt.ID),b->b.persistent(NativeCaptureBarterReceipt.CODEC).copyOnDeath());
  var stock=Map.of(NativeCaptureBallStock.APR,"a".repeat(64),NativeCaptureBallStock.BALL,"b".repeat(64),NativeCaptureBallStock.RAW,NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.RAW,reg),NativeCaptureBallStock.METAL,NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.METAL,reg));
  var digests=NativeCaptureSupplyProjection.ITEMS.stream().map(stock::get).toList();String APR=NativeCaptureBallStock.APR,METAL=NativeCaptureBallStock.METAL,BALL=NativeCaptureBallStock.BALL;
  var a=new ArrayList<NativeCaptureSupplyProjection.Cell>(Collections.nCopies(41,null));a.set(0,cell(APR,stock.get(APR),8));
  var traded=new ArrayList<>(a);traded.set(0,cell(APR,stock.get(APR),4));traded.set(1,cell(METAL,stock.get(METAL),1));
  var side=new NativeCaptureBarterProjection.Side(id(1),List.of(8,0,0,0),List.of(4,0,1,0),a,traded);
  var historicalMark=NativeCaptureBarterReceiptTest.old(1,6,11,List.of(7,0,0,0),side.creditsBefore(),digests,"harvest_apricorn");
  var identity=new NativeCaptureBarterReceipt.Identity(id(1),id(99),id(100),id(20),id(21),id(200),"Articuno","apricorn","9".repeat(64),"3".repeat(64),9,1,100,NativeCaptureBarterReceipt.STOCK_SOURCE);
  var bm=NativeCaptureBarterReceiptTest.mark(identity,side,id(11),digests);
  var balls=new ArrayList<NativeCaptureSupplyProjection.Cell>(Collections.nCopies(41,null));balls.set(0,cell(BALL,stock.get(BALL),4));
  var craft=v2(transition(10,24,"artisan_assemble",side.creditsAfter(),List.of(0,0,0,4),traded,balls,digests),id(21),2);
  need(NativeCaptureStockV2Receipt.valid(craft)&&NativeCaptureStockV2Receipt.previous(craft,bm.creditHeadAfter(),historicalMark,bm,null));
  need(!NativeCaptureStockV2Receipt.previous(craft,bm.creditHeadAfter(),historicalMark,null,null)); // missing barter proof
  need(!NativeCaptureStockV2Receipt.previous(craft,historicalMark.beforeInventory(),historicalMark,bm,null));
  var readback=new NativeCaptureStockV2Receipt.Ticket(craft,bm.creditHeadAfter(),historicalMark,bm,null,traded,null,reg,Thread.currentThread());
  need(NativeCaptureStockV2Receipt.exact(readback)&&NativeCaptureStockV2Receipt.readback(readback,type,historical,barter,v->true)==null);
  need(!NativeCaptureStockV2Receipt.sameRoot(new class_2487(),readback,type,historical,barter));
  var withOneApr=new ArrayList<>(balls);withOneApr.set(1,cell(APR,stock.get(APR),1));
  var harvest=v2(transition(11,25,"harvest_apricorn",craft.transition().creditsAfter(),List.of(1,0,0,4),balls,withOneApr,digests),id(24),3);
  need(NativeCaptureStockV2Receipt.previous(harvest,craft.creditHeadAfter(),historicalMark,bm,craft));
  need(!NativeCaptureStockV2Receipt.previous(harvest,bm.creditHeadAfter(),historicalMark,bm,craft));
  need(NativeCaptureCreditHead.exactAll(harvest.creditHeadBefore(),historicalMark,bm,craft).revision()==10);
  // A later barter after additional v2 harvests explicitly consumes the
  // latest v2 credit head, not either old attachment.
  var seven=new ArrayList<>(balls);seven.set(1,cell(APR,stock.get(APR),7));
  var eight=new ArrayList<>(balls);eight.set(1,cell(APR,stock.get(APR),8));
  var later=v2(transition(18,31,"harvest_apricorn",List.of(7,0,0,4),List.of(8,0,0,4),seven,eight,digests),id(30),10);
  var nextTrade=new ArrayList<>(balls);nextTrade.set(1,cell(APR,stock.get(APR),4));nextTrade.set(2,cell(METAL,stock.get(METAL),1));
  var nextSide=new NativeCaptureBarterProjection.Side(id(1),List.of(8,0,0,4),List.of(4,0,1,4),eight,nextTrade);
  var nextIdentity=new NativeCaptureBarterReceipt.Identity(id(1),id(99),id(100),id(20),id(32),id(201),"Articuno","apricorn","9".repeat(64),"3".repeat(64),19,11,180,NativeCaptureBarterReceipt.STOCK_SOURCE);
  var nextBarter=NativeCaptureBarterReceiptTest.mark(nextIdentity,nextSide,id(31),digests);
  need(NativeCaptureBarterReceipt.previous(nextBarter,later.creditHeadAfter(),historicalMark,bm,later));
  need(!NativeCaptureBarterReceipt.previous(nextBarter,later.creditHeadAfter(),historicalMark,bm,null));
  var genesisBefore=new ArrayList<NativeCaptureSupplyProjection.Cell>(Collections.nCopies(41,null));var genesisAfter=new ArrayList<>(genesisBefore);genesisAfter.set(0,cell(APR,stock.get(APR),1));
  var genesis=v2(transition(1,26,"harvest_apricorn",List.of(0,0,0,0),List.of(1,0,0,0),genesisBefore,genesisAfter,digests),"",1);
  need(NativeCaptureStockV2Receipt.previous(genesis,NativeCaptureStockV2Receipt.GENESIS,null,null,null));
  need(!NativeCaptureStockV2Receipt.previous(genesis,NativeCaptureStockV2Receipt.GENESIS,historicalMark,null,null));
  var ops=reg.method_57093(class_2509.field_11560);var encoded=NativeCaptureStockV2Receipt.CODEC.encodeStart(ops,craft).getOrThrow();
  need(craft.equals(NativeCaptureStockV2Receipt.CODEC.parse(ops,encoded).getOrThrow()));
  need(NativeCaptureStockV2Receipt.CODEC.parse(ops,NativeCaptureStockReceipt.CODEC.encodeStart(ops,craft.transition()).getOrThrow()).result().isEmpty());
  need(NativeCaptureStockReceipt.CODEC.parse(ops,encoded).result().isEmpty());
  need(NativeCaptureStockV2Writer.explicitReview(false,null,null,null,null).begin(null,null,null)==null);
  try{NativeCaptureStockV2Writer.explicitReview(true,null,type,historical,barter);throw new AssertionError("unapproved stock v2 writer activated");}catch(IllegalStateException refused){}
  System.out.println("PASS separate native v2 codec, exact historical→barter→v2 craft→v2 harvest head chain, stale/missing/legacy alias refusal, no loaded registry/file/writer activation");
 }
}
