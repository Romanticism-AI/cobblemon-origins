package origins.equipment.mixin;
import net.minecraft.*;
import origins.equipment.CorrectedPhysicalGearCustodyGate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(value=class_3244.class,remap=false)
public abstract class CorrectedPhysicalGearActionMixin implements CorrectedPhysicalGearCustodyGate.ActionMounted{
 @Shadow public class_3222 field_14140;
 @Shadow public abstract void method_41255(int sequence);
 private static final String THREAD="Lnet/minecraft/class_2600;method_11073(Lnet/minecraft/class_2596;Lnet/minecraft/class_2547;Lnet/minecraft/class_3218;)V";
 @Inject(method="method_12066(Lnet/minecraft/class_2846;)V",at=@At(value="INVOKE",target=THREAD,shift=At.Shift.AFTER,remap=false),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyCustodyAction(class_2846 action,CallbackInfo ci){
  if(CorrectedPhysicalGearCustodyGate.denyAction(field_14140,action.method_12363())){if(action.method_42079()>=0)method_41255(action.method_42079());field_14140.field_7512.method_34252();if(field_14140.field_7512!=field_14140.field_7498)field_14140.field_7498.method_34252();ci.cancel();}
 }
}
