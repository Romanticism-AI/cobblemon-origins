package origins.equipment.mixin;
import net.minecraft.*;
import origins.equipment.CorrectedHudPacketArbiter;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
/** Exact outbound common packet observation only; never cancels or rewrites. */
@Mixin(value=class_8609.class,remap=false)
public abstract class CorrectedHudOutboundMixin implements CorrectedHudPacketArbiter.Mounted{
 @Inject(method="method_52391(Lnet/minecraft/class_2596;Lnet/minecraft/class_7648;)V",at=@At("HEAD"),remap=false,require=1,expect=1,allow=1)
 private void origins$observeOutboundHud(class_2596<?> packet,class_7648 callbacks,CallbackInfo ci){CorrectedHudPacketArbiter.outbound((class_8609)(Object)this,packet);}
}
