package origins.population.signed;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;

/** Exact current-map durable B+fleet lease for the eight reviewed older sites.
 * Cannot mint a native actor, capture or defeat entitlement. */
public final class CurrentBoundSpecimen implements AutoCloseable{
    private final SignedPopulationRetainedOriginal held;
    private final UUID deployment,world;
    private final SignedPopulationSite site;
    private final String region;
    private CurrentBoundSpecimen(SignedPopulationRetainedOriginal held,UUID deployment,UUID world,SignedPopulationSite site,String region){
        this.held=held;this.deployment=deployment;this.world=world;this.site=site;this.region=region;
    }
    public static CurrentBoundSpecimen openReviewed(Path journal,UUID deployment,UUID world,String family,
            boolean requested,boolean independentlyAttested,boolean independentCurrentMapApproval,boolean independentSiteApproval)throws IOException{
        SignedPopulationSite site=null;
        for(var candidate:SignedPopulationSite.values())if(candidate.family.equals(family)&&SignedPopulationCurrentMap.localPin(candidate)!=null){
            if(site!=null)throw new IOException("ambiguous reviewed current site family");site=candidate;
        }
        if(site==null)throw new IOException("exact current site excluded");
        String region=SignedPopulationCurrentMap.localPin(site).split(" ",-1)[0];
        return new CurrentBoundSpecimen(SignedPopulationRetainedOriginal.openReviewedCurrentMap(journal,deployment,world,site,
            requested,independentlyAttested,independentCurrentMapApproval,independentSiteApproval),deployment,world,site,region);
    }
    public boolean matches(UUID deployment,UUID world,String family,UUID entity,UUID pokemon,String archive,String region,long savedTick){
        return this.deployment.equals(deployment)&&this.world.equals(world)&&site.family.equals(family)
            &&SignedPopulationCurrentMap.ARCHIVE.equals(archive)&&this.region.equals(region)&&held.currentMap()
            &&held.matchesOriginal(entity,pokemon,savedTick);
    }
    @Override public void close()throws IOException{held.close();}
}
