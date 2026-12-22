package origins.qa.lifecycle.mixin;
import net.minecraft.class_1282;
import net.minecraft.class_3222;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(value=class_3222.class,remap=false)
public abstract class Stage33OwnerDamageMixin implements Stage33OwnerFreezeHooks.DamageMounted{
    @Inject(method="method_5643(Lnet/minecraft/class_1282;F)Z",at=@At("HEAD"),require=1,expect=1,allow=1,remap=false)
    private void origins$markDamage(class_1282 source,float amount,CallbackInfoReturnable<Boolean> cir){
        if(Float.isFinite(amount)&&amount>0)Stage33OwnerFreezeHooks.naturalDamage((class_3222)(Object)this);
    }
}
