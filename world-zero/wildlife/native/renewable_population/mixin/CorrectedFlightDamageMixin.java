package origins.nativeproof.mixin;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1282;
import origins.nativeproof.CorrectedNativeFlightMotion;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
/** Pilot remains physically noninteractive until an independent combat mode
 * is explicitly reviewed. No unauthorized damage or defeat/reward path. */
@Mixin(value=PokemonEntity.class,remap=false)
public abstract class CorrectedFlightDamageMixin implements CorrectedNativeFlightMotion.DamageMounted{
 @Inject(method="method_5643(Lnet/minecraft/class_1282;F)Z",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$controlledFlightDamage(class_1282 s,float a,CallbackInfoReturnable<Boolean> ci){if(CorrectedNativeFlightMotion.blockDamage((PokemonEntity)(Object)this))ci.setReturnValue(false);}
}
