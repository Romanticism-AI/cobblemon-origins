package origins.population.signed;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;

/** Narrow opaque off-thread F013 B+fleet lease; cannot grant a native cue or actor. */
public final class HoothootBoundSpecimen implements AutoCloseable {
    private final SignedPopulationRetainedOriginal held;
    private final UUID deployment,world;
    private HoothootBoundSpecimen(SignedPopulationRetainedOriginal held,UUID deployment,UUID world){
        this.held=held;this.deployment=deployment;this.world=world;
    }
    public static HoothootBoundSpecimen openReviewed(Path journal,UUID deployment,UUID world,
            boolean requested,boolean independentlyAttested,boolean independentHoothootApproval)throws IOException{
        return new HoothootBoundSpecimen(SignedPopulationRetainedOriginal.openReviewedHoothoot(journal,deployment,world,
            SignedPopulationSite.HANGINGWATER_HOOTHOOT_F013,requested,independentlyAttested,independentHoothootApproval),deployment,world);
    }
    public static HoothootBoundSpecimen openReviewedCurrent(Path journal,UUID deployment,UUID world,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval,boolean independentSiteApproval)throws IOException{
        return new HoothootBoundSpecimen(SignedPopulationRetainedOriginal.openReviewedCurrentMap(journal,deployment,world,
            SignedPopulationSite.HANGINGWATER_HOOTHOOT_F013,requested,independentlyAttested,independentMapApproval,independentSiteApproval),deployment,world);
    }
    public static HoothootBoundSpecimen openReviewedCommercial(Path journal,UUID deployment,UUID world,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval,boolean independentSiteApproval)throws IOException{
        return new HoothootBoundSpecimen(SignedPopulationRetainedOriginal.openReviewedCommercialMap(journal,deployment,world,
            SignedPopulationSite.HANGINGWATER_HOOTHOOT_F013,requested,independentlyAttested,independentMapApproval,independentSiteApproval),deployment,world);
    }
    public boolean commercialMap(){return held.commercialMap();}
    public boolean currentMap(){return held.currentMap();}
    public boolean matches(UUID deployment,UUID world,UUID entity,UUID pokemon,String archive,String region,long savedTick){
        var s=SignedPopulationSite.HANGINGWATER_HOOTHOOT_F013;
        return this.deployment.equals(deployment)&&this.world.equals(world)&&(held.commercialMap()?SignedPopulationCommercialMap.ARCHIVE:held.currentMap()?SignedPopulationCurrentMap.ARCHIVE:s.archive).equals(archive)
            &&(held.commercialMap()?SignedPopulationCommercialMap.localPin(s).split(" ",-1)[0]:held.currentMap()?SignedPopulationCurrentMap.localPin(s).split(" ",-1)[0]:s.region).equals(region)
            &&held.matchesOriginal(entity,pokemon,savedTick);
    }
    @Override public void close()throws IOException{held.close();}
}
