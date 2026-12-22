package origins.equipment.mixin;
import net.minecraft.*;
import origins.equipment.CorrectedGearDeathRetention;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
@Mixin(value=class_3222.class,remap=false)
public abstract class CorrectedGearDeathCopyMixin implements CorrectedGearDeathRetention.DeathCopyMounted{
 @Inject(method="method_14203(Lnet/minecraft/class_3222;Z)V",at=@At("RETURN"),require=1,expect=1,allow=1,remap=false)
 private void origins$copy(class_3222 old,boolean alive,CallbackInfo ci){CorrectedGearDeathRetention.copyReturn((class_3222)(Object)this,old,alive);}
}
