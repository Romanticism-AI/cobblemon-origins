package origins.nativeproof;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Actual stock PokemonEntity.tryAttack transform, unarmed/orphan only.
 * Separate stock temperament fixture proves actual stock AI brain targeting. */
public final class OriginsFieldRetaliationFenceGameTest implements FabricGameTest{
 private static void run(class_4516 c,boolean marked){
  var w=c.method_35943();var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:polished_andesite")).orElseThrow();var air=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:air")).orElseThrow();
  for(int x=1;x<=5;x++)for(int z=1;z<=5;z++){c.method_35984(new class_2338(x,8,z),floor);for(int y=9;y<=12;y++)c.method_35984(new class_2338(x,y,z),air);}
  var p=new PokemonProperties();p.setSpecies("cobblemon:swinub");p.setLevel(3);p.setAlpha(false);p.setShiny(false);p.setOriginalTrainerType(OriginalTrainerType.NONE);
  var e=p.createEntity(w,null);var peer=p.createEntity(w,null);var feet=c.method_36052(new class_2338(2,9,2));e.method_5814(feet.method_10263()+.5,feet.method_10264(),feet.method_10260()+.5);
  c.method_46226(CorrectedFieldRetaliation.transformed()&&CorrectedFieldRetaliation.install(e)&&CorrectedFieldRetaliation.current(e)&&!peer.getBehavioursAreCustom(),"Actual per-entity stock behavior/transform unavailable");
  if(marked)e.method_5780(CorrectedFieldCombatHost.MARKER);
  c.method_46226(w.method_18768(e)&&w.method_14190(e.method_5667())==e,"Exact inserted stock attacker missing");
  var type=class_7923.field_41177.method_17966(class_2960.method_60654("minecraft:cow")).orElseThrow();var raw=c.method_35964(type,new class_2338(3,9,2));
  if(!(raw instanceof class_1308 a))throw new IllegalStateException("native passive target missing");
  float before=a.method_6032();boolean accepted=e.method_6121(a);float after=a.method_6032();
  c.method_46226(marked?!accepted&&after==before:accepted&&after<before,"Marked orphan native melee fence or unmarked stock melee mismatch");
  c.method_46226(!peer.getBehaviour().getCombat().getWillDefendSelf()&&peer.getBehaviour().getCombat().getWillFlee(),"Global species changed");
  System.out.println("ORIGINS_FIELD_RETALIATION_FENCE {\"markedOrphan\":"+marked+",\"actualStockTryAttack\":true,\"accepted\":"+accepted+",\"actualHpBefore\":"+before+",\"actualHpAfter\":"+after+",\"nativeMeleeMarkerMounted\":true,\"authenticatedFieldAdmission\":false}");
  e.method_31472();a.method_31472();c.method_36036();
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100) public void orphanBlocked(class_4516 c){run(c,true);}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100) public void ordinaryStockUnchanged(class_4516 c){run(c,false);}
}
