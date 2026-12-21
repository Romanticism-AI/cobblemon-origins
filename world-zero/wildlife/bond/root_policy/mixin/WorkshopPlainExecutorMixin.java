package origins.qa.lifecycle.mixin;
import net.minecraft.class_3244;
import net.minecraft.class_7472;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.qa.lifecycle.NativePlainExecutorWitness;
import origins.qa.lifecycle.NativeWorkshopPlainWitness;
/** Separate signed 32 stage candidate. Stock plain command invoked once, neither canceled nor rewritten. */
@Mixin(value=class_3244.class,remap=false)
abstract class WorkshopPlainExecutorMixin{
    @Inject(method="method_44356(Lnet/minecraft/class_7472;)V",at=@At(value="INVOKE",target="Lnet/minecraft/class_3244;method_58590(Ljava/lang/String;)V",remap=false),
        remap=false,require=1,expect=1,allow=1)
    private void origins$plainExecutorWitness32(class_7472 packet,CallbackInfo ci){
        NativePlainExecutorWitness.observe((class_3244)(Object)this,packet);
        NativeWorkshopPlainWitness.before((class_3244)(Object)this,packet);
    }
    @Inject(method="method_44356(Lnet/minecraft/class_7472;)V",at=@At(value="INVOKE",target="Lnet/minecraft/class_3244;method_58590(Ljava/lang/String;)V",shift=At.Shift.AFTER,remap=false),
        remap=false,require=1,expect=1,allow=1)
    private void origins$workshopAfter32(class_7472 packet,CallbackInfo ci){
        NativeWorkshopPlainWitness.after((class_3244)(Object)this,packet);
    }
}
