package origins.gustbreak;

import java.util.UUID;

/** Pure read-only join. Evidence attests only the durable and currently loaded population identity. */
final class GustbreakManagedJoin {
    private GustbreakManagedJoin(){}
    record NativeFrame(UUID world,GustbreakPopulation.Habitat habitat,long worldTick,UUID entity,UUID pokemon,
                       String species,int level,boolean registeredOriginal,boolean exactLoadedBed,
                       boolean live,boolean unownedUnstored,boolean nativeTrainerNone,boolean battleFree,
                       boolean withinTerritory) {}
    static boolean matches(GustbreakPopulationJournal.BoundIdentity row,NativeFrame live){
        return row!=null&&sameLoadedIdentity(row.world(),row.habitat(),row.boundTick(),row.entity(),row.pokemon(),live);
    }
    static boolean sameLoadedIdentity(UUID world,GustbreakPopulation.Habitat h,long issued,UUID entity,UUID pokemon,
                                      NativeFrame live){
        return live!=null&&world!=null&&world.equals(live.world)&&h!=null&&h==live.habitat
            &&issued>=0&&live.worldTick>=issued&&entity!=null&&entity.equals(live.entity)
            &&pokemon!=null&&pokemon.equals(live.pokemon)&&h.species.equals(live.species)&&h.level==live.level
            &&live.registeredOriginal&&live.exactLoadedBed&&live.live&&live.unownedUnstored
            &&live.nativeTrainerNone&&live.battleFree&&live.withinTerritory;
    }
}
