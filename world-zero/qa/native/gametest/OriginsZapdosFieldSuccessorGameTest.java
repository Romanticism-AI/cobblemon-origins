package origins.partybond.root;

import java.io.IOException;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.api.pokemon.stats.Stats;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.IVs;
import com.cobblemon.mod.common.pokemon.EVs;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;

/** Actual released Croagunk Lv7 field-HP reference and Duskull fly-only
 * readback. Isolated mock stock fixture; no authenticated Bond, capture,
 * flight-controller claim, reward or production activation. */
public final class OriginsZapdosFieldSuccessorGameTest implements FabricGameTest {
 private static int candidateB(){try(var in=OriginsZapdosFieldSuccessorGameTest.class.getResourceAsStream("/origins-corrected-combat-base-curve-v2.tsv")){if(in==null)throw new IOException("missing exact V2 curve");return CorrectedCombatBaseCurve.readExactV2(in.readNBytes(4097)).at(7).milliB();}catch(IOException denied){throw new IllegalStateException(denied);}}
 private static PokemonEntity spawn(class_4516 context,String species,int x,int z,float rise){
  var world=context.method_35943();var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:polished_andesite")).orElseThrow();
  context.method_35984(new class_2338(x,1,z),floor);
  var props=new PokemonProperties();props.setSpecies(species);props.setLevel(7);props.setAlpha(false);props.setShiny(false);props.setScaleModifier(1f);props.setOriginalTrainerType(OriginalTrainerType.NONE);
  var iv=new IVs();var ev=new EVs();for(var s:new Stats[]{Stats.HP,Stats.ATTACK,Stats.DEFENCE,Stats.SPECIAL_ATTACK,Stats.SPECIAL_DEFENCE,Stats.SPEED}){iv.set(s,15);ev.set(s,0);}props.setIvs(iv);props.setEvs(ev);
  var e=props.createEntity(world,null);var p=e.getPokemon();var at=context.method_36052(new class_2338(x,2,z));
  context.method_46226(p!=null&&p.getLevel()==7&&p.getSpecies()==PokemonSpecies.getByIdentifier(class_2960.method_60654(species))&&p.getForm()==p.getSpecies().getStandardForm()&&p.getIvs().getEffectiveBattleIV(Stats.HP)==15&&p.getEvs().getOrDefault(Stats.HP)==0&&!p.isPlayerOwned()&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null,"exact released species/level/IV/EV");
  e.method_5977(true);e.method_5814(at.method_10263()+.5,at.method_10264()+rise,at.method_10260()+.5);
  context.method_46226(world.method_18768(e)&&world.method_14190(e.method_5667())==e&&!e.isBattling(),"actual stock insertion");
  return e;
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void zapdosLevel7FieldStockCalibration(class_4516 c){
  var e=spawn(c,"cobblemon:croagunk",2,2,0);var d=spawn(c,"cobblemon:duskull",4,4,1.5f);var world=c.method_35943();
  c.method_35951(4,()->{
   var mock=c.method_36021(class_1934.field_9215);int t=world.method_8503().method_3780();
   try{
    c.method_46226(e.canWalk()&&!e.canFly()&&!d.canWalk()&&d.canFly(),"actual released ground Croagunk and fly-only Duskull classifications");
    var box=d.method_5829();double w=box.field_1320-box.field_1323,height=box.field_1325-box.field_1322;
    c.method_46226(w>0&&w<=.801&&height>0&&height<=.801,"actual native Duskull dimensions exceed conservative review");
    var before=NativeWildDamageEvidence.observe(world,e,t,true);float maximum=e.method_6063();int pokemonMax=e.getPokemon().getMaxHealth();
    int milliB=candidateB(),milliDamage=milliB*85/100;double exact=milliDamage/1000d;float operand=(float)exact;if(operand>exact)operand=Math.nextDown(operand);
    c.method_46226(before!=null&&before.worldHealth()==maximum&&before.worldHealth()>operand&&before.pokemonMax()==pokemonMax&&milliDamage==1487,"exact V2 candidate and current distinct HP");
    boolean hit=e.method_5643(mock.method_48923().method_48802(mock),operand);var after=NativeWildDamageEvidence.observe(world,e,t,false);var receipt=NativeWildDamageEvidence.settle(before,after);
    c.method_46226(hit&&receipt!=null&&receipt.confirmedTarget(world,e,t)&&after.worldHealth()>0&&after.worldHealth()<before.worldHealth()&&after.pokemonHealth()==before.pokemonHealth()&&!receipt.persistentPokemonHpProven()&&!receipt.battleHpProven()&&!receipt.captureWeakeningProven(),"actual stock field health only");
    System.out.println("ORIGINS_ZAPDOS_FIELD_SAMPLE {\"species\":\"cobblemon:croagunk\",\"level\":7,\"fieldMaxHp\":"+maximum+",\"pokemonMaxHp\":"+pokemonMax+",\"candidateMilliB\":"+milliB+",\"candidateGazeMilliDamage\":"+milliDamage+",\"actualStockOperandHp\":"+operand+",\"fieldBefore\":"+before.worldHealth()+",\"fieldAfter\":"+after.worldHealth()+",\"pokemonBefore\":"+before.pokemonHealth()+",\"pokemonAfter\":"+after.pokemonHealth()+",\"duskullFly\":true,\"duskullWalk\":false,\"duskullWidth\":"+w+",\"duskullHeight\":"+height+",\"mockStockOnly\":true}");
   }finally{e.method_31472();d.method_31472();}
   c.method_36036();
  });
 }
}
