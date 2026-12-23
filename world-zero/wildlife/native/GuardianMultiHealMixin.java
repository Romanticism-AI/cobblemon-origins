package origins.nativeproof.guardianmixins;

import origins.nativeproof.GuardianMultiHpBoundary;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.battles.interpreter.instructions.HealInstruction;
import kotlin.Unit;
import kotlin.jvm.functions.Function0;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** OFF candidate, exact pinned Kotlin default bridge; no registration. */
@Mixin(value=HealInstruction.class,remap=false)
public abstract class GuardianMultiHealMixin implements GuardianMultiHpBoundary.HealMounted {
    @Redirect(method="invoke",at=@At(value="INVOKE",
        target="Lcom/cobblemon/mod/common/api/battles/model/PokemonBattle;dispatchWaiting$default(Lcom/cobblemon/mod/common/api/battles/model/PokemonBattle;FLkotlin/jvm/functions/Function0;ILjava/lang/Object;)V"),
        require=1,expect=1,allow=1,remap=false)
    private void origins$heal(PokemonBattle b,float delay,Function0<Unit> stock,int mask,Object marker,
                              PokemonBattle expected){
        if(marker!=null)throw new UnsupportedOperationException("Super calls with default arguments not supported in this target, function: dispatchWaiting");
        if((mask&1)!=0)delay=1f;
        b.dispatchWaiting(delay,b==expected?GuardianMultiHpBoundary.heal(b,(HealInstruction)(Object)this,stock):stock);
    }
}
