package origins.wilddrops;

import java.io.*;
import java.util.*;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;

/** Test-only real running Fabric/Cobblemon loaded registry. No DROP authorization,
 * fake actor, production attachment or rewarded native player is ever constructed. */
public final class OriginsDropGameTest implements FabricGameTest{
 private static CorrectedDropBook book(){
  try(InputStream in=OriginsDropGameTest.class.getResourceAsStream("/origins-corrected-drop-book-153.json")){
   if(in==null)throw new IllegalStateException("exact canonical DROP book fixture missing");return new CorrectedDropBook(in.readAllBytes());
  }catch(IOException failure){throw new IllegalStateException("exact canonical DROP fixture",failure);}
 }
 private static String identity(class_1799 s){
  var data=s.method_57824(class_9334.field_49628);if(data==null)return null;
  var custom=data.method_57461();return custom.method_10562("origins_drop").method_10558("id");
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void nativeAllDropCarriers(class_4516 context){
  var registry=context.method_35943().method_30349();var b=book();var ops=registry.method_57093(class_2509.field_11560);
  var stacks=new ArrayList<class_1799>();
  context.method_46226(b.identities().size()==153,"Exact 153 DROP roster missing");
  for(var key:new TreeSet<>(b.identities())){
   var s=b.decode(key,registry);context.method_46226(s.method_7947()==1&&s.method_7914()==64&&key.equals(identity(s))&&"minecraft:prismarine_crystals".equals(class_7923.field_41178.method_10221(s.method_7909()).toString()),"Actual registry DROP carrier failed "+key);
   var round=class_1799.field_24671.parse(ops,class_1799.field_24671.encodeStart(ops,s).getOrThrow()).getOrThrow();
   context.method_46226(class_1799.method_7973(s,round)&&key.equals(identity(round)),"Actual loaded registry NBT DROP roundtrip failed "+key);
   for(var prior:stacks)context.method_46226(!class_1799.method_31577(prior,s),"Different DROP identity unexpectedly stacks "+key);
   stacks.add(s);
  }
  context.method_36036();
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void nativeDropPlacementAndEntityRoundtrip(class_4516 context){
  var world=context.method_35943();var registry=world.method_30349();var b=book();
  String rare="origins:drop_f028_scentstone_nodule",common="origins:drop_shared_glacial_shard",other="origins:drop_f001_basalt_knuckle";
  var r=b.decode(rare,registry);var c=b.decode(common,registry);var off=b.decode(other,registry);
  var before=new class_1799[41];Arrays.fill(before,class_1799.field_8037);before[4]=c.method_46651(63);before[40]=off;
  var rows=List.of(new CorrectedDropInventory.Row(rare,1),new CorrectedDropInventory.Row(common,1));var arrivals=List.of(r,c);
  var plan=CorrectedDropInventory.plan(Arrays.asList(Arrays.copyOf(before,36)),rows,arrivals).orElseThrow();
  context.method_46226(plan.equals(List.of(new CorrectedDropInventory.Placement(rare,0,0,1),new CorrectedDropInventory.Placement(common,4,63,64))),"Actual registry placement plan not exact");
  var full=new class_1799[36];Arrays.fill(full,off.method_46651(64));full[4]=before[4];context.method_46226(CorrectedDropInventory.plan(Arrays.asList(full),rows,arrivals).isEmpty(),"Full native storage accepted partial DROP");
  var after=before.clone();after[0]=r.method_7972();after[4]=c.method_46651(64);
  var nbt=new class_2487();UUID owner=new UUID(0,99);nbt.method_10569("DataVersion",3955);nbt.method_25927("UUID",owner);nbt.method_10569("SelectedItemSlot",0);
  var inv=new class_2499();var ops=registry.method_57093(class_2509.field_11560);
  for(int i=0;i<41;i++)if(!after[i].method_7960()){
   var tag=(class_2487)class_1799.field_24671.encodeStart(ops,after[i]).getOrThrow();tag.method_10567("Slot",(byte)(i<36?i:i<40?i+64:150));inv.add(tag);
  }nbt.method_10566("Inventory",inv);
  var reread=CorrectedDropInventory.inventory(nbt,owner,0,registry);
  context.method_46226(CorrectedDropInventory.same(after,reread)&&CorrectedDropInventory.inventoryDigest(after,registry).equals(CorrectedDropInventory.inventoryDigest(reread,registry))&&class_1799.method_7973(reread[40],off)&&before[4].method_7947()==63,"Actual all41 NBT roundtrip or unchanged offhand failed");
  context.method_46226(CorrectedDropInventory.inventory(nbt,owner,1,registry)==null,"Wrong selected slot accepted");
  var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:polished_andesite")).orElseThrow();context.method_35984(new class_2338(2,1,2),floor);
  var feet=context.method_36052(new class_2338(2,2,2));
  var e=new class_1542(world,feet.method_10263()+.5,feet.method_10264()+.25,feet.method_10260()+.5,r.method_7972());
  context.method_46226(world.method_18768(e),"Actual isolated native DROP test item entity failed insertion");
  var tag=new class_2487();context.method_46226(e.method_5662(tag),"Native DROP test entity NBT save failed");
  var saved=class_1299.method_5892(tag,world).orElseThrow();context.method_46226(saved instanceof class_1542&&saved!=e&&saved.method_5667().equals(e.method_5667()),"Native DROP test entity detached readback identity failed");
  var item=(class_1542)saved;
  context.method_46226(class_1799.method_7973(item.method_6983(),r)&&rare.equals(identity(item.method_6983()))&&world.method_14190(item.method_5667())==e,"Native DROP item entity carrier changed or duplicate inserted");
  e.method_31472();context.method_36036();
 }
}
