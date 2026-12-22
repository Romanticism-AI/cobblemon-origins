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
@Mixin(value=class_1657.class,remap=false)
public abstract class CorrectedGearDeathActorMixin implements CorrectedGearDeathRetention.DeathActorMounted{
 @Inject(method="method_16078()V",at=@At("HEAD"),require=1,expect=1,allow=1,remap=false)
 private void origins$head(CallbackInfo ci){CorrectedGearDeathRetention.deathHead((class_1657)(Object)this);}
 @Inject(method="method_16078()V",at=@At("RETURN"),require=1,expect=1,allow=1,remap=false)
 private void origins$return(CallbackInfo ci){CorrectedGearDeathRetention.deathReturn((class_1657)(Object)this);}
}
