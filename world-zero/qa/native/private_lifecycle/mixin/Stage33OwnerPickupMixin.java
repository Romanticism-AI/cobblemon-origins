package origins.qa.lifecycle.mixin;
import net.minecraft.class_1542;
import net.minecraft.class_1657;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value=class_1542.class,remap=false)
public abstract class Stage33OwnerPickupMixin implements Stage33OwnerFreezeHooks.PickupMounted{
    @Inject(method="method_5694(Lnet/minecraft/class_1657;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
    private void origins$denyPickup(class_1657 p,CallbackInfo ci){if(Stage33OwnerFreezeHooks.denyPickup((class_1542)(Object)this,p))ci.cancel();}
}
