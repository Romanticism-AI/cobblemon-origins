package origins.population.signed;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;

/** Off-thread retained Icewash B and matching shared identity; no encounter or effect authority by itself. */
final class IcewashBoundSpecimen implements AutoCloseable {
    private final SignedPopulationJournal site;
    private final SignedPopulationIdentityFence fleet;
    private final SignedPopulationJournal.Key key;
    private final SignedPopulationJournal.Original exact;
    private final Thread owner=Thread.currentThread();
    private volatile boolean closed;
    private IcewashBoundSpecimen(SignedPopulationJournal j,SignedPopulationIdentityFence f,
               SignedPopulationJournal.Key k,SignedPopulationJournal.Original x){
        site=j;fleet=f;key=k;exact=x;
    }
    static IcewashBoundSpecimen openPrivate(Path path,UUID deployment,UUID world,
                 boolean requested,boolean independentlyAttested)throws IOException{
        return open(path,deployment,world,requested,independentlyAttested,false,false,false);
    }
    static IcewashBoundSpecimen openReviewedLaterMap(Path path,UUID deployment,UUID world,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval)throws IOException{
        if(!independentMapApproval)throw new IOException("exact independent composed map review required");
        return open(path,deployment,world,requested,independentlyAttested,true,false,false);
    }
    static IcewashBoundSpecimen openReviewedCurrentMap(Path path,UUID deployment,UUID world,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval,boolean independentSiteApproval)throws IOException{
        if(!independentMapApproval||!independentSiteApproval)throw new IOException("exact independent current map and site review required");
        return open(path,deployment,world,requested,independentlyAttested,false,true,false);
    }
    static IcewashBoundSpecimen openReviewedCommercialMap(Path path,UUID deployment,UUID world,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval,boolean independentSiteApproval)throws IOException{
        if(!independentMapApproval||!independentSiteApproval)throw new IOException("exact independent commercial map and site review required");
        return open(path,deployment,world,requested,independentlyAttested,false,false,true);
    }
    private static IcewashBoundSpecimen open(Path path,UUID deployment,UUID world,
                 boolean requested,boolean independentlyAttested,boolean laterMap,boolean currentMap,boolean commercialMap)throws IOException{
        var key=new SignedPopulationJournal.Key(deployment,world,SignedPopulationSite.ICEWASH_F008,laterMap,false,currentMap,commercialMap);
        if(!requested||!independentlyAttested||!key.valid())throw new IOException("exact independent Icewash review required");
        SignedPopulationJournal j=null;
        SignedPopulationIdentityFence f=null;
        boolean keep=false;
        try{
            j=SignedPopulationJournal.open(path,key,true);
            f=SignedPopulationIdentityFence.open(SignedPopulationIdentityFence.scope(path,key));
            var o=j.original();
            if(j.phase()!=SignedPopulationJournal.Phase.BOUND||!f.matches(key.site(),o))
                throw new IOException("Icewash still lacks a true retained native original");
            j.validateRetained();f.stable();
            var held=new IcewashBoundSpecimen(j,f,key,o);
            keep=true;
            return held;
        }finally{
            if(!keep)try{if(f!=null)f.close();}finally{if(j!=null)j.close();}
        }
    }
    boolean laterMap(){return key.laterMap();}
    boolean commercialMap(){return key.commercialMap();}
    boolean currentMap(){return key.currentMap();}
    long boundSavedTick(){return exact.savedTick();}
    boolean matches(UUID deployment,UUID retainedWorld,UUID entity,UUID pokemon,long currentSavedTick){
        return !closed&&key.deployment().equals(deployment)&&key.retainedWorld().equals(retainedWorld)
            &&exact.entity().equals(entity)&&exact.pokemon().equals(pokemon)&&currentSavedTick>=exact.savedTick();
    }
    @Override public void close()throws IOException{
        if(owner!=Thread.currentThread())throw new IOException("Icewash retained binding closes on its worker");
        closed=true;
        try{fleet.close();}finally{site.close();}
    }
}
