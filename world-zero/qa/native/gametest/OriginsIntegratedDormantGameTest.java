package origins.nativeproof;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** All exact native Mixin systems loaded together on a disposable stock
 * GameTest server, no runtime activation, online players or actual permit. */
public final class OriginsIntegratedDormantGameTest implements FabricGameTest{
 private static boolean transformed(String name){try{var c=Class.forName(name);var m=c.getDeclaredMethod("transformed");return m.trySetAccessible()&&Boolean.TRUE.equals(m.invoke(null));}catch(Exception|LinkageError e){throw new IllegalStateException(name,e);}}
 private static boolean marker(String mark,String target){try{return Class.forName(mark).isAssignableFrom(Class.forName(target));}catch(Exception|LinkageError e){throw new IllegalStateException(mark,e);}}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=200)
 public void allRequiredNativeSeams(class_4516 c){
  String[] sources={"origins.nativeproof.CorrectedOriginNativeObserver","origins.nativeproof.ModeCaptureSpawnHost","origins.nativeproof.CorrectedCaptureOnlineStoreWitness","origins.nativeproof.CorrectedOrdinaryFirstEngagementHost","origins.nativeproof.GuardianMultiHpBoundary","origins.nativeproof.GuardianSelectedNativeGuard","origins.nativeproof.CorrectedFieldCombatHost","origins.equipment.CorrectedEquipmentInteractionGate","origins.equipment.CorrectedPhysicalGearCustodyGate","origins.equipment.CorrectedGearDeathRetention","origins.partybond.root.CorrectedClassDamageHook","origins.partybond.root.CorrectedSturdyDamageHook"};
  int checks=0;for(String v:sources){c.method_46226(transformed(v),"required actual transform "+v);checks++;}
  String[][] markers={
   {"origins.qa.lifecycle.Stage33OwnerFreezeHooks$PacketsMounted","net.minecraft.class_3244"},
   {"origins.qa.lifecycle.Stage33OwnerFreezeHooks$PickupMounted","net.minecraft.class_1542"},
   {"origins.qa.lifecycle.Stage33OwnerFreezeHooks$DamageMounted","net.minecraft.class_3222"},
   {"origins.nativeproof.CorrectedCaptureRequestObserver$Mounted","net.minecraft.class_3244"},
   {"origins.partybond.root.CorrectedCombatBondCompositionUnit$Mounted","net.minecraft.class_3244"},
   {"origins.huntxp.CorrectedTalentCommandInput$Mounted","net.minecraft.class_3244"},
   {"origins.nativeproof.CorrectedFactionMembershipNative$CommandMounted","net.minecraft.class_3244"},
   {"origins.workshop.CorrectedCaptureProcurementCommand$Mounted","net.minecraft.class_3244"},
   {"origins.nativeproof.CorrectedOrdinarySaveBoundary$SaveMounted","net.minecraft.class_3218"},
   {"origins.nativeproof.ModeCaptureNativeSaveBoundary$SaveMounted","net.minecraft.class_3218"},
   {"origins.equipment.CorrectedPresentationCompositionUnit$StatusMounted","net.minecraft.class_8609"},
   {"origins.equipment.CorrectedHudPacketArbiter$Mounted","net.minecraft.class_8609"},
   {"origins.workshop.NativeCaptureNurseryProtection$ApricornMounted","com.cobblemon.mod.common.block.ApricornBlock"},
   {"origins.workshop.NativeCaptureNurseryProtection$BreakMounted","net.minecraft.class_3225"},
   {"origins.workshop.NativeCaptureNurseryProtection$WorldMounted","net.minecraft.class_1937"},
   {"origins.workshop.NativeCaptureNurseryProtection$ExplosionMounted","net.minecraft.class_1927"},
   {"origins.workshop.NativeCaptureNurseryProtection$PistonMounted","net.minecraft.class_2665"},
   {"origins.workshop.NativeCaptureStockProductionGuard$CraftMounted","net.minecraft.class_1714"},
   {"origins.workshop.NativeCaptureStockProductionGuard$CrafterMounted","net.minecraft.class_8886"},
   {"origins.workshop.NativeCaptureStockProductionGuard$FurnaceMounted","net.minecraft.class_2609"}
  };for(var q:markers){c.method_46226(marker(q[0],q[1]),"required actual marker "+q[0]);checks++;}
  System.out.println("ORIGINS_INTEGRATED_DORMANT_MARKERS "+checks);c.method_36036();
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=200)
 public void unmountedStockWorldAndPlayer(class_4516 c){
  var w=c.method_35943();var pos=c.method_36052(new class_2338(1,2,1));var old=w.method_8320(pos);
  c.method_46226(w.method_8652(pos,class_2246.field_10340.method_9564(),3)&&w.method_8320(pos).method_26204()==class_2246.field_10340,"Unmounted terrain unexpectedly fenced");
  c.method_46226(w.method_8652(pos,old,3),"Unmounted stock terrain restore");
  var a=c.method_36021(class_1934.field_9215);c.method_46226(a!=null&&!origins.equipment.CorrectedGearDeathRetention.frozen(a),"Unmounted stock mock actor unexpectedly frozen");
  float hp=a.method_6032();boolean accepted=a.method_5643(w.method_48963().method_48820(),2.0f);c.method_46226(accepted&&a.method_6032()<hp,"Unmounted stock native damage suppressed");
  System.out.println("ORIGINS_INTEGRATED_DORMANT_STOCK PASS");c.method_36036();
 }
}
