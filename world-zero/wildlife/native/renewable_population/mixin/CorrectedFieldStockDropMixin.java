package origins.nativeproof.mixin;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1282;
import net.minecraft.class_3218;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.nativeproof.CorrectedFieldLootFence;
/** Suppress stock Vanilla item/equipment/XP and killer attribution for field marker. */
@Mixin(value=PokemonEntity.class,remap=false)
abstract class CorrectedFieldStockDropMixin implements CorrectedFieldLootFence.EntityMounted {
 @Inject(method="method_16080(Lnet/minecraft/class_3218;Lnet/minecraft/class_1282;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$fieldNoStockReward(class_3218 world,class_1282 source,CallbackInfo ci){if(CorrectedFieldLootFence.suppress((PokemonEntity)(Object)this))ci.cancel();}
}
