package origins.nativeproof.mixin;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1297;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import origins.nativeproof.CorrectedPopulationTemperament;
/** Orphan selected originals and foreign/unauthorized target calls fail closed. */
@Mixin(value=PokemonEntity.class,remap=false)
public abstract class CorrectedPopulationTemperamentMixin implements CorrectedPopulationTemperament.Mounted{
 @Inject(method="method_6121(Lnet/minecraft/class_1297;)Z",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$populationMeleeHead(class_1297 target,CallbackInfoReturnable<Boolean> ci){if(!CorrectedPopulationTemperament.allowMelee((PokemonEntity)(Object)this,target))ci.setReturnValue(false);}
}
