package origins.workshop.mixin;
import net.minecraft.class_1297;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2680;
import origins.workshop.NativeCaptureNurseryProtection;
import origins.workshop.NativeCaptureNurseryTerrainGuard;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
/** Central loaded-world native mutation & break entry. Actual stock display
 * transitions require a separate exact approved capability; none supplied. */
@Mixin(value=class_1937.class,remap=false)
public abstract class CaptureNurseryWorldMutationMixin implements NativeCaptureNurseryProtection.WorldMounted{
 @Inject(method="method_30092(Lnet/minecraft/class_2338;Lnet/minecraft/class_2680;II)Z",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyNurseryState(class_2338 p,class_2680 state,int flags,int depth,CallbackInfoReturnable<Boolean> ci){
  if(NativeCaptureNurseryTerrainGuard.denyStateWrite((class_1937)(Object)this,p,state))ci.setReturnValue(false);
 }
 @Inject(method="method_30093(Lnet/minecraft/class_2338;ZLnet/minecraft/class_1297;I)Z",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyNurseryWorldBreak(class_2338 p,boolean drop,class_1297 actor,int depth,CallbackInfoReturnable<Boolean> ci){
  if(NativeCaptureNurseryProtection.denyOrdinary((class_1937)(Object)this,p))ci.setReturnValue(false);
 }
}
