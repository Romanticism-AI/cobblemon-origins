package origins.preflight;

import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.battles.BattleFormat;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.battles.BattleSide;
import com.cobblemon.mod.common.battles.actor.PlayerBattleActor;
import com.cobblemon.mod.common.battles.actor.PokemonBattleActor;
import com.cobblemon.mod.common.battles.ai.RandomBattleAI;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import net.minecraft.class_3222;
import java.util.List;
import java.util.Set;
import java.util.UUID;

/** Compile-only ABI preflight; no entrypoint, registration, or battle start. */
final class NativeMultiTopology {
    record Expected(UUID first, UUID firstPokemon, UUID second, UUID secondPokemon,
                    UUID guardianEntity, UUID guardianPokemon, UUID escortEntity, UUID escortPokemon) {
        Expected {
            Set.of(first,firstPokemon,second,secondPokemon,guardianEntity,guardianPokemon,escortEntity,escortPokemon);
        }
    }
    record Layout(BattleFormat format, BattleSide adventurers, BattleSide wild) {}

    private static void require(boolean ok) {
        if (!ok) throw new IllegalArgumentException("invalid compile-only native roster");
    }
    private static Pokemon party(class_3222 player, UUID owner, UUID selected) {
        require(owner.equals(player.method_5667())
                && BattleRegistry.getBattleByParticipatingPlayer(player)==null);
        for (var pokemon:Cobblemon.INSTANCE.getStorage().getParty(player)) {
            if (selected.equals(pokemon.getUuid())) {
                require(owner.equals(pokemon.getOwnerUUID()) && pokemon.getCurrentHealth()>0);
                return pokemon;
            }
        }
        throw new IllegalArgumentException("selected Pokémon is not in the actual party");
    }
    private static PokemonBattleActor wild(PokemonEntity entity, UUID entityId, UUID pokemonId) {
        var pokemon=entity.getPokemon();
        require(entityId.equals(entity.method_5667()) && pokemonId.equals(pokemon.getUuid())
                && pokemon.getEntity()==entity && entity.method_5805() && entity.getBattleId()==null
                && entity.isUncatchable() && !entity.isBattleClone() && pokemon.getCurrentHealth()>0
                && pokemon.getOwnerUUID()==null && pokemon.getOriginalTrainerType()==OriginalTrainerType.NONE);
        return new PokemonBattleActor(pokemonId,new BattlePokemon(pokemon,pokemon,List.of(),List.of()),
                                      16.0f,new RandomBattleAI());
    }

    /** Pre-existing native objects only. No caller in runtime, no BattleRegistry.startBattle. */
    static Layout shape(Expected ids,class_3222 first,class_3222 second,PokemonEntity guardian,PokemonEntity escort) {
        var firstActor=new PlayerBattleActor(ids.first(),
            List.of(BattlePokemon.Companion.playerOwned(party(first,ids.first(),ids.firstPokemon()))));
        var secondActor=new PlayerBattleActor(ids.second(),
            List.of(BattlePokemon.Companion.playerOwned(party(second,ids.second(),ids.secondPokemon()))));
        var guard=wild(guardian,ids.guardianEntity(),ids.guardianPokemon());
        var guardEscort=wild(escort,ids.escortEntity(),ids.escortPokemon());
        var format=BattleFormat.Companion.getGEN_9_MULTI();
        require("multi".equals(format.getBattleType().getName())
                && format.getBattleType().getActorsPerSide()==2 && format.getBattleType().getSlotsPerActor()==1);
        return new Layout(format,new BattleSide(firstActor,secondActor),new BattleSide(guard,guardEscort));
    }
}
