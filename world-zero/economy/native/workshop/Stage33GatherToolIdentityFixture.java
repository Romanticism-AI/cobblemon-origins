package origins.workshop;
import java.util.*;
import net.minecraft.*;
/** Detached canonical starter issuer tool identity, no actual issuance. */
final class Stage33GatherToolIdentityFixture{
 static final Map<String,String> TOOLS=Map.of(
  "owze_dur","{components:{\"minecraft:custom_data\":{stillwing:{tool:1b}},\"minecraft:custom_model_data\":423210,\"minecraft:custom_name\":'\"Stillwing Hand Axe\"',\"minecraft:unbreakable\":{}},count:1,id:\"minecraft:wooden_axe\"}",
  "owrh_uses2","{components:{\"minecraft:custom_data\":{origins_realm_harvest:{realm:2,tier:1,tool:1b}},\"minecraft:custom_model_data\":423230,\"minecraft:custom_name\":'\"Stormkeeper Shears\"'},count:1,id:\"minecraft:shears\"}",
  "owrh_uses3","{components:{\"minecraft:custom_data\":{origins_realm_harvest:{realm:3,tier:1,tool:1b}},\"minecraft:custom_model_data\":423232,\"minecraft:custom_name\":'\"Ashford Pick\"'},count:1,id:\"minecraft:wooden_pickaxe\"}");
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var r=class_7887.method_46817();
  for(var k:new TreeSet<>(TOOLS.keySet())){
   var item=WorkshopNativeProjectionTest.stack(TOOLS.get(k),r);var c=WorkshopNativeProjection.cell(item,r);
   if(!c.digest().equals(WorkshopNativeProjection.digest(TOOLS.get(k))))throw new AssertionError("noncanonical actual tool identity "+k+" "+c.digest()+" "+WorkshopNativeProjection.digest(TOOLS.get(k)));
   System.out.println("stage33_tool,"+k+","+c.digest());
  }
 }
}
