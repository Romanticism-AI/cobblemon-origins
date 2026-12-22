package origins.nativeproof.mixin;
import com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.properties.UncatchableProperty;
import origins.nativeproof.ModeCaptureNativeObserver;
import origins.nativeproof.ModeCaptureSpawnHost;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
/** Optional only: exact release BCI153 stock catchability decision. */
@Mixin(value=EmptyPokeBallEntity.class,remap=false)
public abstract class ModeCaptureCatchabilityMixin implements ModeCaptureSpawnHost.CatchabilityMounted {
    @Redirect(method="method_7454(Lnet/minecraft/class_3966;)V",at=@At(value="INVOKE",
        target="Lcom/cobblemon/mod/common/pokemon/properties/UncatchableProperty;isCatchable(Lcom/cobblemon/mod/common/entity/pokemon/PokemonEntity;)Z",remap=false),
        require=1,expect=1,allow=1,remap=false)
    private boolean origins$stockCatchability(UncatchableProperty property,PokemonEntity target){
        boolean original=property.isCatchable(target);
        return ModeCaptureNativeObserver.stockCatchability(original,target,(EmptyPokeBallEntity)(Object)this);
    }
}
