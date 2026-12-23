package origins.workshop;
import com.cobblemon.mod.common.block.ApricornBlock;
import java.util.*;
import java.lang.reflect.*;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Isolated actual native guard transforms at two exact authored reserved
 * positions. Single protected-world predicate is a fixture ONLY. Native
 * authentication, operator mount, legitimate writer, rewards are untested. */
public final class OriginsNurseryProtectionGameTest implements FabricGameTest {
 private static class_3218 fixture;
 public static class_3218 fixtureWorld(){return fixture;}
 private static class_1792 item(String n){return class_7923.field_41178.method_17966(class_2960.method_60654(n)).orElseThrow();}
 private static class_2248 block(String n){return class_7923.field_41175.method_17966(class_2960.method_60654(n)).orElseThrow();}
 private static class_2680 state(class_3218 w,String n,Map<String,String> props){var d=new class_2487();d.method_10582("Name",n);if(!props.isEmpty()){var p=new class_2487();for(var e:props.entrySet())p.method_10582(e.getKey(),e.getValue());d.method_10566("Properties",p);}return class_2680.field_24734.parse(w.method_30349().method_57093(class_2509.field_11560),d).getOrThrow();}
 private static class_2680 fruit(class_3218 w,int age,String f){return state(w,"cobblemon:red_apricorn",Map.of("age",""+age,"facing",f));}
 private static class_2680 leaf(class_3218 w){return state(w,"cobblemon:apricorn_leaves",Map.of("distance","1","persistent","true","waterlogged","false"));}
 private static class_2680 air(){return block("minecraft:air").method_9564();}
 private static void set(class_3218 w,class_2338 p,class_2680 s){w.method_8497(p.method_10263()>>4,p.method_10260()>>4);w.method_30092(p,s,3,512);if(w.method_8320(p)!=s)throw new IllegalStateException("fixture block placement failed "+p);}
 private static void install(class_3218 w,class_2338 p,class_2350 facing,int age){var l=p.method_10093(facing);set(w,l.method_10074(),state(w,"cobblemon:apricorn_log",Map.of("axis","y")));set(w,l,leaf(w));set(w,p,fruit(w,age,facing.method_15434()));}
 private static List<class_1542> drops(class_3218 w,class_2338 p){var b=new class_238(p.method_10263()-1.5,p.method_10264()-1.5,p.method_10260()-1.5,p.method_10263()+2.5,p.method_10264()+2.5,p.method_10260()+2.5);return w.method_8333(null,b,e->e instanceof class_1542&&e.method_5805()).stream().map(e->(class_1542)e).toList();}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=180)
 public void actualProtectedStockMutationDenied(class_4516 c){
  var w=c.method_35943();var crop=(ApricornBlock)block("cobblemon:red_apricorn");
  c.method_46226(CorrectedCaptureStockRegistryProof.exactLoadedRegistry(w),"Actual loaded exact registry stock fingerprints or paid Poké Ball mode digest mismatch");
  var mature=new class_2338(-1241,117,-503);var support=new class_2338(-1241,117,-504);var immature=new class_2338(-1255,114,-500);
  var control=new class_2338(-1237,117,-503);var controlBlock=new class_2338(-1237,119,-503);
  c.method_46226(NativeCaptureNurseryProtection.localProtected(mature)&&NativeCaptureNurseryProtection.localProtected(support)&&NativeCaptureNurseryProtection.localProtected(immature)&&!NativeCaptureNurseryProtection.localProtected(control)&&!NativeCaptureNurseryProtection.localProtected(controlBlock),"Exact authored guard roster mismatch");
  install(w,mature,class_2350.field_11043,3);install(w,immature,class_2350.field_11035,0);install(w,control,class_2350.field_11043,3);set(w,controlBlock,block("minecraft:stone").method_9564());
  var pistonPos=new class_2338(-1244,119,-507);var pistonFront=pistonPos.method_10093(class_2350.field_11034);var pistonEnd=pistonFront.method_10093(class_2350.field_11034);var piston=block("minecraft:piston");
  c.method_46226(!NativeCaptureNurseryProtection.localProtected(pistonPos)&&NativeCaptureNurseryTerrainGuard.pistonNear(pistonPos)&&!NativeCaptureNurseryProtection.localProtected(pistonFront)&&!NativeCaptureNurseryProtection.localProtected(pistonEnd),"Piston control near exact source envelope invalid");
  set(w,pistonPos,state(w,"minecraft:piston",Map.of("facing","east","extended","false")));set(w,pistonFront,block("minecraft:stone").method_9564());set(w,pistonEnd,air());
  var furnacePos=new class_2338(-1237,120,-503);var crafterPos=new class_2338(-1237,120,-507);
  set(w,furnacePos,block("minecraft:furnace").method_9564());set(w,crafterPos,block("minecraft:crafter").method_9564());
  var furnace=(class_2609)w.method_8321(furnacePos);var crafter=(class_8887)w.method_8321(crafterPos);c.method_46226(furnace!=null&&crafter!=null,"Actual stock production block entities missing");
  furnace.method_5447(0,new class_1799(item("minecraft:raw_copper"),1));furnace.method_5447(1,new class_1799(item("minecraft:coal"),1));
  for(int k:List.of(1,3,5,7))crafter.method_5447(k,new class_1799(item("cobblemon:red_apricorn"),1));crafter.method_5447(4,new class_1799(item("minecraft:copper_ingot"),1));
  c.method_46226(NativeCaptureStockProductionGuard.CraftMounted.class.isAssignableFrom(class_1714.class)&&NativeCaptureStockProductionGuard.FurnaceMounted.class.isAssignableFrom(class_2609.class)&&NativeCaptureStockProductionGuard.CrafterMounted.class.isAssignableFrom(class_8886.class),"Actual stock production transform markers absent");
  var before=w.method_8320(mature);var young=w.method_8320(immature);var supportState=w.method_8320(support);c.method_46226(drops(w,mature).isEmpty(),"Fixture contamination");
  fixture=w;
  try{
   c.method_46226(NativeCaptureNurseryProtection.protectedWorld(w)&&NativeCaptureNurseryProtection.denyOrdinary(w,mature)&&!NativeCaptureNurseryProtection.denyOrdinary(w,control),"Guard fixture failed to select exact protected world");
   c.method_46226(crop.harvest(w,before,mature)==before&&w.method_8320(mature)==before&&drops(w,mature).isEmpty(),"Actual protected Cobblemon harvest leaked stock or changed age");
   boolean[] called={false};c.method_46226(!crop.attemptShear(w,before,mature,()->{called[0]=true;return kotlin.Unit.INSTANCE;})&&!called[0]&&w.method_8320(mature)==before,"Actual protected stock shear invoked success");
   crop.method_9652(w,w.field_9229,immature,young);for(int i=0;i<8;i++)young.method_26199(w,immature,w.field_9229);
   c.method_46226(w.method_8320(immature)==young&&drops(w,immature).isEmpty(),"Actual protected random/bonemeal growth changed crop");
   c.method_46226(!w.method_30092(support,air(),3,512)&&!w.method_30093(mature,true,null,512)&&w.method_8320(support)==supportState&&w.method_8320(mature)==before&&drops(w,mature).isEmpty(),"Central stock world state write/break leaked");
   var stockBefore=w.method_8320(control);c.method_46226(crop.harvest(w,stockBefore,control)==fruit(w,0,"north")&&w.method_8320(control)==fruit(w,0,"north")&&drops(w,control).stream().anyMatch(e->e.method_6983().method_7909()==class_7923.field_41178.method_17966(class_2960.method_60654("cobblemon:red_apricorn")).orElseThrow()),"Unprotected stock control harvest not preserved");
   var explosion=new class_1927(w,null,support.method_10263()+.5,support.method_10264()+.5,support.method_10260()+.5,1f,false,class_1927.class_4179.field_18687,new ArrayList<>(List.of(support,controlBlock)));
   explosion.method_8350(false);
   c.method_46226(w.method_8320(support)==supportState&&w.method_8320(mature)==before&&w.method_8320(controlBlock).method_26215()&&!explosion.method_8346().contains(support),"Actual explosion list fence failed to preserve only protected support");
   try{
    var craft=class_8886.class.getDeclaredMethod("method_54478",class_2680.class,class_3218.class,class_2338.class);if(!craft.trySetAccessible())throw new IllegalStateException("actual stock Crafter call unavailable");
    for(int k=0;k<220;k++)class_2609.method_31651(w,furnacePos,w.method_8320(furnacePos),furnace);
    craft.invoke(block("minecraft:crafter"),w.method_8320(crafterPos),w,crafterPos);
    c.method_46226(furnace.method_5438(0).method_7909()==item("minecraft:raw_copper")&&furnace.method_5438(0).method_7947()==1&&furnace.method_5438(2).method_7960()&&crafter.method_5438(4).method_7947()==1&&List.of(1,3,5,7).stream().allMatch(k->crafter.method_5438(k).method_7947()==1),"Actual protected stock furnace/Crafter consumed inputs or minted output");
    fixture=null;for(int k=0;k<220;k++)class_2609.method_31651(w,furnacePos,w.method_8320(furnacePos),furnace);
    craft.invoke(block("minecraft:crafter"),w.method_8320(crafterPos),w,crafterPos);
    c.method_46226(furnace.method_5438(0).method_7960()&&furnace.method_5438(2).method_7909()==item("minecraft:copper_ingot")&&furnace.method_5438(2).method_7947()==1&&crafter.method_5438(4).method_7960()&&List.of(1,3,5,7).stream().allMatch(k->crafter.method_5438(k).method_7960()),"Unprotected stock furnace/Crafter did not preserve genuine recipes");
    fixture=w;
   }catch(ReflectiveOperationException denied){throw new IllegalStateException("actual stock Crafter invocation failed",denied);}
   try{
    var move=class_2665.class.getDeclaredMethod("method_11481",class_1937.class,class_2338.class,class_2350.class,boolean.class);if(!move.trySetAccessible())throw new IllegalStateException("actual piston move inaccessible");
    c.method_46226(Boolean.FALSE.equals(move.invoke(piston,w,pistonPos,class_2350.field_11034,true))&&w.method_8320(pistonFront).method_26204()==block("minecraft:stone")&&w.method_8320(pistonEnd).method_26215(),"Actual protected near-piston mutation not denied");
    fixture=null;c.method_46226(Boolean.TRUE.equals(move.invoke(piston,w,pistonPos,class_2350.field_11034,true)),"Native stock piston control did not move when fixture disabled");
   }catch(ReflectiveOperationException denied){throw new IllegalStateException("actual stock piston call failed",denied);}
   System.out.println("ORIGINS_NURSERY_GUARD_NATIVE PASS harvest=1 shear=1 growth=2 worldWriteBreak=2 explosion=1 piston=1 production=2 stockControl=4 fixtureWorldOnly=true");

  }finally{fixture=null;}
  c.method_46226(!NativeCaptureNurseryProtection.protectedWorld(w),"Test-only guard persisted after fixture");
  c.method_36036();
 }
}
