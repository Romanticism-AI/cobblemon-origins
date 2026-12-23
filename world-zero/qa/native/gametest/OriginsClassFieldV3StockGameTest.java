package origins.partybond.root;

import java.io.IOException;
import java.util.*;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.api.pokemon.stats.Stats;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.IVs;
import com.cobblemon.mod.common.pokemon.EVs;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;

/** Actual native stock field-HP calibration only. No authenticated player or ORIGINS ability admission.
 * Exact six V3 starter/hunt species-level pairs; one actual stock direct hit each, no authored bed or authenticated admission.
 */
public final class OriginsClassFieldV3StockGameTest implements FabricGameTest {
 private static final int[] LEVELS={1,3};
 private static final Stats[] PERMANENT={Stats.HP,Stats.ATTACK,Stats.DEFENCE,Stats.SPECIAL_ATTACK,Stats.SPECIAL_DEFENCE,Stats.SPEED};
 private static final int HP_IV=15;
 private static CorrectedCombatBaseCurve curve(){
  try(var in=OriginsClassFieldV3StockGameTest.class.getResourceAsStream("/origins-corrected-combat-base-curve-v2.tsv")){
   if(in==null)throw new IOException("missing pinned stock calibration curve");return CorrectedCombatBaseCurve.readExactV2(in.readNBytes(4097));
  }catch(IOException bad){throw new IllegalStateException("exact curve unavailable",bad);}
 }
 private static PokemonEntity spawn(class_4516 context,String species,int level,int x,int z){
  var world=context.method_35943();var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:polished_andesite")).orElseThrow();
  var air=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:air")).orElseThrow();
  context.method_35984(new class_2338(x,1,z),floor);context.method_35984(new class_2338(x,2,z),air);context.method_35984(new class_2338(x,3,z),air);
  var props=new PokemonProperties();props.setSpecies(species);props.setLevel(level);props.setAlpha(false);props.setShiny(false);props.setScaleModifier(1f);props.setOriginalTrainerType(OriginalTrainerType.NONE);
  // Fix the actual underlying HP IV/EV inputs for repeatable Pokémon max HP without touching field HP.
  var ivs=new IVs();var evs=new EVs();for(var stat:PERMANENT){ivs.set(stat,HP_IV);evs.set(stat,0);}props.setIvs(ivs);props.setEvs(evs);
  var e=props.createEntity(world,null);var p=e.getPokemon();var feet=context.method_36052(new class_2338(x,2,z));
  context.method_46226(p!=null&&p.getLevel()==level&&p.getSpecies()==PokemonSpecies.getByIdentifier(class_2960.method_60654(species))&&p.getForm()==p.getSpecies().getStandardForm()&&p.getIvs().getEffectiveBattleIV(Stats.HP)==HP_IV&&p.getEvs().getOrDefault(Stats.HP)==0&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null,"Exact stock calibration specimen drift: "+species+" Lv"+level);
  e.method_5977(true);e.method_5814(feet.method_10263()+.5,feet.method_10264(),feet.method_10260()+.5);
  context.method_46226(world.method_18768(e)&&world.method_14190(e.method_5667())==e&&!e.isBattling(),"Stock calibration entity insertion refused");
  return e;
 }
 private static void study(class_4516 context,String realm,String hunt){
  String[] species={"cobblemon:igglybuff",hunt};
  var curve=curve();var world=context.method_35943();var sample=new ArrayList<PokemonEntity>();var ids=new HashSet<UUID>();
  for(int i=0;i<LEVELS.length;i++){var e=spawn(context,species[i],LEVELS[i],2+2*(i%2),2+2*(i/2));context.method_46226(ids.add(e.method_5667()),"Duplicate native calibration entity");sample.add(e);}
  context.method_35951(4,()->{
   int t=world.method_8503().method_3780();var mock=context.method_36021(class_1934.field_9215);
   try{for(int i=0;i<sample.size();i++){
    var e=sample.get(i);int level=LEVELS[i];var p=e.getPokemon();var value=curve.at(level);int milliB=value.milliB();
    // This is a stock attack from the test mock actor, not a native ORIGINS player or Bond skill.
    var before=NativeWildDamageEvidence.observe(world,e,t,true);float fieldMax=e.method_6063();int pokemonMax=p.getMaxHealth();
    double exact=milliB/1000d;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
    context.method_46226(before!=null&&Float.isFinite(fieldMax)&&fieldMax>0&&before.worldHealth()>amount&&before.worldHealth()<=fieldMax&&before.pokemonMax()==pokemonMax&&p.getLevel()==level&&p.getIvs().getEffectiveBattleIV(Stats.HP)==HP_IV&&p.getEvs().getOrDefault(Stats.HP)==0,"Stock field/Pokémon HP calibration prior state missing");
    var damage=mock.method_48923().method_48802(mock);boolean applied=e.method_5643(damage,amount);
    var after=NativeWildDamageEvidence.observe(world,e,t,false);var receipt=NativeWildDamageEvidence.settle(before,after);
    context.method_46226(applied&&receipt!=null&&receipt.confirmedTarget(world,e,t)&&after.worldHealth()>0&&after.worldHealth()<before.worldHealth()&&e.method_6063()==fieldMax&&after.pokemonHealth()==before.pokemonHealth()&&after.pokemonMax()==pokemonMax,"Native stock damage calibration readback failed");
    context.method_46226(!receipt.battleHpProven()&&!receipt.persistentPokemonHpProven()&&!receipt.captureWeakeningProven(),"Stock fixture cannot authorize battle/capture persistence");
    double fieldLoss=(double)before.worldHealth()-after.worldHealth();double absorptionLoss=(double)before.worldAbsorption()-after.worldAbsorption();
    context.method_46226(fieldLoss>0&&absorptionLoss>=0&&fieldLoss+absorptionLoss<=amount+Math.ulp(before.worldHealth())+Math.ulp(before.worldAbsorption()),"Unexpected stock calibration damage increase");
    System.out.println("ORIGINS_FIELD_SAMPLE {\"realm\":\""+realm+"\",\"species\":\""+species[i]+"\",\"level\":"+level+",\"hpIv\":"+HP_IV+",\"hpEv\":0,\"fieldMaxHp\":"+fieldMax+",\"pokemonMaxHp\":"+pokemonMax+",\"nominalBMilliHp\":"+milliB+",\"stockOperandHp\":"+amount+",\"fieldHpBefore\":"+before.worldHealth()+",\"fieldHpAfter\":"+after.worldHealth()+",\"fieldLossHp\":"+fieldLoss+",\"absorptionBefore\":"+before.worldAbsorption()+",\"absorptionAfter\":"+after.worldAbsorption()+",\"pokemonHpBefore\":"+before.pokemonHealth()+",\"pokemonHpAfter\":"+after.pokemonHealth()+",\"mockStockAttackOnly\":true}");
   }}finally{for(var e:sample)e.method_31472();}
   context.method_36036();
  });
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void articunoStarterAndHunt(class_4516 context){study(context,"Articuno","cobblemon:swinub");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void zapdosStarterAndHunt(class_4516 context){study(context,"Zapdos","cobblemon:weedle");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void moltresStarterAndHunt(class_4516 context){study(context,"Moltres","cobblemon:ekans");}
}
