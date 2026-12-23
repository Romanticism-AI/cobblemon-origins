package origins.nativeproof.mixin;
import net.minecraft.*;
import origins.nativeproof.CorrectedNativeFlightMotion;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
/** Reject out-of-corridor direct stock position writes too, including restart. */
@Mixin(value=class_1297.class,remap=false)
public abstract class CorrectedFlightPositionMixin implements CorrectedNativeFlightMotion.PositionMounted{
 @Inject(method="method_5814(DDD)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$controlledPosition(double x,double y,double z,CallbackInfo ci){if(CorrectedNativeFlightMotion.blockPosition((class_1297)(Object)this,x,y,z))ci.cancel();}
 @Inject(method="method_23327(DDD)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$controlledRawPosition(double x,double y,double z,CallbackInfo ci){if(CorrectedNativeFlightMotion.blockPosition((class_1297)(Object)this,x,y,z))ci.cancel();}
}
