package origins.workshop.mixin;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2350;
import net.minecraft.class_2665;
import origins.workshop.NativeCaptureNurseryTerrainGuard;
import origins.workshop.NativeCaptureNurseryProtection;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
@Mixin(value=class_2665.class,remap=false)
public abstract class CaptureNurseryPistonMixin implements NativeCaptureNurseryProtection.PistonMounted{
 @Inject(method="method_11481(Lnet/minecraft/class_1937;Lnet/minecraft/class_2338;Lnet/minecraft/class_2350;Z)Z",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyNurseryPiston(class_1937 w,class_2338 p,class_2350 direction,boolean extend,CallbackInfoReturnable<Boolean> ci){
  if(NativeCaptureNurseryTerrainGuard.denyPiston(w,p))ci.setReturnValue(false);
 }
}
