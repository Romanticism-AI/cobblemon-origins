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
@Mixin(value=class_3324.class,remap=false)
public abstract class CorrectedGearDeathManagerMixin implements CorrectedGearDeathRetention.DeathManagerMounted{
 @Inject(method="method_14556(Lnet/minecraft/class_3222;ZLnet/minecraft/class_1297$class_5529;)Lnet/minecraft/class_3222;",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$guard(class_3222 old,boolean alive,class_1297.class_5529 reason,CallbackInfoReturnable<class_3222> cir){if(!alive&&CorrectedGearDeathRetention.denyRespawn(old))cir.setReturnValue(old);}
 @Inject(method="method_14556(Lnet/minecraft/class_3222;ZLnet/minecraft/class_1297$class_5529;)Lnet/minecraft/class_3222;",at=@At("RETURN"),require=1,expect=1,allow=1,remap=false)
 private void origins$finish(class_3222 old,boolean alive,class_1297.class_5529 reason,CallbackInfoReturnable<class_3222> cir){var replacement=cir.getReturnValue();if(replacement!=old)CorrectedGearDeathRetention.managerReturn(old,replacement,alive);}
 @Inject(method="method_14577(Lnet/minecraft/class_3222;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$preservePrior(class_3222 p,CallbackInfo ci){if(CorrectedGearDeathRetention.denySave(p))ci.cancel();}
}
