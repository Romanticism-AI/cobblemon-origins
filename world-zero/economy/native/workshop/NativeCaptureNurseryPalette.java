package origins.workshop;

import com.cobblemon.mod.common.api.apricorn.Apricorn;
import com.cobblemon.mod.common.api.tags.CobblemonBlockTags;
import com.cobblemon.mod.common.block.ApricornBlock;
import java.util.*;
import net.minecraft.class_2248;
import net.minecraft.class_2338;
import net.minecraft.class_2350;
import net.minecraft.class_2397;
import net.minecraft.class_2487;
import net.minecraft.class_2509;
import net.minecraft.class_2680;
import net.minecraft.class_2960;
import net.minecraft.class_4538;
import net.minecraft.class_7225;
import net.minecraft.class_7923;

/** Exact real loaded native palette reader, not a world writer or registry bootstrap.
 * A vanilla server must refuse. Crop is actual stock Apricorn.RED and its real
 * attachment support leaves must be recognized by the loaded native Cobblemon tag.
 * The physical scope and suppression authority remain separate from palette proof. */
final class NativeCaptureNurseryPalette{
 static final String LEAF="cobblemon:apricorn_leaves",LOG="cobblemon:apricorn_log",ORE="minecraft:copper_ore",APR="cobblemon:red_apricorn";
 private static final Set<String> FACES=Set.of("north","south","east","west");
 record State(String name,Map<String,String> properties){State{properties=Map.copyOf(properties);}}
 static State fruit(int age,String face){return new State(APR,Map.of("age",Integer.toString(age),"facing",face));}
 static State leaf(int distance){return new State(LEAF,Map.of("distance",Integer.toString(distance),"persistent","true","waterlogged","false"));}
 static State trunk(){return new State(LOG,Map.of("axis","y"));}
 static State ore(){return new State(ORE,Map.of());}
 private static boolean exact(State s){
  if(s==null||s.name==null)return false;
  if(APR.equals(s.name))return s.properties.keySet().equals(Set.of("age","facing"))&&Set.of("0","1","2","3").contains(s.properties.get("age"))&&FACES.contains(s.properties.get("facing"));
  if(LEAF.equals(s.name))return s.properties.keySet().equals(Set.of("distance","persistent","waterlogged"))&&Set.of("1","2","3").contains(s.properties.get("distance"))&&"true".equals(s.properties.get("persistent"))&&"false".equals(s.properties.get("waterlogged"));
  if(LOG.equals(s.name))return s.properties.equals(Map.of("axis","y"));
  return ORE.equals(s.name)&&s.properties.isEmpty();
 }
 private static class_2248 nativeBlock(String name){
  var id=class_2960.method_60654(name);
  var block=class_7923.field_41175.method_17966(id).orElse(null);
  if(block==null||!id.equals(class_7923.field_41175.method_10221(block)))return null;
  return block;
 }
 static class_2680 decode(State state,class_7225.class_7874 reg){
  if(!exact(state)||reg==null)return null;
  try{
   var block=nativeBlock(state.name);if(block==null)return null;
   if(APR.equals(state.name)&&(!(block instanceof ApricornBlock crop)||crop.getApricorn()!=Apricorn.RED||crop.getApricorn().block()!=block))return null;
   if(LEAF.equals(state.name)&&!(block instanceof class_2397))return null;
   var n=new class_2487();n.method_10582("Name",state.name);
   if(!state.properties.isEmpty()){
    var p=new class_2487();for(var e:state.properties.entrySet())p.method_10582(e.getKey(),e.getValue());n.method_10566("Properties",p);
   }
   var ops=reg.method_57093(class_2509.field_11560);
   var actual=class_2680.field_24734.parse(ops,n).result().orElse(null);
   if(actual==null||actual.method_26204()!=block)return null;
   var encoded=class_2680.field_24734.encodeStart(ops,actual).result().orElse(null);
   return n.equals(encoded)?actual:null;
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 static boolean fullNative(class_7225.class_7874 reg){
  if(reg==null)return false;
  try{
   if(decode(trunk(),reg)==null||decode(ore(),reg)==null)return false;
   for(int distance=1;distance<=3;distance++){
    var leaf=decode(leaf(distance),reg);
    if(leaf==null||!leaf.method_26164(CobblemonBlockTags.APRICORN_LEAVES))return false;
   }
   for(String face:FACES)for(int age=0;age<=3;age++)if(decode(fruit(age,face),reg)==null)return false;
   return true;
  }catch(RuntimeException|LinkageError refused){return false;}
 }
 /** Exact mature crop and exact support block; additionally call released BlockState.canPlaceAt,
  * which queries the actual native loaded APRICORN_LEAVES block tag in facing direction. */
 static boolean attachedMature(class_4538 world,class_2338 target,class_2338 support,String face,class_7225.class_7874 reg){
  if(world==null||target==null||support==null||!FACES.contains(face)||!fullNative(reg))return false;
  try{
   class_2350 direction=switch(face){case "north"->class_2350.field_11043;case "south"->class_2350.field_11035;case "west"->class_2350.field_11039;case "east"->class_2350.field_11034;default->null;};
   if(direction==null||!face.equals(direction.method_15434())||!support.equals(target.method_10093(direction)))return false;
   var crop=world.method_8320(target);var leaves=world.method_8320(support);
   return crop==decode(fruit(3,face),reg)&&leaves==decode(leaf(1),reg)&&crop.method_26184(world,target);
  }catch(RuntimeException|LinkageError refused){return false;}
 }
 private NativeCaptureNurseryPalette(){}
}
