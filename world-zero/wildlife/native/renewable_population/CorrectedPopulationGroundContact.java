package origins.nativeproof;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;

/** Actual stock collision evidence for a newly inserted, NoAI ground original.
 * Setting NoAI at an exact solid floor does not produce native isOnGround.
 * Never set that flag or teleport: only a bounded physical SELF movement into
 * independently observed solid support, requiring unchanged native position
 * and actual grounded readback. Caller already verifies exact site and actor. */
public final class CorrectedPopulationGroundContact{
 private static final double CONTACT=.0625,EPS=1e-7;
 private CorrectedPopulationGroundContact(){}
 static boolean confirm(PokemonEntity e,class_3218 world,int x,int y,int z){return contact(e,world,x,y,z,false);}
 static boolean confirmField(PokemonEntity e,class_3218 world,int x,int y,int z){return contact(e,world,x,y,z,true);}
 private static boolean marked(PokemonEntity e,boolean field){
  var tags=e.method_5752();boolean ordinary=tags.contains(CorrectedOrdinarySpawnHost.MARKER),capture=tags.contains(CorrectedCaptureSpawnHost.MARKER),controlled=tags.contains(CorrectedFieldCombatHost.MARKER);
  return field?controlled&&!ordinary&&!capture:!controlled&&ordinary!=capture;
 }
 private static boolean contact(PokemonEntity e,class_3218 world,int x,int y,int z,boolean field){
  try{
   if(e==null||world==null||!world.method_8503().method_18854()||e.method_37908()!=world||world.method_14190(e.method_5667())!=e||e.method_31481()||!e.method_5805()||!e.method_5987()||e.field_5960||e.isBattling()||e.getBattleId()!=null||e.getPokemon()==null||e.getPokemon().getEntity()!=e||e.getPokemon().getOwnerUUID()!=null||!e.canWalk()||e.canFly()||!marked(e,field))return false;
   var pos=e.method_19538();var box=e.method_5829();if(Math.abs(pos.field_1352-x-.5)>EPS||Math.abs(pos.field_1351-y)>EPS||Math.abs(pos.field_1350-z-.5)>EPS||!world.method_8398().method_12123(x>>4,z>>4)||!world.method_8587(e,box)||!world.method_8333(e,box,v->v instanceof class_1309&&v.method_5805()).isEmpty())return false;
   var below=box.method_989(0,-CONTACT,0);if(world.method_8587(e,below)||!world.method_20812(e,below).iterator().hasNext()||!world.method_8333(e,below,v->v instanceof class_1309&&v.method_5805()).isEmpty())return false;
   if(e.method_24828())return true;
   var motion=e.method_18798();if(!Double.isFinite(motion.field_1351)||Math.abs(motion.field_1352)>EPS||Math.abs(motion.field_1350)>EPS||Math.abs(motion.field_1351)>.5)return false;
   float hp=e.method_6032();int pokemonHp=e.getPokemon().getCurrentHealth();if(e.field_6017!=0f)return false;
   e.method_5784(class_1313.field_6308,new class_243(0,-CONTACT,0));
   return e.method_24828()&&e.method_19538().equals(pos)&&e.method_5829().equals(box)&&e.method_5987()&&world.method_14190(e.method_5667())==e&&e.method_5805()&&!e.method_31481()&&e.method_6032()==hp&&e.getPokemon().getCurrentHealth()==pokemonHp&&world.method_8587(e,e.method_5829());
  }catch(RuntimeException|LinkageError denied){return false;}
 }
}
