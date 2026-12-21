package origins.population.signed;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;

/** Same B+fleet lock for all four sites. This is not proof of a live entity,
 * authenticated actor, save generation, encounter authority or item delivery. */
final class SignedPopulationRetainedOriginal implements AutoCloseable {
    private final SignedPopulationJournal site;
    private final SignedPopulationIdentityFence fleet;
    private final SignedPopulationJournal.Key key;
    private final SignedPopulationIdentityFence.Scope fence;
    private final SignedPopulationJournal.Original exact;
    private final Thread worker=Thread.currentThread();
    private volatile boolean closed;
    private SignedPopulationRetainedOriginal(SignedPopulationJournal site,SignedPopulationIdentityFence fleet,
            SignedPopulationJournal.Key key,SignedPopulationIdentityFence.Scope fence,SignedPopulationJournal.Original exact){
        this.site=site;this.fleet=fleet;this.key=key;this.fence=fence;this.exact=exact;
    }
    static SignedPopulationRetainedOriginal openPrivate(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested)throws IOException{
        return open(path,deployment,world,siteType,requested,independentlyAttested,false,false);
    }
    static SignedPopulationRetainedOriginal openReviewedProposal(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean independentSpeciesAndSiteApproval)throws IOException{
        if(siteType==null||!siteType.proposalOnly()||siteType.weedleProposal()||siteType.cleffaProposal()||siteType.chinglingProposal()||siteType.hoothootProposal()||siteType.pidgeyProposal()||siteType.rattataProposal()||!independentSpeciesAndSiteApproval)
            throw new IOException("exact independent proposed site review required");
        return open(path,deployment,world,siteType,requested,independentlyAttested,true,false);
    }
    static SignedPopulationRetainedOriginal openReviewedWeedle(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean independentWeedleApproval)throws IOException{
        if(siteType==null||!siteType.weedleProposal()||!independentWeedleApproval)
            throw new IOException("exact separate Weedle site review required");
        return open(path,deployment,world,siteType,requested,independentlyAttested,true,false);
    }
    static SignedPopulationRetainedOriginal openReviewedCleffa(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean independentCleffaApproval)throws IOException{
        if(siteType==null||!siteType.cleffaProposal()||!independentCleffaApproval)
            throw new IOException("exact separate Cleffa site review required");
        return open(path,deployment,world,siteType,requested,independentlyAttested,true,false);
    }
    static SignedPopulationRetainedOriginal openReviewedChingling(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean independentChinglingApproval)throws IOException{
        if(siteType==null||!siteType.chinglingProposal()||!independentChinglingApproval)
            throw new IOException("exact separate Chingling site review required");
        return open(path,deployment,world,siteType,requested,independentlyAttested,true,false);
    }
    static SignedPopulationRetainedOriginal openReviewedHoothoot(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean independentHoothootApproval)throws IOException{
        if(siteType==null||!siteType.hoothootProposal()||!independentHoothootApproval)
            throw new IOException("exact separate Hoothoot site review required");
        return open(path,deployment,world,siteType,requested,independentlyAttested,true,false);
    }
    static SignedPopulationRetainedOriginal openReviewedPidgey(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean independentPidgeyApproval)throws IOException{
        if(siteType==null||!siteType.pidgeyProposal()||!independentPidgeyApproval)
            throw new IOException("exact separate Pidgey combined site review required");
        return open(path,deployment,world,siteType,requested,independentlyAttested,true,false);
    }
    static SignedPopulationRetainedOriginal openReviewedRattata(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean independentRattataApproval)throws IOException{
        if(siteType==null||!siteType.rattataProposal()||!independentRattataApproval)
            throw new IOException("exact separate Rattata combined site review required");
        return open(path,deployment,world,siteType,requested,independentlyAttested,true,false);
    }
    static SignedPopulationRetainedOriginal openReviewedLaterMap(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval)throws IOException{
        if(!independentMapApproval||SignedPopulationLateMap.localPin(siteType)==null)
            throw new IOException("exact independent composed map review required");
        return open(path,deployment,world,siteType,requested,independentlyAttested,false,true);
    }
    static SignedPopulationRetainedOriginal openReviewedFinalMap(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean independentFinalMapApproval,boolean independentSiteApproval)throws IOException{
        if(!independentFinalMapApproval||!independentSiteApproval||SignedPopulationFinalMap.localPin(siteType)==null)
            throw new IOException("exact final map and independent site review required");
        return open(path,deployment,world,siteType,requested,independentlyAttested,siteType.proposalOnly(),false,true);
    }
    static SignedPopulationRetainedOriginal openReviewedCurrentMap(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean independentCurrentMapApproval,boolean independentSiteApproval)throws IOException{
        if(!independentCurrentMapApproval||!independentSiteApproval||SignedPopulationCurrentMap.localPin(siteType)==null)
            throw new IOException("exact current map and independent site review required");
        return open(path,deployment,world,siteType,requested,independentlyAttested,siteType.proposalOnly(),false,false,true);
    }
    static SignedPopulationRetainedOriginal openReviewedCommercialMap(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval,boolean independentSiteApproval)throws IOException{
        if(!independentMapApproval||!independentSiteApproval||SignedPopulationCommercialMap.localPin(siteType)==null||siteType.newCommercialProposal()||siteType.hoverProposal())
            throw new IOException("exact commercial successor and independent site review required");
        return open(path,deployment,world,siteType,requested,independentlyAttested,siteType.proposalOnly(),false,false,false,true);
    }
    static SignedPopulationRetainedOriginal openReviewedNewCommercialProposal(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval,boolean independentSpeciesApproval,boolean independentSiteApproval)throws IOException{
        if(!independentMapApproval||!independentSpeciesApproval||!independentSiteApproval||siteType==null||!siteType.newCommercialProposal()
            ||SignedPopulationCommercialMap.localPin(siteType)==null)throw new IOException("independent commercial map, new species and site review required");
        return open(path,deployment,world,siteType,requested,independentlyAttested,true,false,false,false,true);
    }
    static SignedPopulationRetainedOriginal openReviewedCommercialHover(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval,boolean independentSpeciesApproval,boolean independentSiteApproval,boolean independentStockHoverReview)throws IOException{
        if(!independentMapApproval||!independentSpeciesApproval||!independentSiteApproval||!independentStockHoverReview
            ||siteType==null||!siteType.hoverProposal()||SignedPopulationCommercialMap.localPin(siteType)==null)
            throw new IOException("independent commercial map, Vanillite, site and stock hover review required");
        return open(path,deployment,world,siteType,requested,independentlyAttested,true,false,false,false,true);
    }
    private static SignedPopulationRetainedOriginal open(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean allowProposal,boolean laterMap)throws IOException{
        return open(path,deployment,world,siteType,requested,independentlyAttested,allowProposal,laterMap,false);
    }
    private static SignedPopulationRetainedOriginal open(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean allowProposal,boolean laterMap,boolean finalMap)throws IOException{
        return open(path,deployment,world,siteType,requested,independentlyAttested,allowProposal,laterMap,finalMap,false);
    }
    private static SignedPopulationRetainedOriginal open(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean allowProposal,boolean laterMap,boolean finalMap,boolean currentMap)throws IOException{
        return open(path,deployment,world,siteType,requested,independentlyAttested,allowProposal,laterMap,finalMap,currentMap,false);
    }
    private static SignedPopulationRetainedOriginal open(Path path,UUID deployment,UUID world,SignedPopulationSite siteType,
            boolean requested,boolean independentlyAttested,boolean allowProposal,boolean laterMap,boolean finalMap,boolean currentMap,boolean commercialMap)throws IOException{
        var key=new SignedPopulationJournal.Key(deployment,world,siteType,laterMap,finalMap,currentMap,commercialMap);
        if(!requested||!independentlyAttested||!key.valid()||key.site().proposalOnly()!=allowProposal)throw new IOException("exact retained site review required");
        SignedPopulationJournal j=null;
        SignedPopulationIdentityFence f=null;
        boolean keep=false;
        try{
            j=SignedPopulationJournal.open(path,key,true);
            var scope=SignedPopulationIdentityFence.scope(path,key);
            f=SignedPopulationIdentityFence.open(scope);
            var original=j.original();
            if(j.phase()!=SignedPopulationJournal.Phase.BOUND||original==null||!f.matches(siteType,original))
                throw new IOException("site has no durable B plus exact fleet original");
            j.validateRetained();f.stable();
            var retained=new SignedPopulationRetainedOriginal(j,f,key,scope,original);
            keep=true;
            return retained;
        }finally{
            if(!keep)try{if(f!=null)f.close();}finally{if(j!=null)j.close();}
        }
    }
    boolean matchesScope(UUID deployment,UUID world,SignedPopulationSite site,Path exactFence,long savedTick){
        return !closed&&key.deployment().equals(deployment)&&key.retainedWorld().equals(world)
            &&site==key.site()&&fence.canonicalFile().equals(exactFence)&&savedTick>=exact.savedTick();
    }
    boolean matchesOriginal(UUID entity,UUID pokemon,long savedTick){
        return !closed&&exact.entity().equals(entity)&&exact.pokemon().equals(pokemon)&&savedTick>=exact.savedTick();
    }
    boolean commercialMap(){return key.commercialMap();}
    boolean currentMap(){return key.currentMap();}
    boolean finalMap(){return key.finalMap();}
    boolean laterMap(){return key.laterMap();}
    SignedPopulationSite site(){return key.site();}
    UUID entityLookup(){return exact.entity();}
    long boundSavedTick(){return exact.savedTick();}
    @Override public void close()throws IOException{
        if(worker!=Thread.currentThread())throw new IOException("close retained population lock on its worker");
        closed=true;
        try{fleet.close();}finally{site.close();}
    }
}
