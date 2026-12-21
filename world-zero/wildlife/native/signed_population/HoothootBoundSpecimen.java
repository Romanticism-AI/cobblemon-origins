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
    public boolean matches(UUID deployment,UUID world,UUID entity,UUID pokemon,String archive,String region,long savedTick){
        var s=SignedPopulationSite.HANGINGWATER_HOOTHOOT_F013;
        return this.deployment.equals(deployment)&&this.world.equals(world)&&s.archive.equals(archive)&&s.region.equals(region)
            &&held.matchesOriginal(entity,pokemon,savedTick);
    }
    @Override public void close()throws IOException{held.close();}
}
