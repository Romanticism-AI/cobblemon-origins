package origins.nativeproof.mixin;
import net.minecraft.class_3218;
import net.minecraft.class_3536;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.nativeproof.CorrectedOrdinarySaveBoundary;
/** Optional separate corrected native save boundary. No historical mount. */
@Mixin(value=class_3218.class,remap=false)
public abstract class CorrectedOrdinaryWorldFlushMixin implements CorrectedOrdinarySaveBoundary.SaveMounted{
 @Inject(method="method_14176(Lnet/minecraft/class_3536;ZZ)V",at=@At("RETURN"),require=2,expect=2,allow=2,remap=false)
 private void origins$correctedFlush(class_3536 progress,boolean flush,boolean disabled,CallbackInfo ci){CorrectedOrdinarySaveBoundary.onFlushed((class_3218)(Object)this,flush,disabled);}
}
