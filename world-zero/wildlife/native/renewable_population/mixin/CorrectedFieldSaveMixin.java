package origins.nativeproof.mixin;

import net.minecraft.class_3218;
import net.minecraft.class_3536;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.nativeproof.CorrectedFieldCombatHost;
@Mixin(value=class_3218.class,remap=false)
public abstract class CorrectedFieldSaveMixin implements CorrectedFieldCombatHost.SaveMounted {
 // Exact released intermediary BCI 61 is the explicit entity-manager flush.
 // BCI 10 is savingDisabled return; BCI 74 is shared by ordinary saves.
 // Inject once AFTER the actual full flush, not either generic RETURN.
 @Inject(method="method_14176(Lnet/minecraft/class_3536;ZZ)V",at=@At(value="INVOKE",target="Lnet/minecraft/class_5579;method_31836()V",shift=At.Shift.AFTER,remap=false),require=1,expect=1,allow=1,remap=false)
 private void origins$fieldFlushed(class_3536 progress,boolean flush,boolean disabled,CallbackInfo ci){
  CorrectedFieldCombatHost.flushed((class_3218)(Object)this,flush,disabled);
 }
}
