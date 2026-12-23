package origins.workshop.mixin;
import net.minecraft.class_2338;
import net.minecraft.class_3218;
import net.minecraft.class_3225;
import origins.workshop.NativeCaptureNurseryProtection;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Exact direct vanilla native tryBreakBlock cancellation; no registration. */
@Mixin(value=class_3225.class,remap=false)
public abstract class CaptureNurseryBlockBreakMixin implements NativeCaptureNurseryProtection.BreakMounted{
 @Shadow protected class_3218 field_14007;
 @Inject(method="method_14266(Lnet/minecraft/class_2338;)Z",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyNativeNurseryBreak(class_2338 pos,CallbackInfoReturnable<Boolean> ci){
  if(NativeCaptureNurseryProtection.denyOrdinary(field_14007,pos))ci.setReturnValue(false);
 }
}
