package origins.nativeproof.mixin;
import net.minecraft.class_3218;
import net.minecraft.class_3536;
import origins.nativeproof.FiftyNativeSaveBoundary;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
/** Candidate passive Mixin only. Deliberately absent from any active mod configuration. */
@Mixin(class_3218.class)
abstract class FiftyWorldFlushMixin{
    @Inject(method="method_14176",at=@At("RETURN"),require=1)
    private void origins$observeFiftyRealEntityFlush(class_3536 progress,boolean flush,boolean savingDisabled,CallbackInfo ci){
        FiftyNativeSaveBoundary.onFlushed((class_3218)(Object)this,flush,savingDisabled);
    }
}
