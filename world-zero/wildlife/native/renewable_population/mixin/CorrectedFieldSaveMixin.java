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
 @Inject(method="method_14176(Lnet/minecraft/class_3536;ZZ)V",at=@At("RETURN"),require=1,expect=1,allow=1,remap=false)
 private void origins$fieldFlushed(class_3536 progress,boolean flush,boolean disabled,CallbackInfo ci){
  CorrectedFieldCombatHost.flushed((class_3218)(Object)this,flush,disabled);
 }
}
