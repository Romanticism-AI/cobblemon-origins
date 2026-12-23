package origins.gametest;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Test-mod only: exercise actual running native registry, world blocks and stock
 * Cobblemon insertion. No production ORIGINS composition, fake authenticated player,
 * reward, or gameplay acceptance. */
public final class OriginsNativeSmoke implements FabricGameTest {
 static class_2248 block(String id){return class_7923.field_41175.method_17966(class_2960.method_60654(id)).orElseThrow();}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void nativeFloorAndStockSupply(class_4516 context){
  var floor=new class_2338(2,1,2);var head=new class_2338(2,2,2);var high=new class_2338(2,3,2);
  context.method_35984(floor,block("minecraft:polished_andesite"));
  context.method_35984(head,block("minecraft:air"));context.method_35984(high,block("minecraft:air"));
  context.method_46226(context.method_35980(floor).method_26204()==block("minecraft:polished_andesite")&&context.method_35980(head).method_26215()&&context.method_35980(high).method_26215(),"Native sanctuary support/headroom fixture not exact");
  context.method_35984(head,block("minecraft:stone"));
  context.method_46226(!context.method_35980(head).method_26215(),"Occupied headroom accepted");
  context.method_35984(head,block("minecraft:air"));
  for(String id:new String[]{"cobblemon:red_apricorn","cobblemon:poke_ball","minecraft:copper_ingot"}){
   var item=class_7923.field_41178.method_17966(class_2960.method_60654(id)).orElseThrow();
   context.method_46226(id.equals(class_7923.field_41178.method_10221(item).toString()),"Missing exact stock item "+id);
  }
  var world=context.method_35943();
  var red=class_7923.field_41178.method_17966(class_2960.method_60654("cobblemon:red_apricorn")).orElseThrow();
  var copper=class_7923.field_41178.method_17966(class_2960.method_60654("minecraft:copper_ingot")).orElseThrow();
  var empty=class_1799.field_8037;
  var grid=class_9694.method_59986(3,3,java.util.List.of(empty,new class_1799(red),empty,new class_1799(red),new class_1799(copper),new class_1799(red),empty,new class_1799(red),empty));
  var entry=world.method_8433().method_42299(class_3956.field_17545,grid,world,class_2960.method_60654("cobblemon:poke_ball")).orElseThrow();
  var output=entry.comp_1933().method_8116(grid,world.method_30349());
  context.method_46226(output.method_7947()==4&&"cobblemon:poke_ball".equals(class_7923.field_41178.method_10221(output.method_7909()).toString()),"Native recipe output drift");
  var noCopper=class_9694.method_59986(3,3,java.util.List.of(empty,new class_1799(red),empty,new class_1799(red),empty,new class_1799(red),empty,new class_1799(red),empty));
  context.method_46226(world.method_8433().method_42299(class_3956.field_17545,noCopper,world,class_2960.method_60654("cobblemon:poke_ball")).isEmpty(),"Native base ball recipe accepted missing material");
  context.method_36036();
 }
 private static PokemonEntity insert(class_4516 context,String id,int level,int x,int z){
  var world=context.method_35943();var floor=new class_2338(x,1,z);var foot=new class_2338(x,2,z);
  context.method_35984(floor,block("minecraft:polished_andesite"));context.method_35984(foot,block("minecraft:air"));context.method_35984(new class_2338(x,3,z),block("minecraft:air"));
  var property=new PokemonProperties();property.setSpecies(id);property.setLevel(level);property.setAlpha(false);property.setShiny(false);property.setScaleModifier(1f);property.setOriginalTrainerType(OriginalTrainerType.NONE);
  var e=property.createEntity(world,null);var m=e.getPokemon();var absolute=context.method_36052(foot);
  e.method_5977(true);e.method_5814(absolute.method_10263()+.5,absolute.method_10264(),absolute.method_10260()+.5);
  context.method_46226(m!=null&&m.getLevel()==level&&m.getSpecies()==PokemonSpecies.getByIdentifier(class_2960.method_60654(id))&&!m.isPlayerOwned()&&m.getOwnerUUID()==null&&m.getStoreCoordinates().get()==null&&m.getCurrentHealth()>0,"Native unowned species props drift: "+id);
  context.method_46226(world.method_18768(e)&&world.method_14190(e.method_5667())==e&&!e.isBattling(),"Native entity insertion refused: "+id);
  return e;
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void threeRealmStockWildEntities(class_4516 context){
  var a=insert(context,"cobblemon:swinub",3,2,2);var b=insert(context,"cobblemon:spearow",2,4,2);var c=insert(context,"cobblemon:numel",2,2,4);
  var world=context.method_35943();
  context.method_35951(4,()->{
   for(var entity:new PokemonEntity[]{a,b,c}){
    context.method_46226(entity.method_5805()&&world.method_14190(entity.method_5667())==entity&&entity.getPokemon().getEntity()==entity&&!entity.isBattling(),"Native persisted entity callback vanished");
    var tag=new class_2487();
    context.method_46226(entity.method_5662(tag),"Native entity refused save");
    var saved=class_1299.method_5892(tag,world).orElseThrow();
    context.method_46226(saved instanceof PokemonEntity,"Native saved specimen changed type");
    var recovered=(PokemonEntity)saved;
    context.method_46226(recovered!=entity&&recovered.method_5667().equals(entity.method_5667())&&recovered.getPokemon().getUuid().equals(entity.getPokemon().getUuid())&&recovered.getPokemon().getSpecies()==entity.getPokemon().getSpecies()&&recovered.getPokemon().getLevel()==entity.getPokemon().getLevel()&&!recovered.getPokemon().isPlayerOwned(),"Native entity tag failed exact unowned save/readback");
    context.method_46226(world.method_14190(recovered.method_5667())==entity,"Detached reload unexpectedly inserted duplicate");
    entity.method_31472();
   }
   context.method_36036();
  });
 }
}
