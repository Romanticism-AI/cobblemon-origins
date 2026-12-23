package origins.partybond.root;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Actual stock server + original ORIGINS field-only readback, no player admission. */
public final class OriginsFieldDamageGameTest implements FabricGameTest {
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void fieldDamageIsSeparateFromPokemonHp(class_4516 context){
  var world=context.method_35943();var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:polished_andesite")).orElseThrow();
  context.method_35984(new class_2338(2,1,2),floor);
  var props=new PokemonProperties();props.setSpecies("cobblemon:swinub");props.setLevel(3);props.setAlpha(false);props.setShiny(false);props.setOriginalTrainerType(OriginalTrainerType.NONE);
  var e=props.createEntity(world,null);var feet=context.method_36052(new class_2338(2,2,2));e.method_5977(true);e.method_5814(feet.method_10263()+.5,feet.method_10264(),feet.method_10260()+.5);
  context.method_46226(world.method_18768(e),"Native stock test target did not spawn");
  context.method_35951(4,()->{
   int t=world.method_8503().method_3780();var mock=context.method_36021(class_1934.field_9215);
   // Explicitly never use this test actor for any real profile/ownership admission.
   var before=NativeWildDamageEvidence.observe(world,e,t,true);
   context.method_46226(before!=null&&before.worldHealth()>1,"Native exact field HP observation absent");
   boolean applied=e.method_5643(mock.method_48923().method_48802(mock),1f);
   var after=NativeWildDamageEvidence.observe(world,e,t,false);var result=NativeWildDamageEvidence.settle(before,after);
   context.method_46226(applied&&result!=null&&result.confirmedTarget(world,e,t)&&result.worldHealthAfter()<result.worldHealthBefore(),"Native real field-only damage not confirmed");
   context.method_46226(!result.battleHpProven()&&!result.captureWeakeningProven()&&!result.persistentPokemonHpProven()&&result.pokemonHealthAfter()==result.pokemonHealthBefore(),"Field damage must not fabricate Pokémon HP/battle/capture authority");
   e.method_31472();context.method_36036();
  });
 }

 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void strongestSlowAndExactExpiry(class_4516 context){
  var world=context.method_35943();var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:polished_andesite")).orElseThrow();
  context.method_35984(new class_2338(2,1,2),floor);
  var props=new PokemonProperties();props.setSpecies("cobblemon:numel");props.setLevel(2);props.setAlpha(false);props.setShiny(false);props.setOriginalTrainerType(OriginalTrainerType.NONE);
  var e=props.createEntity(world,null);var feet=context.method_36052(new class_2338(2,2,2));e.method_5977(true);e.method_5814(feet.method_10263()+.5,feet.method_10264(),feet.method_10260()+.5);
  context.method_46226(world.method_18768(e),"Native stock movement target did not spawn");
  context.method_35951(4,()->{
   var attr=e.method_5996(class_5134.field_23719);context.method_46226(attr!=null,"Actual movement attribute absent");
   var original=attr.method_26839();double base=attr.method_6194();
   var room=new Object();var target=new NativeF023SlowLeaseBank.Target(world,e,e.method_5667(),room,attr,true);
   var bank=new NativeF023SlowLeaseBank(true,world,new NativeF023SlowLeaseBank.Authority(){
    public boolean tick(Object w,int t){return w==world&&world.method_8503().method_18854()&&world.method_8503().method_3780()==t;}
    public boolean current(NativeF023SlowLeaseBank.Target q,int t){return tick(world,t)&&target.same(q)&&world.method_14190(e.method_5667())==e&&e.method_5805()&&e.method_5996(class_5134.field_23719)==attr;}
   });
   int tick=world.method_8503().method_3780();
   context.method_46226(bank.apply(NativeF023SlowLeaseBank.Source.F090_MUD_SLAP,target,5,15,tick)==NativeF023SlowLeaseBank.Result.APPLIED&&Math.abs(attr.method_6194()-base*.95)<1e-10,"Actual native 5% slow missing");
   context.method_46226(bank.apply(NativeF023SlowLeaseBank.Source.F085_PIT_MARKER,target,9,20,tick)==NativeF023SlowLeaseBank.Result.APPLIED&&Math.abs(attr.method_6194()-base*.91)<1e-10,"Actual native 9% strongest slow missing");
   context.method_46226(bank.apply(NativeF023SlowLeaseBank.Source.F090_MUD_SLAP,target,5,15,tick)==NativeF023SlowLeaseBank.Result.KEPT&&attr.method_26839().equals(original),"Weaker actual slow stacked, refreshed or persisted");
   for(int i=1;i<=20;i++){
    int offset=i;
    context.method_36003(i,()->{
     int now=world.method_8503().method_3780();
     context.method_46226(now==tick+offset&&bank.advance(now),"Real game tick expiry drift");
     if(offset<20)context.method_46226(Math.abs(attr.method_6194()-base*.91)<1e-10,"Premature native expiry");
     else {context.method_46226(Math.abs(attr.method_6194()-base)<1e-10&&attr.method_26839().equals(original)&&attr.method_6199(NativeExactMovementSlow.id())==null,"Actual expiry failed or modifier persisted");bank.close();e.method_31472();context.method_36036();}
    });
   }
  });
 }
}
