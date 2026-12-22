package origins.equipment.mixin;
import net.minecraft.*;
import origins.equipment.CorrectedPresentationCompositionUnit;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
/** Actual common resource pack status after native thread dispatch. Only play handler for
 * exact actor is observed; never cancels or replaces native required-pack behavior. */
@Mixin(value=class_8609.class,remap=false)
public abstract class CorrectedPresentationStatusMixin implements CorrectedPresentationCompositionUnit.StatusMounted{
 @Inject(method="method_52395(Lnet/minecraft/class_2856;)V",at=@At(value="INVOKE",target="Lnet/minecraft/class_2600;method_11074(Lnet/minecraft/class_2596;Lnet/minecraft/class_2547;Lnet/minecraft/class_1255;)V",shift=At.Shift.AFTER,remap=false),require=1,expect=1,allow=1,remap=false)
 private void origins$observeResourceStatus(class_2856 packet,CallbackInfo ci){
  if((Object)this instanceof class_3244 play)CorrectedPresentationCompositionUnit.observe(play.method_32311(),packet);
 }
}
