package origins.workshop.mixin;
import java.util.Optional;
import net.minecraft.class_1863;
import net.minecraft.class_1937;
import net.minecraft.class_2609;
import net.minecraft.class_9695;
import origins.workshop.NativeCaptureStockProductionGuard;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
/** Exact stock furnace recipe lookup. An empty recipe cannot newly consume
 * fuel or commit a result, and the existing native idle/cooldown path remains. */
@Mixin(value=class_2609.class,remap=false)
public abstract class CaptureStockFurnaceMixin implements NativeCaptureStockProductionGuard.FurnaceMounted{
 @SuppressWarnings({"rawtypes","unchecked"})
 @Redirect(method="method_31651(Lnet/minecraft/class_1937;Lnet/minecraft/class_2338;Lnet/minecraft/class_2680;Lnet/minecraft/class_2609;)V",
  at=@At(value="INVOKE",target="Lnet/minecraft/class_1863$class_7266;method_42303(Lnet/minecraft/class_9695;Lnet/minecraft/class_1937;)Ljava/util/Optional;",remap=false),require=1,expect=1,allow=1,remap=false)
 private static Optional<?> origins$filterStockFurnace(class_1863.class_7266 cache,class_9695 input,class_1937 world){
  return NativeCaptureStockProductionGuard.furnace(world,cache.method_42303(input,world));
 }
}
