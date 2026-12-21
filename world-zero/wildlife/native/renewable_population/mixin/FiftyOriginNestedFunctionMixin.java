package origins.nativeproof.mixin;
import net.minecraft.class_8862;
import net.minecraft.class_8868;
import net.minecraft.class_8839;
import net.minecraft.class_8854;
import net.minecraft.class_8937;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.nativeproof.FiftyOriginNativeObserver;
@Mixin(class_8862.class)
abstract class FiftyOriginNestedFunctionMixin{
 @Shadow @Final private class_8868<?> field_46747;
 @Inject(method="method_54851",at=@At("HEAD"),require=1)
 private void origins$originActualNested(class_8839<?> source,class_8854<?> queue,class_8937 frame,CallbackInfo ci){FiftyOriginNativeObserver.scheduled(field_46747,source);}
}
