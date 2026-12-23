package origins.partybond.root;

import java.util.*;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;

/** Isolated stock brain/temperament review only. No player or ORIGINS authority. */
public final class OriginsStockTemperamentGameTest implements FabricGameTest{
 private static void probe(class_4516 c,boolean explicitRetaliation){
  var w=c.method_35943();var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:polished_andesite")).orElseThrow();
  for(int x=1;x<=5;x++)for(int z=1;z<=5;z++)c.method_35984(new class_2338(x,1,z),floor);
  var p=new PokemonProperties();p.setSpecies("cobblemon:swinub");p.setLevel(3);p.setAlpha(false);p.setShiny(false);p.setScaleModifier(1f);p.setOriginalTrainerType(OriginalTrainerType.NONE);
  var e=p.createEntity(w,null);var untouched=p.createEntity(w,null);var combat=e.getBehaviour().getCombat();
  c.method_46226(!combat.getWillDefendSelf()&&combat.getWillFlee()&&combat.getWillDefendOwner()&&combat.getFightsMelee(),"Exact stock Swinub temperament changed");
  var initial=List.copyOf(e.getBehaviours());var feet=c.method_36052(new class_2338(2,2,2));
  e.method_5814(feet.method_10263()+.5,feet.method_10264(),feet.method_10260()+.5);
  if(explicitRetaliation){var ids=new ArrayList<>(initial);var retaliation=class_2960.method_60654("cobblemon:retaliates");ids.remove(class_2960.method_60654("cobblemon:panics"));if(!ids.contains(retaliation))ids.add(retaliation);e.setBehavioursAreCustom(true);e.updateBehaviours(ids);e.remakeBrain();
   c.method_46226(e.getBehavioursAreCustom()&&e.getBehaviours().contains(retaliation)&&!untouched.getBehaviours().contains(retaliation)&&!untouched.getBehaviour().getCombat().getWillDefendSelf(),"Entity-only behaviour customization drift");}
  c.method_46226(w.method_18768(e)&&w.method_14190(e.method_5667())==e,"Native Swinub insertion refused");
  var attackerRaw=c.method_35964(class_1299.field_6051,new class_2338(3,2,2));
  if(!(attackerRaw instanceof class_1308))throw new IllegalStateException("stock mob attacker unavailable");
  class_1308 a=attackerRaw;a.method_5977(true);a.method_5648(true);
  c.method_35951(5,()->{
   float before=a.method_6032();var source=a.method_48923().method_48812(a);
   c.method_46226(e.method_5643(source,1f)&&e.method_5805(),"Actual stock defensive trigger refused");
   boolean[] brainSeen={false},legacySeen={false};
   for(int i=1;i<=40;i++){int offset=i;c.method_36003(i,()->{
    var memory=e.method_18868().method_18904(class_4140.field_22355).orElse(null);
    if(memory==a)brainSeen[0]=true;if(e.method_5968()==a)legacySeen[0]=true;
    if(offset==40){
     System.out.println("ORIGINS_STOCK_TEMPERAMENT {\"customEntityRetaliates\":"+explicitRetaliation+",\"stockWillDefendSelf\":"+combat.getWillDefendSelf()+",\"stockWillFlee\":"+combat.getWillFlee()+",\"brainTargetObserved\":"+brainSeen[0]+",\"legacyTargetObserved\":"+legacySeen[0]+",\"attackerHpBefore\":"+before+",\"attackerHpAfter\":"+a.method_6032()+",\"stockBehaviours\":\""+initial+"\",\"entityBehaviours\":\""+List.copyOf(e.getBehaviours())+"\"}");
     c.method_46226(!untouched.getBehaviour().getCombat().getWillDefendSelf()&&untouched.getBehaviour().getCombat().getWillFlee(),"Global species changed");e.method_31472();a.method_31472();c.method_36036();
    }
   });}
  });
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void stockFlee(class_4516 c){probe(c,false);}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void entityRetaliationCandidate(class_4516 c){probe(c,true);}
}
