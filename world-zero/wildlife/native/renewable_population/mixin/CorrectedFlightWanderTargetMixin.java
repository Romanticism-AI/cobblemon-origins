package origins.nativeproof.mixin;
import com.cobblemon.mod.common.entity.pokemon.ai.tasks.ChooseFlightWanderTargetTask;
import net.minecraft.*;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import origins.nativeproof.CorrectedFlightCorridorGate;
@Mixin(value=ChooseFlightWanderTargetTask.class,remap=false)
public abstract class CorrectedFlightWanderTargetMixin implements CorrectedFlightCorridorGate.Mounted{
 @Redirect(method="create$lambda$0$0$0",at=@At(value="INVOKE",target="Lnet/minecraft/class_5533;method_31524(Lnet/minecraft/class_1314;IIDDFII)Lnet/minecraft/class_243;"),require=1,remap=false)
 private static class_243 origins$boundedFlightTarget(class_1314 e,int a,int b,double x,double z,float rad,int c,int d){return CorrectedFlightCorridorGate.choose(e,()->class_5533.method_31524(e,a,b,x,z,rad,c,d));}
}
