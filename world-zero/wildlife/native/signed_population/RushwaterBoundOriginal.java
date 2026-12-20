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
        var key=new SignedPopulationJournal.Key(deployment,world,SignedPopulationSite.RUSHWATER_F059);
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
