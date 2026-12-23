package origins.nativeproof.guardianfixturemixins;
import origins.nativeproof.GuardianDuoMockContributionProbe;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.battles.dispatch.InstructionSet;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(value=InstructionSet.class,remap=false)
public abstract class MockDuoInstructionSetMixin implements GuardianDuoMockContributionProbe.SetMounted{
 @Inject(method="execute",at=@At("HEAD"),require=1,expect=1,allow=1,remap=false)
 private void origins$begin(PokemonBattle b,CallbackInfo ci){GuardianDuoMockContributionProbe.begin((InstructionSet)(Object)this,b);}
 @Inject(method="execute",at=@At("RETURN"),require=1,expect=1,allow=1,remap=false)
 private void origins$end(PokemonBattle b,CallbackInfo ci){GuardianDuoMockContributionProbe.end((InstructionSet)(Object)this,b);}
}
