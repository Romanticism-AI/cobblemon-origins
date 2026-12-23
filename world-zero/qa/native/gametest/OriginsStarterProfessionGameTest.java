package origins.workshop;
import java.util.*;
import java.nio.charset.StandardCharsets;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Actual released item registry, physical stock InteractionEntity strike
 * and corrected starter issue/harvest inventory projection. Detached
 * GameTest stock actor only: no online identity, fence, writer or payout. */
public final class OriginsStarterProfessionGameTest implements FabricGameTest {
 private static String id(int i){return new UUID(0,i).toString();}
 private static String h(int i){return String.format("%064x",i);}
 private static final String STAGE="cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65",GEOM="60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba",PACK="ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390",ISSUE="5ee64492d5ad3d50c93c2df1ce9f3fe84cebbe89fc7a119e58b072b372b25173",HARVEST="b77d4345cd92d98812494981f4fc415b3f71e23f3ee065a3d8ccf2c35f4bb855";
 private static void exercise(class_4516 c,int realm,String site,int grade,int award,int cadence)throws Exception{
  var w=c.method_35943();var reg=w.method_30349();
  var mock=c.method_36021(class_1934.field_9216);String owner=mock.method_5667().toString();
  var start=new class_1799[41];Arrays.fill(start,class_1799.field_8037);
  var before=WorkshopNativeProjection.read(start,reg);
  var stockText=CorrectedStarterToolReceipt.tool(realm,owner,id(5));var stock=Stage33CookPaidReceipt.item(stockText,reg);
  var projected=start.clone();projected[0]=stock;
  var after=WorkshopNativeProjection.read(projected,reg);String tool=WorkshopNativeProjection.digest(stockText);
  long tick=w.method_8510();
  var issued=new CorrectedStarterToolReceipt.Mark(new CorrectedStarterToolReceipt.Scope(STAGE,GEOM,PACK,ISSUE),new CorrectedStarterToolReceipt.Identity(owner,id(1),id(2),id(4),id(6),id(5),tick,tick+1,1,h(10),h(11)),new CorrectedStarterToolReceipt.Evidence(realm,2,0,0,h(12),h(13),tool,FinalGatherXpReceipt.inventoryDigest(before),FinalGatherXpReceipt.inventoryDigest(after)));
  var actual=CorrectedStarterToolReceipt.prepare(issued,before,start,reg);
  c.method_46226(actual!=null&&CorrectedStarterToolReceipt.unique(issued,actual,reg)&&CorrectedStarterToolReceipt.exactDelta(issued,before,WorkshopNativeProjection.read(actual,reg)),"actual starter registry issue delta absent");
  c.method_46226(CorrectedStarterToolReceipt.prepare(issued,after,actual,reg)==null,"duplicate starter issue not refused");
  var marker=class_1299.field_42623.method_5883(w);c.method_46226(marker!=null,"native interaction marker registry absent");marker.method_5826(new UUID(0,7));
  var pos=c.method_36052(new class_2338(2,2,2));marker.method_5814(pos.method_10263()+.5,pos.method_10264(),pos.method_10260()+.5);
  c.method_46226(w.method_18768(marker)&&w.method_14190(marker.method_5667())==marker,"native interaction marker insertion refused");
  try{
   // Actual stock attack path records native actor and saved world tick.
   marker.method_5698(mock);
   try{var field=class_8150.class.getDeclaredField("field_42633");if(!field.trySetAccessible())throw new IllegalStateException("marker access");Object hit=field.get(marker);
    var ownerMethod=field.getType().getDeclaredMethod("comp_1284");var tickMethod=field.getType().getDeclaredMethod("comp_1285");if(!ownerMethod.trySetAccessible()||!tickMethod.trySetAccessible())throw new IllegalStateException("exact marker record ABI");
    c.method_46226(hit!=null&&mock.method_5667().equals(ownerMethod.invoke(hit))&&Long.valueOf(w.method_8510()).equals(tickMethod.invoke(hit)),"actual stock marker attack record differs");
   }catch(ReflectiveOperationException e){throw new IllegalStateException(e);}
   String raw=CorrectedStarterHarvestReceipt.output(realm,grade);var commodity=Stage33CookPaidReceipt.item(raw,reg);
   var post=actual.clone();post[1]=commodity;var postCells=WorkshopNativeProjection.read(post,reg);
   long hitTick=w.method_8510()+5;String nonce=UUID.nameUUIDFromBytes(("origins/corrected-starter-harvest/1/hit/"+HARVEST+"/"+owner+"/"+id(7)+"/"+site+"/"+hitTick).getBytes(StandardCharsets.US_ASCII)).toString();
   var stockAfter=new ArrayList<>(List.of(0,0,0));stockAfter.set(grade-1,1);
   var m=new CorrectedStarterHarvestReceipt.Mark(new CorrectedStarterHarvestReceipt.Scope(STAGE,GEOM,PACK,HARVEST,h(14)),new CorrectedStarterHarvestReceipt.Identity(owner,id(1),id(2),id(4),nonce,id(5),id(7),hitTick,hitTick+1,1,2,h(15),h(16),""),new CorrectedStarterHarvestReceipt.Evidence(site,realm,0,1,grade,tool,h(17),h(18),0,hitTick+cadence,FinalGatherXpReceipt.inventoryDigest(after),FinalGatherXpReceipt.inventoryDigest(postCells)),new CorrectedStarterHarvestReceipt.Progress(12,9,0,award,List.of(0,0,0),stockAfter));
   var harvested=CorrectedStarterHarvestReceipt.prepare(m,after,actual,reg);
   c.method_46226(harvested!=null&&CorrectedStarterHarvestReceipt.exactDelta(m,after,WorkshopNativeProjection.read(harvested,reg))&&harvested[0]==actual[0]&&harvested[1].method_7947()==1,"actual graded single native output refused");
   var wrong=actual.clone();wrong[2]=stock.method_7972();c.method_46226(CorrectedStarterHarvestReceipt.prepare(m,WorkshopNativeProjection.read(wrong,reg),wrong,reg)==null,"duplicated starter accepted");
   c.method_46226(CorrectedStarterHarvestReceipt.prepare(m,WorkshopNativeProjection.read(harvested,reg),harvested,reg)==null,"same native harvest replay accepted");
   System.out.println("ORIGINS_STARTER_STOCK_GAME_TEST realm="+realm+" grade="+grade+" tool="+tool+" output="+WorkshopNativeProjection.digest(raw)+" stock=1; detached projection only");
   c.method_36036();
  }finally{marker.method_31472();}
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100) public void articunoStarterStock(class_4516 c)throws Exception{exercise(c,1,"kettle",1,6,600);}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100) public void zapdosStarterStock(class_4516 c)throws Exception{exercise(c,2,"stormfern_shelf",2,5,500);}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100) public void moltresStarterStock(class_4516 c)throws Exception{exercise(c,3,"basalt_shoulder",3,7,700);}
}
