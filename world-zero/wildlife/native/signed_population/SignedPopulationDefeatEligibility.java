package origins.population.signed;

import java.nio.file.Path;
import java.util.UUID;

/** Deny-only join at the real defeat observer boundary. Not reservation, battle or reward authority. */
public final class SignedPopulationDefeatEligibility {
    public record Scope(UUID deployment,UUID world,Path canonicalIdentityFence){}
    private SignedPopulationDefeatEligibility(){}
    public static boolean bothNativeAliasesAbsent(SignedPopulationCaptureExclusion held,Scope scoped,
            UUID exactEntity,UUID originalPokemon){
        return held!=null&&scoped!=null
            &&held.omits(scoped.deployment(),scoped.world(),scoped.canonicalIdentityFence(),exactEntity)
            &&held.omits(scoped.deployment(),scoped.world(),scoped.canonicalIdentityFence(),originalPokemon);
    }
}
