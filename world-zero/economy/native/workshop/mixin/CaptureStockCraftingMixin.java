package origins.workshop.mixin;
import net.minecraft.class_1657;
import net.minecraft.class_1703;
import net.minecraft.class_1714;
import net.minecraft.class_1731;
import net.minecraft.class_1799;
import net.minecraft.class_1937;
import net.minecraft.class_3955;
import net.minecraft.class_7225;
import net.minecraft.class_8566;
import net.minecraft.class_8786;
import net.minecraft.class_9694;
import net.minecraft.class_9695;
import origins.workshop.NativeCaptureStockProductionGuard;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
/** Both player 2x2 and table 3x3 use this exact result computation. */
@Mixin(value=class_1714.class,remap=false)
public abstract class CaptureStockCraftingMixin implements NativeCaptureStockProductionGuard.CraftMounted{
 @Redirect(method="method_17399(Lnet/minecraft/class_1703;Lnet/minecraft/class_1937;Lnet/minecraft/class_1657;Lnet/minecraft/class_8566;Lnet/minecraft/class_1731;Lnet/minecraft/class_8786;)V",
  at=@At(value="INVOKE",target="Lnet/minecraft/class_3955;method_8116(Lnet/minecraft/class_9695;Lnet/minecraft/class_7225$class_7874;)Lnet/minecraft/class_1799;",remap=false),require=1,expect=1,allow=1,remap=false)
 private static class_1799 origins$filterStockCraft(class_3955 recipe,class_9695 input,class_7225.class_7874 reg,
   class_1703 menu,class_1937 world,class_1657 actor,class_8566 crafting,class_1731 result,class_8786<class_3955> selected){
  return NativeCaptureStockProductionGuard.craft(world,recipe.method_8116((class_9694)input,reg));
 }
}
