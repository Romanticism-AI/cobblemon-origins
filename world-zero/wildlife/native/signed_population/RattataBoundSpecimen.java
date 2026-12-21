package origins.population.signed;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;

/** Narrow opaque off-thread F006 B+fleet lease; cannot grant a native escape, path or actor. */
public final class RattataBoundSpecimen implements AutoCloseable {
    private final SignedPopulationRetainedOriginal held;
    private final UUID deployment,world;
    private RattataBoundSpecimen(SignedPopulationRetainedOriginal held,UUID deployment,UUID world){
        this.held=held;this.deployment=deployment;this.world=world;
    }
    public static RattataBoundSpecimen openReviewed(Path journal,UUID deployment,UUID world,
            boolean requested,boolean independentlyAttested,boolean independentRattataApproval)throws IOException{
        return new RattataBoundSpecimen(SignedPopulationRetainedOriginal.openReviewedRattata(journal,deployment,world,
            SignedPopulationSite.SPLITWEIR_RATTATA_F006,requested,independentlyAttested,independentRattataApproval),deployment,world);
    }
    public boolean matches(UUID deployment,UUID world,UUID entity,UUID pokemon,String archive,String region,long savedTick){
        var s=SignedPopulationSite.SPLITWEIR_RATTATA_F006;
        return this.deployment.equals(deployment)&&this.world.equals(world)&&s.archive.equals(archive)&&s.region.equals(region)
            &&held.matchesOriginal(entity,pokemon,savedTick);
    }
    @Override public void close()throws IOException{held.close();}
}
