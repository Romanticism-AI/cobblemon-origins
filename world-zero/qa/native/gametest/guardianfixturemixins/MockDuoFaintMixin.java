package origins.nativeproof.guardianfixturemixins;
import origins.nativeproof.GuardianDuoMockContributionProbe;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.battles.interpreter.instructions.FaintInstruction;
import com.cobblemon.mod.common.pokemon.Pokemon;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(value=FaintInstruction.class,remap=false)
public abstract class MockDuoFaintMixin implements GuardianDuoMockContributionProbe.FaintMounted{
 @Inject(method="invoke",at=@At("HEAD"),require=1,expect=1,allow=1,remap=false)
 private void origins$schedule(PokemonBattle b,CallbackInfo ci){GuardianDuoMockContributionProbe.schedule((FaintInstruction)(Object)this,b);}
 @Redirect(method="invoke$lambda$0",at=@At(value="INVOKE",target="Lcom/cobblemon/mod/common/pokemon/Pokemon;setCurrentHealth(I)V"),require=1,expect=1,allow=1,remap=false)
 private static void origins$observe(Pokemon actual,int value,FaintInstruction instruction,PokemonBattle b){GuardianDuoMockContributionProbe.stockSetter(actual,value,instruction,b);}
}
