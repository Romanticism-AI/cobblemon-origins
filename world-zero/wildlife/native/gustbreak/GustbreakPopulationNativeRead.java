package origins.gustbreak;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import net.minecraft.class_3218;

/** Native types only; never proves correlation or authorizes a population request. */
final class GustbreakPopulationNativeRead {
    private GustbreakPopulationNativeRead() {}
    static GustbreakPopulation.Original readInserted(class_3218 exactWorld,
            GustbreakPopulation.Habitat habitat,PokemonEntity specimen) {
        if(exactWorld==null||habitat==null||specimen==null)return null;
        try {
            var server=exactWorld.method_8503();
            if(!server.method_18854()||!server.method_3828()||!server.method_3860()
                    ||exactWorld!=server.method_30002()||specimen.method_37908()!=exactWorld
                    ||!exactWorld.method_8398().method_12123(habitat.x>>4,habitat.z>>4)
                    ||exactWorld.method_14190(specimen.method_5667())!=specimen)return null;
            var mon=specimen.getPokemon();
            if(mon==null)return null;
            var species=mon.getSpecies();
            boolean landed=Math.abs(specimen.method_23317()-(habitat.x+.5))<=.125
                    &&Math.abs(specimen.method_23318()-habitat.y)<=.125
                    &&Math.abs(specimen.method_23321()-(habitat.z+.5))<=.125;
            return new GustbreakPopulation.Original(specimen.method_5667(),mon.getUuid(),
                    species.getResourceIdentifier().toString(),mon.getLevel(),
                    mon.getForm()==species.getStandardForm(),specimen.method_5805()&&mon.getCurrentHealth()>0,
                    mon.getOwnerUUID()==null,mon.getOriginalTrainer()==null
                    &&mon.getOriginalTrainerType()==OriginalTrainerType.NONE,
                    specimen.getBattleId()==null&&!specimen.isBattling(),landed);
        } catch(RuntimeException|LinkageError refused){return null;}
    }
}
