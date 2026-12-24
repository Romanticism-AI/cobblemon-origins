package origins.nativeproof;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import java.util.*;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Actual stock entity-brain transformation and orphan fence. No fabricated
 * actor/session/seat: actual authenticated engagement is explicitly absent. */
public final class OriginsPopulationTemperamentGameTest implements FabricGameTest{
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void populationEntityBrainAndOrphanFence(class_4516 c){
  c.method_46226(CorrectedPopulationTemperament.transformed(),"actual selected population guard not transformed");
  for(var kind:CorrectedOrdinarySiteCatalog.Temperament.values()){
   var p=new PokemonProperties();p.setSpecies("cobblemon:swinub");p.setLevel(3);p.setAlpha(false);p.setShiny(false);p.setOriginalTrainerType(OriginalTrainerType.NONE);
   var e=p.createEntity(c.method_35943(),null);var untouched=p.createEntity(c.method_35943(),null);var stock=List.copyOf(e.getBehaviours());
   var brains=CorrectedPopulationTemperament.brain(stock,kind);c.method_46226(brains!=null,"missing exact entity brain");
   e.setBehavioursAreCustom(true);e.updateBehaviours(brains);e.remakeBrain();
   c.method_46226(e.getBehavioursAreCustom()&&List.copyOf(e.getBehaviours()).equals(brains)&&List.copyOf(untouched.getBehaviours()).equals(stock)&&!untouched.getBehavioursAreCustom(),"global stock changes or wrong entity brain");
   var fight=class_2960.method_60654("cobblemon:fights_melee");var panic=class_2960.method_60654("cobblemon:panics");
   boolean canFight=kind==CorrectedOrdinarySiteCatalog.Temperament.DEFENSIVE||kind==CorrectedOrdinarySiteCatalog.Temperament.AGGRESSIVE;
   c.method_46226(brains.contains(fight)==canFight&&brains.contains(panic)==(kind==CorrectedOrdinarySiteCatalog.Temperament.SKITTISH),"exact authored brain policy drift");
   if(canFight){
    var brain=e.method_18868();brain.method_24525(class_4140.field_22355,untouched,2L);brain.method_24526(class_4168.field_22396);
    c.method_46226(brain.method_18904(class_4140.field_22355).orElse(null)==untouched&&brain.method_24538().orElse(null)==class_4168.field_22396,"actual stock fight activity/target memory unavailable");
    brain.method_18875(class_4140.field_22355);brain.method_24526(class_4168.field_18595);
   }
   e.method_5780(CorrectedOrdinarySpawnHost.MARKER);c.method_46226(!e.method_6121(untouched),"orphan ordinary native melee not denied");e.method_5738(CorrectedOrdinarySpawnHost.MARKER);
   e.method_5780(CorrectedCaptureSpawnHost.MARKER);c.method_46226(!e.method_6121(untouched),"orphan capture native melee not denied");
   c.method_46226(!CorrectedPopulationTemperament.install(e,null,null,()->true),"fake admission accepted");
   System.out.println("ORIGINS_POPULATION_TEMPERAMENT "+kind+" exactEntityBrain=true foreignGlobalUnchanged=true fightMemory="+canFight+" orphanDenied=true");
  }c.method_36036();
 }
}
