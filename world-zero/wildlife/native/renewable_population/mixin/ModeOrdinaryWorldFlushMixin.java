package origins.nativeproof.mixin;
import net.minecraft.class_3218;
import net.minecraft.class_3536;
import origins.nativeproof.ModeOrdinaryNativeSaveBoundary;
import origins.nativeproof.ModeCaptureNativeSaveBoundary;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
/** Candidate passive Mixin only. Deliberately absent from any active mod configuration. */
@Mixin(value=class_3218.class,remap=false)
public abstract class ModeOrdinaryWorldFlushMixin implements ModeOrdinaryNativeSaveBoundary.SaveMounted,ModeCaptureNativeSaveBoundary.SaveMounted{
    @Inject(method="method_14176(Lnet/minecraft/class_3536;ZZ)V",at=@At("RETURN"),require=2,expect=2,allow=2,remap=false)
    private void origins$observeModeV2OrdinaryFlush(class_3536 progress,boolean flush,boolean savingDisabled,CallbackInfo ci){
        ModeOrdinaryNativeSaveBoundary.onFlushed((class_3218)(Object)this,flush,savingDisabled);
        ModeCaptureNativeSaveBoundary.onFlushed((class_3218)(Object)this,flush,savingDisabled);
    }
}
