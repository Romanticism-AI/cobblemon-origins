package origins.partybond.root;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.status.Statuses;
import com.cobblemon.mod.common.pokemon.status.PersistentStatusContainer;
import com.cobblemon.mod.common.CobblemonMemories;
import com.cobblemon.mod.common.entity.pokemon.ai.tasks.GoToSleepTask;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Exact released stock sleep status + brain memory predecessor only.
 * Fixture applies a stock sleep status to trigger actual Cobblemon task;
 * no assertion of natural spontaneous sleep, player or Dream Eater ability. */
public final class OriginsStockSleepGameTest implements FabricGameTest{
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void stockSleepTaskAndWitness(class_4516 c){
  var w=c.method_35943();var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:polished_andesite")).orElseThrow();c.method_35984(new class_2338(2,1,2),floor);
  var p=new PokemonProperties();p.setSpecies("cobblemon:swinub");p.setLevel(3);p.setAlpha(false);p.setShiny(false);p.setOriginalTrainerType(OriginalTrainerType.NONE);
  var e=p.createEntity(w,null);var pos=c.method_36052(new class_2338(2,2,2));e.method_5977(true);e.method_5814(pos.method_10263()+.5,pos.method_10264(),pos.method_10260()+.5);
  c.method_46226(w.method_18768(e)&&w.method_14190(e.method_5667())==e,"actual stock insertion");
  c.method_35951(4,()->{
   try{
    int t=w.method_8503().method_3780();var mon=e.getPokemon();var brain=e.method_18868();mon.setStatus(null);brain.method_18875(CobblemonMemories.POKEMON_SLEEPING);
    c.method_46226(NativeCobblemonSleepWitness.observe(w,e,t)==null,"awake specimen witnessed as sleeping");
    brain.method_18878(CobblemonMemories.POKEMON_SLEEPING,true);c.method_46226(NativeCobblemonSleepWitness.observe(w,e,t)==null,"memory-only false sleep");brain.method_18875(CobblemonMemories.POKEMON_SLEEPING);
    var status=new PersistentStatusContainer(Statuses.SLEEP,30);mon.setStatus(status);c.method_46226(NativeCobblemonSleepWitness.observe(w,e,t)==null,"status-only false sleep");
    boolean started=GoToSleepTask.INSTANCE.create(true).method_18922(w,e,w.method_8510());var a=NativeCobblemonSleepWitness.observe(w,e,t);
    c.method_46226(started&&a!=null&&a.same(NativeCobblemonSleepWitness.observe(w,e,t))&&mon.getStatus()==status&&Boolean.TRUE.equals(brain.method_18904(CobblemonMemories.POKEMON_SLEEPING).orElse(false)),"actual Cobblemon GoToSleepTask status/brain failed");
    var other=new PersistentStatusContainer(Statuses.SLEEP,30);mon.setStatus(other);var b=NativeCobblemonSleepWitness.observe(w,e,t);c.method_46226(b!=null&&!a.same(b),"changed native sleep instance not rejected");
    other.setSecondsLeft(0);c.method_46226(NativeCobblemonSleepWitness.observe(w,e,t)==null,"expired stock sleep accepted");other.setSecondsLeft(30);
    brain.method_18875(CobblemonMemories.POKEMON_SLEEPING);c.method_46226(NativeCobblemonSleepWitness.observe(w,e,t)==null,"woken memory accepted");
    System.out.println("ORIGINS_STOCK_SLEEP_TASK {\"species\":\"cobblemon:swinub\",\"stockTaskExecuted\":true,\"sleepStatusAndMemoryObserved\":true,\"statusOnlyRejected\":true,\"memoryOnlyRejected\":true,\"replacedInstanceRejected\":true,\"expiredRejected\":true,\"wakeRejected\":true,\"fixtureStockStatusSeeded\":true,\"naturalSleepObserved\":false}");
   }finally{e.method_31472();}
   c.method_36036();
  });
 }
}
