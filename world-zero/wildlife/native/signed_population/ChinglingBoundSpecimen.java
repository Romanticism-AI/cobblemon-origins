package origins.population.signed;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;

/** Narrow opaque off-thread F010 B+fleet lease; cannot grant a native cue or actor. */
public final class ChinglingBoundSpecimen implements AutoCloseable {
    private final SignedPopulationRetainedOriginal held;
    private final UUID deployment,world;
    private ChinglingBoundSpecimen(SignedPopulationRetainedOriginal held,UUID deployment,UUID world){
        this.held=held;this.deployment=deployment;this.world=world;
    }
    public static ChinglingBoundSpecimen openReviewed(Path journal,UUID deployment,UUID world,
            boolean requested,boolean independentlyAttested,boolean independentChinglingApproval)throws IOException{
        return new ChinglingBoundSpecimen(SignedPopulationRetainedOriginal.openReviewedChingling(journal,deployment,world,
            SignedPopulationSite.FROSTPINE_CHINGLING_F010,requested,independentlyAttested,independentChinglingApproval),deployment,world);
    }
    public static ChinglingBoundSpecimen openReviewedFinal(Path journal,UUID deployment,UUID world,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval,boolean independentSiteApproval)throws IOException{
        return new ChinglingBoundSpecimen(SignedPopulationRetainedOriginal.openReviewedFinalMap(journal,deployment,world,
            SignedPopulationSite.FROSTPINE_CHINGLING_F010,requested,independentlyAttested,independentMapApproval,independentSiteApproval),deployment,world);
    }
    public static ChinglingBoundSpecimen openReviewedCurrent(Path journal,UUID deployment,UUID world,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval,boolean independentSiteApproval)throws IOException{
        return new ChinglingBoundSpecimen(SignedPopulationRetainedOriginal.openReviewedCurrentMap(journal,deployment,world,
            SignedPopulationSite.FROSTPINE_CHINGLING_F010,requested,independentlyAttested,independentMapApproval,independentSiteApproval),deployment,world);
    }
    public static ChinglingBoundSpecimen openReviewedCommercial(Path journal,UUID deployment,UUID world,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval,boolean independentSiteApproval)throws IOException{
        return new ChinglingBoundSpecimen(SignedPopulationRetainedOriginal.openReviewedCommercialMap(journal,deployment,world,
            SignedPopulationSite.FROSTPINE_CHINGLING_F010,requested,independentlyAttested,independentMapApproval,independentSiteApproval),deployment,world);
    }
    public boolean commercialMap(){return held.commercialMap();}
    public boolean currentMap(){return held.currentMap();}
    public boolean finalMap(){return held.finalMap();}
    public boolean matches(UUID deployment,UUID world,UUID entity,UUID pokemon,String archive,String region,long savedTick){
        var s=SignedPopulationSite.FROSTPINE_CHINGLING_F010;
        return this.deployment.equals(deployment)&&this.world.equals(world)&&(held.commercialMap()?SignedPopulationCommercialMap.ARCHIVE:held.currentMap()?SignedPopulationCurrentMap.ARCHIVE:held.finalMap()?SignedPopulationFinalMap.ARCHIVE:s.archive).equals(archive)
            &&(held.commercialMap()?SignedPopulationCommercialMap.localPin(s).split(" ",-1)[0]:held.currentMap()?SignedPopulationCurrentMap.localPin(s).split(" ",-1)[0]:s.region).equals(region)
            &&held.matchesOriginal(entity,pokemon,savedTick);
    }
    @Override public void close()throws IOException{held.close();}
}
