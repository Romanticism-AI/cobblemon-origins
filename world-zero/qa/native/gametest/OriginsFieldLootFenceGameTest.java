package origins.partybond.root;

import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.api.pokemon.stats.Stats;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.IVs;
import com.cobblemon.mod.common.pokemon.EVs;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
import origins.nativeproof.CorrectedFieldLootFence;
import com.cobblemon.mod.common.entity.pokemon.PokemonServerDelegate;

/** Actual released Croagunk Lv7 field-HP reference and Duskull fly-only
 * readback. Isolated mock stock fixture; no authenticated Bond, capture,
 * flight-controller claim, reward or production activation. */
public final class OriginsFieldLootFenceGameTest implements FabricGameTest {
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
 public void fieldMarkerSuppressesTwoStockLootSeams(class_4516 c){
  var plain=spawn(c,"cobblemon:croagunk",2,2,0);var marked=spawn(c,"cobblemon:croagunk",5,5,0);var world=c.method_35943();
  c.method_35951(4,()->{
   try{
    c.method_46226(CorrectedFieldLootFence.transformed(),"both exact actual native marker required transforms");
    var diamond=class_7923.field_41178.method_17966(class_2960.method_60654("minecraft:diamond")).orElseThrow();
    plain.getPokemon().setHeldItem$common(new class_1799(diamond));marked.getPokemon().setHeldItem$common(new class_1799(diamond));
    marked.method_5780(CorrectedFieldLootFence.MARKER);
    c.method_46226(!CorrectedFieldLootFence.suppress(plain)&&CorrectedFieldLootFence.suppress(marked),"only field marker is suppressed, even unmounted");
    var mock=c.method_36021(class_1934.field_9215);var src=mock.method_48923().method_48802(mock);
    c.method_46226(plain.method_5643(src,plain.method_6063()+1)&&marked.method_5643(src,marked.method_6063()+1)&&plain.method_6032()==0&&marked.method_6032()==0,"both actual native stock lethal hits unaffected");
    var a=(PokemonServerDelegate)plain.getDelegate();var b=(PokemonServerDelegate)marked.getDelegate();
    var bounds=new class_238(plain.method_23317()-5,plain.method_23318()-4,plain.method_23321()-5,marked.method_23317()+5,marked.method_23318()+4,marked.method_23321()+5);
    int n=world.method_8333(plain,bounds,q->q instanceof class_1542 i&&i.method_6983().method_7909()==diamond).size();
    b.doDeathDrops();int no=world.method_8333(plain,bounds,q->q instanceof class_1542 i&&i.method_6983().method_7909()==diamond).size();
    a.doDeathDrops();int yes=world.method_8333(plain,bounds,q->q instanceof class_1542 i&&i.method_6983().method_7909()==diamond).size();
    c.method_46226(no==n&&yes==n+1,"actual marked delayed held-item emission suppressed, unmarked unchanged");
    System.out.println("ORIGINS_FIELD_LOOT_FENCE {\"bothTransforms\":true,\"markedLethalHpZero\":true,\"unmarkedLethalHpZero\":true,\"markedDelayedItemDelta\":"+(no-n)+",\"unmarkedDelayedItemDelta\":"+(yes-n)+",\"actualFieldAdmission\":false}");
   }finally{plain.method_31472();marked.method_31472();}
   c.method_36036();
  });
 }
}
