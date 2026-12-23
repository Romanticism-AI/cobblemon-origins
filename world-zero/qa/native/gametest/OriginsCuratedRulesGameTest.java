package origins.nativeproof;
import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.events.CobblemonEvents;
import com.cobblemon.mod.common.api.events.pokemon.evolution.EvolutionAcceptedEvent;
import com.cobblemon.mod.common.api.events.starter.StarterChosenEvent;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
import kotlin.Unit;
import java.util.concurrent.atomic.AtomicInteger;
/** Actual native stock spawn settings and actual cancelable Cobblemon event
 * dispatch. The mock GameTest actor is never authenticated or credited. */
public final class OriginsCuratedRulesGameTest implements FabricGameTest{
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 @SuppressWarnings("removal") // official isolated GameTest mock actor; never authenticated
 public void curatedStockRules(class_4516 ctx){
  var w=ctx.method_35943();var s=w.method_8503();var config=Cobblemon.INSTANCE.getConfig();var starter=Cobblemon.INSTANCE.getStarterConfig();var mob=w.method_8450().method_20746(class_1928.field_19390);boolean oldSpawn=config.getEnableSpawning(),oldStarter=starter.getAllowStarterOnJoin(),oldMob=mob.method_20753();
  NativeCuratedStockRules guard=null;com.cobblemon.mod.common.entity.pokemon.PokemonEntity entity=null;
  try{
   config.setEnableSpawning(true);starter.setAllowStarterOnJoin(false);mob.method_20758(false,s);
   ctx.method_46226(!NativeCuratedStockRules.currentSettings(s,w)&&NativeCuratedStockRules.mount(s,w)==null,"Natural Cobblemon spawning not rejected");
   config.setEnableSpawning(false);starter.setAllowStarterOnJoin(true);
   ctx.method_46226(!NativeCuratedStockRules.currentSettings(s,w)&&NativeCuratedStockRules.mount(s,w)==null,"Free stock starter policy not rejected");
   starter.setAllowStarterOnJoin(false);mob.method_20758(true,s);
   ctx.method_46226(!NativeCuratedStockRules.currentSettings(s,w)&&NativeCuratedStockRules.mount(s,w)==null,"Natural vanilla spawning not rejected");
   mob.method_20758(false,s);guard=NativeCuratedStockRules.mount(s,w);
   ctx.method_46226(guard!=null&&guard.ready(),"Exact stock flags did not arm local test guard");
   var prop=new PokemonProperties();prop.setSpecies("cobblemon:swinub");prop.setLevel(3);prop.setOriginalTrainerType(OriginalTrainerType.NONE);prop.setAlpha(false);prop.setShiny(false);
   entity=prop.createEntity(w);var foot=ctx.method_36052(new class_2338(2,2,2));ctx.method_35984(new class_2338(2,1,2),class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:polished_andesite")).orElseThrow());
   entity.method_5977(true);entity.method_5814(foot.method_10263()+.5,foot.method_10264(),foot.method_10260()+.5);
   ctx.method_46226(w.method_18768(entity)&&w.method_14190(entity.method_5667())==entity&&!entity.getPokemon().isPlayerOwned(),"Explicit stock entity insertion was blocked with natural spawning disabled");
   var pk=entity.getPokemon();var ev=pk.getSpecies().getEvolutions().iterator().next();var evolve=new EvolutionAcceptedEvent(pk,ev);
   var done=new AtomicInteger();var canceled=new AtomicInteger();
   CobblemonEvents.EVOLUTION_ACCEPTED.postThen(evolve,e->{canceled.incrementAndGet();return Unit.INSTANCE;},e->{done.incrementAndGet();return Unit.INSTANCE;});
   ctx.method_46226(evolve.isCanceled()&&done.get()==0&&canceled.get()==1,"Released Cobblemon evolution dispatch escaped guard");
   var mock=ctx.method_51891();var choose=new StarterChosenEvent(mock,prop,pk);done.set(0);canceled.set(0);
   CobblemonEvents.STARTER_CHOSEN.postThen(choose,e->{canceled.incrementAndGet();return Unit.INSTANCE;},e->{done.incrementAndGet();return Unit.INSTANCE;});
   ctx.method_46226(choose.isCanceled()&&done.get()==0&&canceled.get()==1,"Released Cobblemon starter dispatch escaped guard");
   guard.close();guard=null;var after=new EvolutionAcceptedEvent(pk,ev);done.set(0);canceled.set(0);
   CobblemonEvents.EVOLUTION_ACCEPTED.postThen(after,e->{canceled.incrementAndGet();return Unit.INSTANCE;},e->{done.incrementAndGet();return Unit.INSTANCE;});
   ctx.method_46226(!after.isCanceled()&&done.get()==1&&canceled.get()==0,"Test hook leaked after close");
   System.out.println("ORIGINS_CURATED_STOCK {\"stockFlagsRefused\":3,\"manualInsertion\":true,\"actualEvolutionEventCanceled\":true,\"actualStarterEventCanceled\":true,\"unmountedEventRestored\":true,\"mockActorOnly\":true}");
   ctx.method_36036();
  }finally{if(guard!=null)guard.close();if(entity!=null)entity.method_31472();config.setEnableSpawning(oldSpawn);starter.setAllowStarterOnJoin(oldStarter);mob.method_20758(oldMob,s);}
 }
}
