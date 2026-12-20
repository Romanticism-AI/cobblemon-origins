package origins.nativeproof;

import com.cobblemon.mod.common.pokemon.Pokemon;
import java.util.ArrayList;
import java.util.List;

/**
 * Read-only shape comparison for an exact existing pre-battle Pokémon.
 * A MATCH is neither an authorization nor identity/ownership/battle evidence.
 * Profile checks require a neutral pre-battle specimen, not a live damage snapshot.
 * Nothing calls this candidate, creates a specimen, edits moves or starts a battle.
 */
final class GuardianLoadoutObservation {
    record MoveRead(String id,int pp,int maxPp) {}
    record Readiness(int currentHp,int maximumHp,boolean hasPersistentStatus,boolean hasHeldItem) {}
    enum Result { MATCH, NO_PROPOSAL, ENTITY_STATE_MISMATCH, MOVE_SHAPE_MISMATCH, UNAVAILABLE }

    static Result inspect(String dungeon,Pokemon sample) {
        if (dungeon==null) return Result.NO_PROPOSAL;
        var expected=GuardianLoadoutSpec.target(dungeon);
        if(expected==null) return Result.NO_PROPOSAL;
        if(sample==null) return Result.UNAVAILABLE;
        try {
            var species=sample.getSpecies();
            var slots=new ArrayList<MoveRead>();
            for(var move:sample.getMoveSet().getMovesWithNulls()) {
                slots.add(move==null?null:new MoveRead(move.getName(),move.getCurrentPp(),move.getMaxPp()));
            }
            return compare(expected,species.getResourceIdentifier().toString(),sample.getForm()==species.getStandardForm(),
                           sample.getLevel(),
                           new Readiness(sample.getCurrentHealth(),sample.getMaxHealth(),sample.getStatus()!=null,
                                         !sample.heldItem().method_7960()),
                           slots);
        } catch (RuntimeException | LinkageError unsupported) {
            return Result.UNAVAILABLE;
        }
    }

    static Result compare(GuardianLoadoutSpec.Target expected,String species,boolean standardForm,
                          int level,Readiness ready,List<MoveRead> slots) {
        if(expected==null) return Result.NO_PROPOSAL;
        if(!standardForm || !expected.species().equals(species) || expected.nativeLevel()!=level
                || ready==null || ready.maximumHp()<=0 || ready.currentHp()!=ready.maximumHp()
                || ready.hasPersistentStatus() || ready.hasHeldItem())
            return Result.ENTITY_STATE_MISMATCH;
        if(slots==null || slots.size()!=4) return Result.MOVE_SHAPE_MISMATCH;
        for(int i=0;i<4;i++) {
            var observed=slots.get(i);
            if(i>=expected.moves().size()) {
                if(observed!=null) return Result.MOVE_SHAPE_MISMATCH;
            } else {
                var move=expected.moves().get(i);
                if(observed==null || !move.id().equals(observed.id()) || observed.maxPp()!=move.pp() || observed.pp()!=move.pp())
                    return Result.MOVE_SHAPE_MISMATCH;
            }
        }
        return Result.MATCH;
    }

    private GuardianLoadoutObservation() {}
}
