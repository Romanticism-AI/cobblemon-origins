package origins.partybond.root;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Test-only wild spawn and genuine stock tickMovement call; selected F089
 * player/ability/threat authority is deliberately absent. */
public final class OriginsOnixGroundedStockMotionGameTest implements FabricGameTest{
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void actualStockGroundedMotion(class_4516 c){
  var w=c.method_35943();var pos=c.method_36052(new class_2338(2,3,2));int x=pos.method_10263(),y=pos.method_10264(),z=pos.method_10260();
  var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:andesite")).orElseThrow().method_9564();
  var air=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:air")).orElseThrow().method_9564();
  for(int a=x-3;a<=x+3;a++)for(int b=z-3;b<=z+3;b++){w.method_8652(new class_2338(a,y-1,b),floor,3);for(int h=y;h<y+3;h++)w.method_8652(new class_2338(a,h,b),air,3);}
  var props=new PokemonProperties();props.setSpecies("cobblemon:rattata");props.setLevel(1);props.setAlpha(false);props.setShiny(false);props.setOriginalTrainerType(OriginalTrainerType.NONE);
  var e=props.createEntity(w,null);e.method_5977(true);e.method_5814(x+.5,y,z+.5);c.method_46226(w.method_18768(e)&&w.method_14190(e.method_5667())==e,"actual stock wild insertion");
  var room=new Object();var bounds=new class_238(x-3,y-1,z-3,x+4,y+3,z+4);
  c.method_35951(6,()->{
   e.method_24830(true);
   var denied=NativeOnixGroundedStockMotion.watch(true,w,e,room,bounds);
   c.method_46226(denied!=null&&NativeOnixGroundedStockMotion.transformed(),"read only actual mixin/observer");
   int tick=w.method_8503().method_3780();e.method_5784(class_1313.field_6308,new class_243(0,0,.05));c.method_46226(denied.actual(tick)==null,"direct SELF method call refused");
   denied.close();
  });
  c.method_35951(8,()->{
   e.method_5814(x+.5,y,z+.5);e.method_24830(true);e.method_5977(false);
   var reader=NativeOnixGroundedStockMotion.watch(true,w,e,room,bounds);c.method_46226(reader!=null,"watch original after prior direct move");
   int tick=w.method_8503().method_3780();e.method_18799(new class_243(0,-.08,.3));e.method_5962().method_6239(x+.5,y,z+2.5,1.0);
   e.method_6007(); // exact stock LivingEntity tickMovement/travel path, deterministic test-only velocity
   var proof=reader.actual(tick);System.out.println("ONIX STOCK FIXTURE moved="+e.method_23321()+" before="+(z+.5)+" ground="+e.method_24828()+" y="+e.method_23318()+" proof="+(proof!=null));
   c.method_46226(proof!=null&&proof.entity().equals(e.method_5667())&&proof.pokemon().equals(e.getPokemon().getUuid())&&proof.target()==e&&proof.room()==room&&proof.tick()==tick&&proof.to().z()>proof.from().z(),"genuine stock native grounded travel/readback proof");
   e.method_5784(class_1313.field_6308,new class_243(0,0,.03));c.method_46226(reader.actual(tick)==null,"additional direct movement invalidates prior same-tick proof");
   reader.close();e.method_31472();System.out.println("ORIGINS_ONIX_MOTION {\"nativeGroundedTravel\":true,\"directSelfRefused\":true,\"sameTickOverrideInvalidates\":true,\"selectedPlayer\":false,\"nativeDamage\":false}");c.method_36036();
  });
 }
}
