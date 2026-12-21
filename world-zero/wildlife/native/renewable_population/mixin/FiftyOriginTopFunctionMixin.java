package origins.nativeproof.mixin;
import net.minecraft.class_2991;
import net.minecraft.class_2158;
import net.minecraft.class_2168;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.nativeproof.FiftyOriginNativeObserver;
@Mixin(class_2991.class)
abstract class FiftyOriginTopFunctionMixin{
 @Inject(method="method_12904",at=@At("HEAD"),require=1)
 private void origins$originTopStart(class_2158<class_2168> f,class_2168 src,CallbackInfo ci){FiftyOriginNativeObserver.beginTop(f,src);}
 @Inject(method="method_12904",at=@At("RETURN"),require=1)
 private void origins$originTopEnd(class_2158<class_2168> f,class_2168 src,CallbackInfo ci){FiftyOriginNativeObserver.endTop(f,src);}
}
