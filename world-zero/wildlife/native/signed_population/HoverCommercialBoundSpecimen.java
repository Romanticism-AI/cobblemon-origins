package origins.population.signed;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;

/** Exact commercial successor durable B+fleet lease for the one stock Vanillite initial insertion; not proof of hover.
 * Cannot mint a native actor, capture or defeat entitlement. */
public final class HoverCommercialBoundSpecimen implements AutoCloseable{
    private final SignedPopulationRetainedOriginal held;
    private final UUID deployment,world;
    private final SignedPopulationSite site;
    private final String region;
    private HoverCommercialBoundSpecimen(SignedPopulationRetainedOriginal held,UUID deployment,UUID world,SignedPopulationSite site,String region){
        this.held=held;this.deployment=deployment;this.world=world;this.site=site;this.region=region;
    }
    public static HoverCommercialBoundSpecimen openReviewed(Path journal,UUID deployment,UUID world,String family,
            boolean requested,boolean independentlyAttested,boolean independentCommercialMapApproval,boolean independentSpeciesApproval,boolean independentSiteApproval,boolean independentStockHoverReview)throws IOException{
        SignedPopulationSite site=null;
        for(var candidate:SignedPopulationSite.values())if(candidate.hoverProposal()&&candidate.family.equals(family)&&SignedPopulationCommercialMap.localPin(candidate)!=null){
            if(site!=null)throw new IOException("ambiguous reviewed commercial site family");site=candidate;
        }
        if(site==null)throw new IOException("exact commercial successor site excluded");
        String region=SignedPopulationCommercialMap.localPin(site).split(" ",-1)[0];
        return new HoverCommercialBoundSpecimen(SignedPopulationRetainedOriginal.openReviewedCommercialHover(journal,deployment,world,site,
            requested,independentlyAttested,independentCommercialMapApproval,independentSpeciesApproval,independentSiteApproval,independentStockHoverReview),deployment,world,site,region);
    }
    public boolean matches(UUID deployment,UUID world,String family,UUID entity,UUID pokemon,String archive,String region,long savedTick){
        return this.deployment.equals(deployment)&&this.world.equals(world)&&site.family.equals(family)
            &&SignedPopulationCommercialMap.ARCHIVE.equals(archive)&&this.region.equals(region)&&held.commercialMap()
            &&held.matchesOriginal(entity,pokemon,savedTick);
    }
    @Override public void close()throws IOException{held.close();}
}
