package origins.workshop.mixin;
import net.minecraft.class_1799;
import net.minecraft.class_2338;
import net.minecraft.class_2680;
import net.minecraft.class_3218;
import net.minecraft.class_3955;
import net.minecraft.class_7225;
import net.minecraft.class_8886;
import net.minecraft.class_9694;
import net.minecraft.class_9695;
import origins.workshop.NativeCaptureStockProductionGuard;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
/** Exact redstone Crafter result before inventory ejection/remainder/input mutation. */
@Mixin(value=class_8886.class,remap=false)
public abstract class CaptureStockCrafterMixin implements NativeCaptureStockProductionGuard.CrafterMounted{
 @Redirect(method="method_54478(Lnet/minecraft/class_2680;Lnet/minecraft/class_3218;Lnet/minecraft/class_2338;)V",
  at=@At(value="INVOKE",target="Lnet/minecraft/class_3955;method_8116(Lnet/minecraft/class_9695;Lnet/minecraft/class_7225$class_7874;)Lnet/minecraft/class_1799;",remap=false),require=1,expect=1,allow=1,remap=false)
 private class_1799 origins$filterStockCrafter(class_3955 recipe,class_9695 input,class_7225.class_7874 reg,
  class_2680 state,class_3218 world,class_2338 pos){
  return NativeCaptureStockProductionGuard.craft(world,recipe.method_8116((class_9694)input,reg));
 }
}
