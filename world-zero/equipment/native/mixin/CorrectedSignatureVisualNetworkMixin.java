package origins.equipment.mixin;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.equipment.CorrectedSignatureVisualControl;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(value=class_8609.class,remap=false)
public abstract class CorrectedSignatureVisualNetworkMixin implements CorrectedSignatureVisualControl.Transformed {
 @Shadow @Final protected MinecraftServer field_45012;
 @Shadow @Final protected class_2535 field_45013;
 @Override public class_2535 origins$signatureConnection(){return field_45013;}
 @Inject(method="method_52391(Lnet/minecraft/class_2596;Lnet/minecraft/class_7648;)V",at=@At("RETURN"),require=1,expect=1,allow=1,remap=false)
 private void origins$outbound(class_2596<?> p,class_7648 callbacks,CallbackInfo ci){CorrectedSignatureVisualControl.outbound(field_45012,(class_8609)(Object)this,p);}
 @Inject(method="method_52395(Lnet/minecraft/class_2856;)V",at=@At(value="INVOKE",target="Lnet/minecraft/class_2600;method_11074(Lnet/minecraft/class_2596;Lnet/minecraft/class_2547;Lnet/minecraft/class_1255;)V",shift=At.Shift.AFTER,remap=false),require=1,expect=1,allow=1,remap=false)
 private void origins$inbound(class_2856 p,CallbackInfo ci){CorrectedSignatureVisualControl.inbound(field_45012,(class_8609)(Object)this,p);}
}
