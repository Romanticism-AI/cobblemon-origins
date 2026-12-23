package origins.nativeproof.guardianmixins;

import origins.nativeproof.GuardianMultiHpBoundary;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.battles.dispatch.*;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** OFF candidate, carries exact original instruction set through stock invoke. */
@Mixin(value=InstructionSet.class,remap=false)
public abstract class GuardianMultiInstructionMixin implements GuardianMultiHpBoundary.InstructionMounted {
    @Redirect(method="execute",at=@At(value="INVOKE",
        target="Lcom/cobblemon/mod/common/battles/dispatch/InterpreterInstruction;invoke(Lcom/cobblemon/mod/common/api/battles/model/PokemonBattle;)V"),
        require=1,expect=1,allow=1,remap=false)
    private void origins$invoke(InterpreterInstruction instruction,PokemonBattle b){
        GuardianMultiHpBoundary.invoke((InstructionSet)(Object)this,instruction,b);
    }
}
