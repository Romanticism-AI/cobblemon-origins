package origins.nativeproof.mixin;
import origins.nativeproof.GuardianSelectedNativeGuard;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1282;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
/** Entity field damage is not stock battle Pokémon HP. */
@Mixin(value=PokemonEntity.class,remap=false)
public abstract class GuardianSelectedDamageGuardMixin implements GuardianSelectedNativeGuard.DamageMounted{
 @Inject(method="method_5643(Lnet/minecraft/class_1282;F)Z",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$selectedGuardianDamage(class_1282 s,float a,CallbackInfoReturnable<Boolean> ci){if(GuardianSelectedNativeGuard.blockDamage((PokemonEntity)(Object)this))ci.setReturnValue(false);}
}
