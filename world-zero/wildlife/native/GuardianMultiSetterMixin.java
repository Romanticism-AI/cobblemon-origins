package origins.nativeproof.guardianmixins;

import origins.nativeproof.GuardianMultiHpBoundary;

import com.cobblemon.mod.common.pokemon.Pokemon;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** OFF candidate, observes all setter calls; never cancels native write. */
@Mixin(value=Pokemon.class,remap=false)
public abstract class GuardianMultiSetterMixin implements GuardianMultiHpBoundary.SetterMounted {
    @Inject(method="setCurrentHealth",at=@At("HEAD"),require=1,expect=1,allow=1,remap=false)
    private void origins$observe(int hp,CallbackInfo info){
        GuardianMultiHpBoundary.setter((Pokemon)(Object)this);
    }
}
