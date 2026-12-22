package origins.partybond.root.mixin;
import net.minecraft.*;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import origins.partybond.root.PrivateWhiteSealHook;
@Mixin(value=class_1309.class,remap=false)
abstract class WhiteSealApplicationMixin{
 @Inject(method="method_37222(Lnet/minecraft/class_1293;Lnet/minecraft/class_1297;)Z",at=@At(value="HEAD",remap=false),cancellable=true,remap=false,require=1,expect=1,allow=1)
 private void origins$whiteSeal(class_1293 effect,class_1297 source,CallbackInfoReturnable<Boolean> ci){if(PrivateWhiteSealHook.block((class_1309)(Object)this,effect,source))ci.setReturnValue(false);}
}
