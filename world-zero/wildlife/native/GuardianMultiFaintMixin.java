package origins.nativeproof.guardianmixins;
import origins.nativeproof.GuardianMultiHpBoundary;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.battles.interpreter.instructions.FaintInstruction;
import kotlin.jvm.functions.Function0;
import java.util.concurrent.CompletableFuture;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
/** Observe the native first lethal HP write; leave stock future untouched. */
@Mixin(value=FaintInstruction.class,remap=false)
public abstract class GuardianMultiFaintMixin implements GuardianMultiHpBoundary.FaintMounted{
 @Redirect(method="invoke",at=@At(value="INVOKE",target="Lcom/cobblemon/mod/common/api/battles/model/PokemonBattle;dispatchFuture(Lkotlin/jvm/functions/Function0;)V"),require=1,expect=1,allow=1,remap=false)
 private void origins$faint(PokemonBattle b,Function0<? extends CompletableFuture<?>> stock){
  b.dispatchFuture(GuardianMultiHpBoundary.faint(b,(FaintInstruction)(Object)this,stock));
 }
}
