package origins.equipment.mixin;
import net.minecraft.*;
import origins.equipment.CorrectedEquipmentInteractionGate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
/** Suppresses passive stock blocking for already-used marked shields, including preexisting use state.
 * Ordinary shielding and native entity/Cobblemon behavior untouched. MMO Guard Bank remains independent. */
@Mixin(value=class_1309.class,remap=false)
public abstract class CorrectedEquipmentShieldBlockingMixin implements CorrectedEquipmentInteractionGate.ShieldMounted{
 @Shadow protected class_1799 field_6277;
 @Inject(method="method_6039()Z",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyStockBlocking(CallbackInfoReturnable<Boolean> ci){
  var actor=(class_1309)(Object)this;if(CorrectedEquipmentInteractionGate.deny(actor.method_37908(),actor,field_6277))ci.setReturnValue(false);
 }
}
