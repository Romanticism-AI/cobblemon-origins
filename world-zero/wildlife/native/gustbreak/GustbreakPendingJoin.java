package origins.gustbreak;

import java.util.UUID;

/** Pure predicate — the native adapter accepts only its private positive-add envelope. */
final class GustbreakPendingJoin {
    private GustbreakPendingJoin(){}
    record Witness(UUID retainedWorld,GustbreakPopulation.Habitat habitat,long insertionTick,Object server,
                   Object world,Object entity,Object pokemon,UUID entityId,UUID pokemonId) {
        @Override public String toString(){return "[Gustbreak retained positive add, same JVM only]";}
    }
    static boolean matches(GustbreakPopulationJournal.PendingIdentity pending,Witness w,Object server,Object world,
                           Object entity,Object pokemon,GustbreakManagedJoin.NativeFrame sample){
        return pending!=null&&w!=null&&server!=null&&world!=null&&entity!=null&&pokemon!=null
            &&server==w.server&&world==w.world&&entity==w.entity&&pokemon==w.pokemon
            &&pending.world()!=null&&pending.world().equals(w.retainedWorld)
            &&pending.habitat()!=null&&pending.habitat()==w.habitat&&pending.savedTick()==w.insertionTick
            &&GustbreakManagedJoin.sameLoadedIdentity(pending.world(),pending.habitat(),pending.savedTick(),
                w.entityId,w.pokemonId,sample);
    }
}
