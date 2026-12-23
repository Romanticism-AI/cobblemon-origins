package origins.nativeproof.mixin;
import com.cobblemon.mod.common.entity.pokemon.PokemonServerDelegate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.nativeproof.CorrectedFieldLootFence;
/** Suppress actual delayed held item and form/drop-table native path too. */
@Mixin(value=PokemonServerDelegate.class,remap=false)
abstract class CorrectedFieldDelayedDropMixin implements CorrectedFieldLootFence.DelegateMounted {
 @Inject(method="doDeathDrops()V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$fieldNoDelayedReward(CallbackInfo ci){if(CorrectedFieldLootFence.suppress(((PokemonServerDelegate)(Object)this).getEntity()))ci.cancel();}
}
