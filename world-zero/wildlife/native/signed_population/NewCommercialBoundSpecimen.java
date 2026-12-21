package origins.population.signed;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;

/** Exact commercial successor durable B+fleet lease for the three separately reviewed grounded species proposals.
 * Cannot mint a native actor, capture or defeat entitlement. */
public final class NewCommercialBoundSpecimen implements AutoCloseable{
    private final SignedPopulationRetainedOriginal held;
    private final UUID deployment,world;
    private final SignedPopulationSite site;
    private final String region;
    private NewCommercialBoundSpecimen(SignedPopulationRetainedOriginal held,UUID deployment,UUID world,SignedPopulationSite site,String region){
        this.held=held;this.deployment=deployment;this.world=world;this.site=site;this.region=region;
    }
    public static NewCommercialBoundSpecimen openReviewed(Path journal,UUID deployment,UUID world,String family,
            boolean requested,boolean independentlyAttested,boolean independentCommercialMapApproval,boolean independentSpeciesApproval,boolean independentSiteApproval)throws IOException{
        SignedPopulationSite site=null;
        for(var candidate:SignedPopulationSite.values())if(candidate.newCommercialProposal()&&candidate.family.equals(family)&&SignedPopulationCommercialMap.localPin(candidate)!=null){
            if(site!=null)throw new IOException("ambiguous reviewed commercial site family");site=candidate;
        }
        if(site==null)throw new IOException("exact commercial successor site excluded");
        String region=SignedPopulationCommercialMap.localPin(site).split(" ",-1)[0];
        return new NewCommercialBoundSpecimen(SignedPopulationRetainedOriginal.openReviewedNewCommercialProposal(journal,deployment,world,site,
            requested,independentlyAttested,independentCommercialMapApproval,independentSpeciesApproval,independentSiteApproval),deployment,world,site,region);
    }
    public boolean matches(UUID deployment,UUID world,String family,UUID entity,UUID pokemon,String archive,String region,long savedTick){
        return this.deployment.equals(deployment)&&this.world.equals(world)&&site.family.equals(family)
            &&SignedPopulationCommercialMap.ARCHIVE.equals(archive)&&this.region.equals(region)&&held.commercialMap()
            &&held.matchesOriginal(entity,pokemon,savedTick);
    }
    @Override public void close()throws IOException{held.close();}
}
