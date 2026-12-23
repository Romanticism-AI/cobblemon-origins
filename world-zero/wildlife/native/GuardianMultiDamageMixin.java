package origins.nativeproof.guardianmixins;

import origins.nativeproof.GuardianMultiHpBoundary;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.battles.interpreter.Effect;
import com.cobblemon.mod.common.battles.dispatch.*;
import com.cobblemon.mod.common.battles.interpreter.instructions.DamageInstruction;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import kotlin.jvm.functions.Function0;
import kotlin.jvm.internal.Ref;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** OFF candidate, no mixin configuration entry. */
@Mixin(value=DamageInstruction.class,remap=false)
public abstract class GuardianMultiDamageMixin implements GuardianMultiHpBoundary.DamageMounted {
    @Redirect(method="postActionEffect$lambda$0",at=@At(value="INVOKE",
        target="Lcom/cobblemon/mod/common/api/battles/model/PokemonBattle;dispatch(Lkotlin/jvm/functions/Function0;)V"),
        require=1,expect=1,allow=1,remap=false)
    private static void origins$lethal(PokemonBattle b,Function0<? extends DispatchResult> stock,
        BattlePokemon target,Ref.BooleanRef faint,String hp,Effect effect,BattlePokemon other,
        PokemonBattle expected,DamageInstruction instruction,CauserInstruction cause){
        b.dispatch(b==expected?GuardianMultiHpBoundary.damage(b,instruction,target,stock):stock);
    }
    @Redirect(method="postActionEffect$lambda$0",at=@At(value="INVOKE",
        target="Lcom/cobblemon/mod/common/api/battles/model/PokemonBattle;dispatchToFront(Lkotlin/jvm/functions/Function0;)V"),
        require=1,expect=1,allow=1,remap=false)
    private static void origins$nonlethal(PokemonBattle b,Function0<? extends DispatchResult> stock,
        BattlePokemon target,Ref.BooleanRef faint,String hp,Effect effect,BattlePokemon other,
        PokemonBattle expected,DamageInstruction instruction,CauserInstruction cause){
        b.dispatchToFront(b==expected?GuardianMultiHpBoundary.damage(b,instruction,target,stock):stock);
    }
}
