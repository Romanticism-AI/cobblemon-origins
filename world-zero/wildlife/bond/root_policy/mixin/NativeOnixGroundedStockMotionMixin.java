package origins.partybond.root.mixin;
import net.minecraft.*;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.partybond.root.NativeOnixGroundedStockMotion;
/** OFF and read-only. The default runtime does not include this mixin. */
@Mixin(value=class_1297.class,remap=false)
public abstract class NativeOnixGroundedStockMotionMixin implements NativeOnixGroundedStockMotion.Mounted{
 @Inject(method="method_5784(Lnet/minecraft/class_1313;Lnet/minecraft/class_243;)V",at=@At("HEAD"),require=1,expect=1,allow=1,remap=false)
 private void origins$onixObserveHead(class_1313 kind,class_243 delta,CallbackInfo ci){NativeOnixGroundedStockMotion.head((class_1297)(Object)this,kind,delta);}
 @Inject(method="method_5784(Lnet/minecraft/class_1313;Lnet/minecraft/class_243;)V",at=@At("RETURN"),require=4,expect=4,allow=4,remap=false)
 private void origins$onixObserveTail(class_1313 kind,class_243 delta,CallbackInfo ci){NativeOnixGroundedStockMotion.tail((class_1297)(Object)this,kind,delta);}
}
