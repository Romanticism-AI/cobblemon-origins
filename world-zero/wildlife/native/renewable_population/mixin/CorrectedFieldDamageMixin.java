package origins.nativeproof.mixin;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1282;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import origins.nativeproof.CorrectedFieldCombatHost;

/** Optional field candidate marker guard. Ordinary unmanaged stock damage remains unchanged. */
@Mixin(value=PokemonEntity.class,remap=false)
public abstract class CorrectedFieldDamageMixin implements CorrectedFieldCombatHost.DamageMounted {
 @Inject(method="method_5643(Lnet/minecraft/class_1282;F)Z",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$fieldDamageHead(class_1282 source,float amount,CallbackInfoReturnable<Boolean> ci){
  if(!CorrectedFieldCombatHost.allowDamage((PokemonEntity)(Object)this,source,amount))ci.setReturnValue(false);
 }
 @Inject(method="method_5643(Lnet/minecraft/class_1282;F)Z",at=@At("RETURN"),require=1,expect=1,allow=1,remap=false)
 private void origins$fieldDamageReturn(class_1282 source,float amount,CallbackInfoReturnable<Boolean> ci){
  CorrectedFieldCombatHost.damageReturned((PokemonEntity)(Object)this,source,amount,ci.getReturnValueZ());
 }
}
