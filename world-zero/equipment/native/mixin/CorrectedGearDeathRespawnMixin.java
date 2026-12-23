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
@Mixin(value=class_3244.class,remap=false)
public abstract class CorrectedGearDeathRespawnMixin implements CorrectedGearDeathRetention.DeathRespawnMounted{
 @Shadow public class_3222 field_14140;
 private static final String THREAD="Lnet/minecraft/class_2600;method_11073(Lnet/minecraft/class_2596;Lnet/minecraft/class_2547;Lnet/minecraft/class_3218;)V";
 @Inject(method="method_12068(Lnet/minecraft/class_2799;)V",at=@At(value="INVOKE",target=THREAD,shift=At.Shift.AFTER,remap=false),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$guard(class_2799 packet,CallbackInfo ci){if(packet.method_12119()==class_2799.class_2800.field_12774&&field_14140.method_6032()<=0&&CorrectedGearDeathRetention.deferRespawn(field_14140,packet))ci.cancel();}
}
