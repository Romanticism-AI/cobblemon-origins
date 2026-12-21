package origins.population.signed;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;

/** Narrow opaque off-thread F004 B+fleet lease; cannot grant a native alert, path or actor. */
public final class PidgeyBoundSpecimen implements AutoCloseable {
    private final SignedPopulationRetainedOriginal held;
    private final UUID deployment,world;
    private PidgeyBoundSpecimen(SignedPopulationRetainedOriginal held,UUID deployment,UUID world){
        this.held=held;this.deployment=deployment;this.world=world;
    }
    public static PidgeyBoundSpecimen openReviewed(Path journal,UUID deployment,UUID world,
            boolean requested,boolean independentlyAttested,boolean independentPidgeyApproval)throws IOException{
        return new PidgeyBoundSpecimen(SignedPopulationRetainedOriginal.openReviewedPidgey(journal,deployment,world,
            SignedPopulationSite.LEEGRASS_PIDGEY_F004,requested,independentlyAttested,independentPidgeyApproval),deployment,world);
    }
    public boolean matches(UUID deployment,UUID world,UUID entity,UUID pokemon,String archive,String region,long savedTick){
        var s=SignedPopulationSite.LEEGRASS_PIDGEY_F004;
        return this.deployment.equals(deployment)&&this.world.equals(world)&&s.archive.equals(archive)&&s.region.equals(region)
            &&held.matchesOriginal(entity,pokemon,savedTick);
    }
    @Override public void close()throws IOException{held.close();}
}
