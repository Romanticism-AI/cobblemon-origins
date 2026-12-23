package origins.nativeproof.mixin;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import origins.nativeproof.CorrectedNativeFlightMotion;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
/** Actual stock move fence; an orphan persisted marker cannot wander. */
@Mixin(value=PokemonEntity.class,remap=false)
public abstract class CorrectedFlightMovementMixin implements CorrectedNativeFlightMotion.MovementMounted{
 @Inject(method="method_5784(Lnet/minecraft/class_1313;Lnet/minecraft/class_243;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$controlledMove(class_1313 kind,class_243 delta,CallbackInfo ci){
  if(CorrectedNativeFlightMotion.blockMove((PokemonEntity)(Object)this,kind,delta))ci.cancel();
 }
}
