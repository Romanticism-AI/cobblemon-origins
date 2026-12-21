package origins.population.signed;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;

/** Off-thread retained Rushwater B and matching shared identity; no encounter or effect authority by itself. */
public final class RushwaterBoundOriginal implements AutoCloseable {
    private final SignedPopulationJournal site;
    private final SignedPopulationIdentityFence fleet;
    private final SignedPopulationJournal.Key key;
    private final SignedPopulationJournal.Original exact;
    private final Thread owner=Thread.currentThread();
    private volatile boolean closed;
    private RushwaterBoundOriginal(SignedPopulationJournal j,SignedPopulationIdentityFence f,
               SignedPopulationJournal.Key k,SignedPopulationJournal.Original x){
        site=j;fleet=f;key=k;exact=x;
    }
    public static RushwaterBoundOriginal openPrivate(Path path,UUID deployment,UUID world,
                 boolean requested,boolean independentlyAttested)throws IOException{
        return open(path,deployment,world,requested,independentlyAttested,false,false);
    }
    public static RushwaterBoundOriginal openReviewedCurrentMap(Path path,UUID deployment,UUID world,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval,boolean independentSiteApproval)throws IOException{
        if(!independentMapApproval||!independentSiteApproval)throw new IOException("exact independent current map/site review required");
        return open(path,deployment,world,requested,independentlyAttested,true,false);
    }
    public static RushwaterBoundOriginal openReviewedCommercialMap(Path path,UUID deployment,UUID world,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval,boolean independentSiteApproval)throws IOException{
        if(!independentMapApproval||!independentSiteApproval)throw new IOException("exact independent commercial map/site review required");
        return open(path,deployment,world,requested,independentlyAttested,false,true);
    }
    private static RushwaterBoundOriginal open(Path path,UUID deployment,UUID world,boolean requested,boolean independentlyAttested,boolean currentMap,boolean commercialMap)throws IOException{
        var key=new SignedPopulationJournal.Key(deployment,world,SignedPopulationSite.RUSHWATER_F059,false,false,currentMap,commercialMap);
        if(!requested||!independentlyAttested||!key.valid())throw new IOException("exact independent Rushwater review required");
        SignedPopulationJournal j=null;
        SignedPopulationIdentityFence f=null;
        boolean keep=false;
        try{
            j=SignedPopulationJournal.open(path,key,true);
            f=SignedPopulationIdentityFence.open(SignedPopulationIdentityFence.scope(path,key));
            var o=j.original();
            if(j.phase()!=SignedPopulationJournal.Phase.BOUND||!f.matches(key.site(),o))
                throw new IOException("Rushwater still lacks a true retained native original");
            j.validateRetained();f.stable();
            var held=new RushwaterBoundOriginal(j,f,key,o);
            keep=true;
            return held;
        }finally{
            if(!keep)try{if(f!=null)f.close();}finally{if(j!=null)j.close();}
        }
    }
    public boolean matches(UUID deployment,UUID retainedWorld,UUID entity,UUID pokemon,long boundSavedTick,long currentSavedTick){
        return !key.currentMap()&&!key.commercialMap()&&identity(deployment,retainedWorld,entity,pokemon,boundSavedTick,currentSavedTick);
    }
    public boolean commercialMap(){return key.commercialMap();}
    public boolean matchesCommercial(UUID deployment,UUID retainedWorld,UUID entity,UUID pokemon,long boundSavedTick,long currentSavedTick,String archive,String region){
        return key.commercialMap()&&SignedPopulationCommercialMap.ARCHIVE.equals(archive)
            &&SignedPopulationCommercialMap.localPin(key.site()).split(" ",-1)[0].equals(region)
            &&identity(deployment,retainedWorld,entity,pokemon,boundSavedTick,currentSavedTick);
    }
    public boolean currentMap(){return key.currentMap();}
    public boolean matchesCurrent(UUID deployment,UUID retainedWorld,UUID entity,UUID pokemon,long boundSavedTick,long currentSavedTick,String archive,String region){
        return key.currentMap()&&SignedPopulationCurrentMap.ARCHIVE.equals(archive)
            &&SignedPopulationCurrentMap.localPin(key.site()).split(" ",-1)[0].equals(region)
            &&identity(deployment,retainedWorld,entity,pokemon,boundSavedTick,currentSavedTick);
    }
    private boolean identity(UUID deployment,UUID retainedWorld,UUID entity,UUID pokemon,long boundSavedTick,long currentSavedTick){
        return !closed&&key.deployment().equals(deployment)&&key.retainedWorld().equals(retainedWorld)
            &&exact.entity().equals(entity)&&exact.pokemon().equals(pokemon)
            &&boundSavedTick==exact.savedTick()&&currentSavedTick>=boundSavedTick;
    }
    @Override public void close()throws IOException{
        if(owner!=Thread.currentThread())throw new IOException("Rushwater retained binding closes on its worker");
        closed=true;
        try{fleet.close();}finally{site.close();}
    }
}
