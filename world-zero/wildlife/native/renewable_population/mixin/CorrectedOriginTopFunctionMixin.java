package origins.nativeproof.mixin;
import net.minecraft.class_2991;
import net.minecraft.class_2158;
import net.minecraft.class_2168;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.nativeproof.CorrectedOriginNativeObserver;
@Mixin(class_2991.class)
abstract class CorrectedOriginTopFunctionMixin implements CorrectedOriginNativeObserver.TopMounted{
 @Inject(method="method_12904",at=@At("HEAD"),require=1,expect=1,allow=1)
 private void origins$correctedOriginTopStart(class_2158<class_2168> f,class_2168 src,CallbackInfo ci){CorrectedOriginNativeObserver.beginTop(f,src);}
 @Inject(method="method_12904",at=@At("RETURN"),require=1,expect=1,allow=1)
 private void origins$correctedOriginTopEnd(class_2158<class_2168> f,class_2168 src,CallbackInfo ci){CorrectedOriginNativeObserver.endTop(f,src);}
}
