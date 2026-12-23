package origins.gametest;

import com.cobblemon.mod.common.api.apricorn.Apricorn;
import com.cobblemon.mod.common.api.tags.CobblemonBlockTags;
import com.cobblemon.mod.common.block.ApricornBlock;
import java.util.*;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Actual loaded stock Cobblemon nursery tests in isolated real server world.
 * No fake/authenticated player, ORIGINS protection mount, player reward,
 * stock credit, or production placement. Generic stock harvest is deliberately
 * exercised to prove why independent crop and terrain guards are required. */
public final class OriginsCaptureNurseryGameTest implements FabricGameTest{
 private static final String FRUIT="cobblemon:red_apricorn",LEAF="cobblemon:apricorn_leaves",LOG="cobblemon:apricorn_log",SEED="cobblemon:red_apricorn_seed";
 private static final List<String> FACES=List.of("north","east","south","west");
 private static class_2248 block(String n){return class_7923.field_41175.method_17966(class_2960.method_60654(n)).orElseThrow();}
 private static class_1792 item(String n){return class_7923.field_41178.method_17966(class_2960.method_60654(n)).orElseThrow();}
 private static class_2680 state(class_4516 c,String n,Map<String,String> properties){
  var doc=new class_2487();doc.method_10582("Name",n);
  if(!properties.isEmpty()){var p=new class_2487();for(var e:properties.entrySet())p.method_10582(e.getKey(),e.getValue());doc.method_10566("Properties",p);}
  var ops=c.method_35943().method_30349().method_57093(class_2509.field_11560);
  var s=class_2680.field_24734.parse(ops,doc).getOrThrow();
  c.method_46226(s.method_26204()==block(n)&&doc.equals(class_2680.field_24734.encodeStart(ops,s).getOrThrow()),"Exact native state NBT codec drift: "+n+" "+properties);return s;
 }
 private static class_2680 fruit(class_4516 c,int age,String face){return state(c,FRUIT,Map.of("age",Integer.toString(age),"facing",face));}
 private static class_2680 leaf(class_4516 c,int d){return state(c,LEAF,Map.of("distance",Integer.toString(d),"persistent","true","waterlogged","false"));}
 private static class_2350 direction(String n){return switch(n){case "north"->class_2350.field_11043;case "south"->class_2350.field_11035;case "west"->class_2350.field_11039;case "east"->class_2350.field_11034;default->throw new IllegalArgumentException();};}
 private static class_2338 lower(class_2338 p){return new class_2338(p.method_10263(),p.method_10264()-1,p.method_10260());}
 private static ApricornBlock crop(class_4516 c){var b=block(FRUIT);c.method_46226(b instanceof ApricornBlock&&((ApricornBlock)b).getApricorn()==Apricorn.RED&&Apricorn.RED.block()==b,"Not actual released red Apricorn block");return (ApricornBlock)b;}
 private static int age(class_2680 s){return s.method_11654(ApricornBlock.Companion.getAGE());}
 private static void install(class_4516 c,class_2338 target,String face,int a){var support=target.method_10093(direction(face));c.method_35984(lower(lower(support)),block("minecraft:podzol"));c.method_35986(lower(support),state(c,LOG,Map.of("axis","y")));c.method_35986(support,leaf(c,1));c.method_35986(target,fruit(c,a,face));}
 private static void unmountStock(class_4516 c,class_2338 p,String face){var support=p.method_10093(direction(face));c.method_35984(support,block("minecraft:air"));c.method_35984(p,block("minecraft:air"));c.method_35984(lower(support),block("minecraft:air"));}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void nativeApricornPaletteAndAttachment(class_4516 c){
  crop(c);var w=c.method_35943();var p=new class_2338(2,3,2);var abs=c.method_36052(p);
  for(int d=1;d<=3;d++)c.method_46226(leaf(c,d).method_26164(CobblemonBlockTags.APRICORN_LEAVES),"Cobblemon support tag missing");
  state(c,LOG,Map.of("axis","y"));state(c,"minecraft:copper_ore",Map.of());
  for(String f:FACES){
   var dir=direction(f);var support=p.method_10093(dir);c.method_46226(dir.method_15434().equals(f),"Native facing identity changed");
   for(int a=0;a<=3;a++)c.method_46226(age(fruit(c,a,f))==a,"Native age identity changed");
   var mature=fruit(c,3,f);c.method_35984(support,block("minecraft:flowering_azalea_leaves"));
   c.method_46226(!mature.method_26184(w,abs),"Vanilla surrogate unexpectedly supports actual native fruit");
   c.method_35984(support,block("minecraft:air"));c.method_46226(!mature.method_26184(w,abs),"Missing native attachment accepted");
   install(c,p,f,3);c.method_46226(c.method_35980(p)==mature&&c.method_35980(support)==leaf(c,1)&&mature.method_26184(w,abs),"Actual mature crop not supported in "+f);
   double dx=support.method_10263()-p.method_10263(),dz=support.method_10260()-p.method_10260();
   double x=.5+dx*5/16,y=6/16d,z=.5+dz*5/16;
   var shape=mature.method_26218(w,abs);
   c.method_46226(shape.method_1090().stream().anyMatch(b->b.method_1008(x,y,z)),"Existing design's exact eye aim misses actual crop outline "+f);
   var start=new class_243(abs.method_10263()+.5-dx,abs.method_10264()+1.62,abs.method_10260()+.5-dz);
   var aim=new class_243(abs.method_10263()+x,abs.method_10264()+y,abs.method_10260()+z);
   var hit=shape.method_1092(start,aim,abs);
   c.method_46226(hit!=null&&hit.method_17777().equals(abs),"Native actual crop outline ray miss "+f);
   unmountStock(c,p,f);
  }
  c.method_36036();
 }
 private static List<class_1542> nearby(class_4516 c,class_2338 abs){var box=new class_238(abs.method_10263()-1.5,abs.method_10264()-1.5,abs.method_10260()-1.5,abs.method_10263()+2.5,abs.method_10264()+2.5,abs.method_10260()+2.5);return c.method_35943().method_8333(null,box,e->e instanceof class_1542&&e.method_5805()).stream().map(e->(class_1542)e).toList();}
 private static int count(List<class_1542> a,class_1792 i){return a.stream().map(class_1542::method_6983).filter(s->s.method_7909()==i).mapToInt(class_1799::method_7947).sum();}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void nativeApricornLootAndRegrowth(class_4516 c){
  var b=crop(c);var w=c.method_35943();String f="north";var p=new class_2338(2,3,2);var abs=c.method_36052(p);var red=item(FRUIT);var seed=item(SEED);
  install(c,p,f,0);var start=fruit(c,0,f);
  for(int a=0;a<=3;a++){
   var expected=fruit(c,a,f);c.method_46226(c.method_35980(p)==expected,"Actual bonemeal progression drift at "+a);
   var drops=class_2248.method_9562(expected,w,abs,null);
   int fruitCount=drops.stream().filter(s->s.method_7909()==red).mapToInt(class_1799::method_7947).sum();
   int seeds=drops.stream().filter(s->s.method_7909()==seed).mapToInt(class_1799::method_7947).sum();
   c.method_46226(fruitCount==(a==3?1:0)&&seeds>=0&&seeds<=(a==3?1:0)&&drops.stream().allMatch(s->s.method_7909()==red||s.method_7909()==seed),"Actual loaded age-dependent loot mismatch "+a);
   if(a<3){c.method_46226(b.method_9651(w,abs,expected),"Actual immature crop refuses growth");b.method_9652(w,w.field_9229,abs,expected);}
   else c.method_46226(!b.method_9651(w,abs,expected),"Actual mature crop still reports growable");
  }
  c.method_46226(nearby(c,abs).isEmpty(),"Unexpected item contamination before actual stock harvest");
  // Public stock generic harvest uses the installed live loot table and emits
  // ItemEntities; no simulated or authenticated player is needed.
  var after=b.harvest(w,c.method_35980(p),abs);
  var drops=nearby(c,abs);
  c.method_46226(after==start&&c.method_35980(p)==start&&count(drops,red)==1&&count(drops,seed)<=1&&drops.stream().allMatch(e->Set.of(red,seed).contains(e.method_6983().method_7909())),"Native generic mature harvest did not reset to age 0 and emit exact stock loot");
  for(var e:drops)e.method_31472();
  b.harvest(w,c.method_35980(p),abs);
  c.method_46226(c.method_35980(p)==start&&nearby(c,abs).isEmpty(),"Stock generic immature reharvest incorrectly emitted stock");
  c.method_36036();
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void nativeApricornSupportRupture(class_4516 c){
  var p=new class_2338(2,3,2);String f="south";var support=p.method_10093(direction(f));install(c,p,f,3);
  c.method_46226(c.method_35980(p)==fruit(c,3,f),"Actual rooted native crop did not place");
  c.method_35951(4,()->{
   c.method_46226(c.method_35980(p)==fruit(c,3,f)&&c.method_35980(support).method_26164(CobblemonBlockTags.APRICORN_LEAVES),"Actual native crop/leaf support drifted across stock ticks");
   c.method_35984(support,block("minecraft:air"));
   c.method_35951(2,()->{c.method_46226(c.method_35980(p).method_26215(),"Native crop survived ordinary support removal; guard source assumptions changed");c.method_36036();});
  });
 }
}
