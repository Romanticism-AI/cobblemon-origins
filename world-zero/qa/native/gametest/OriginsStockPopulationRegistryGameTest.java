package origins.nativeproof;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
import java.util.List;
/** Actual released native species defaults for every distinct selected static site.
 * Registry and entity behavior readback only; not authenticated aggression or capture. */
public final class OriginsStockPopulationRegistryGameTest implements FabricGameTest{
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void stockPopulationRegistry(class_4516 c){
  for(String species:List.of("bagon","bergmite","charmander","cleffa","croagunk","cyndaquil","ekans","gible","growlithe","houndour","igglybuff","larvitar","machop","numel","oddish","ralts","rattata","shinx","sneasel","snom","snorunt","swinub","torchic","weedle")){
   var p=new PokemonProperties();p.setSpecies("cobblemon:"+species);p.setLevel(1);p.setAlpha(false);p.setShiny(false);p.setOriginalTrainerType(OriginalTrainerType.NONE);
   var e=p.createEntity(c.method_35943(),null);var m=e.getPokemon();var combat=e.getBehaviour().getCombat();
   c.method_46226(m.getSpecies().getResourceIdentifier().toString().equals("cobblemon:"+species)&&m.getOwnerUUID()==null,"Exact stock species and unowned native origin");
   System.out.println("ORIGINS_STOCK_POPULATION "+species+" "+combat.getWillDefendSelf()+" "+combat.getWillFlee()+" "+combat.getWillDefendOwner()+" "+combat.getFightsMelee()+" "+List.copyOf(e.getBehaviours()));
  }
  c.method_36036();
 }
}
