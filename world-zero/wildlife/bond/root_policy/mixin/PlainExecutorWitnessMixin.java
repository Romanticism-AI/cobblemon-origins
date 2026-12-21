package origins.qa.lifecycle.mixin;
import net.minecraft.class_3244;
import net.minecraft.class_7472;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.qa.lifecycle.NativePlainExecutorWitness;
/** Required pinned original queued plain command executor observer. Noncanceling, no stock invocation or write. */
@Mixin(value=class_3244.class,remap=false)
abstract class PlainExecutorWitnessMixin{
    @Inject(method="method_44356(Lnet/minecraft/class_7472;)V",
        at=@At(value="INVOKE",target="Lnet/minecraft/class_3244;method_58590(Ljava/lang/String;)V",remap=false),
        remap=false,require=1,expect=1,allow=1)
    private void origins$plainExecutorWitness(class_7472 packet,CallbackInfo ci){
        NativePlainExecutorWitness.observe((class_3244)(Object)this,packet);
    }
}
