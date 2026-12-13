package origins;

import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.test.GameTest;
import net.minecraft.test.TestContext;

public class OriginsTests implements FabricGameTest {
    @GameTest(templateName = EMPTY_STRUCTURE)
    public void encounter(TestContext ctx) {
        var properties = new PokemonProperties();
        properties.setSpecies("pidgey");
        var entity = properties.createEntity(ctx.getWorld());
        if (!entity.getPokemon().isWild() || !entity.getPokemon().getSpecies().getName().equals("Pidgey"))
            throw new AssertionError("Unexpected wild species");
        ctx.complete();
    }
}
