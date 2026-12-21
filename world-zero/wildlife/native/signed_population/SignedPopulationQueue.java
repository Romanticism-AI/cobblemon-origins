package origins.population.signed;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicReference;
import java.util.concurrent.locks.LockSupport;

/** One nonblocking signed load attempt. All retained journal activities run on this sole worker. */
final class SignedPopulationQueue {
    enum Phase { PREPARE, READY, ADDING, COMMIT, BOUND, FENCED }
    static final class Ticket {
        final SignedPopulationJournal.Original original;
        private Ticket(SignedPopulationJournal.Original o){original=o;}
    }
    private record State(Ticket ticket,Phase phase,boolean closing){}
    final SignedPopulationJournal.Key key;
    final SignedPopulationIdentityFence.Scope identityScope;
    private final Thread worker;
    private final AtomicReference<State> state=new AtomicReference<>();
    private final AtomicBoolean attached=new AtomicBoolean();
    private volatile boolean opened,unused,failed;
    private SignedPopulationQueue(Path retained,SignedPopulationJournal.Key key){
        this.key=key;
        identityScope=SignedPopulationIdentityFence.scope(retained,key);
        worker=new Thread(()->drain(retained),"origins-private-signed-population-fsync");
        worker.setDaemon(true);
        worker.start();
    }
    static SignedPopulationQueue candidateOnly(boolean requested,Path retained,SignedPopulationJournal.Key key,
                                                boolean durableLocalAttested){
        if(!requested||retained==null||key==null||!key.valid()||key.finalMap()||key.currentMap()||key.commercialMap()||!durableLocalAttested||key.site().proposalOnly()||key.laterMap())return null;
        return new SignedPopulationQueue(retained,key);
    }
    /** Additional explicit site/species proposal approval; ordinary four-site
     * callers are denied, not implicitly opted in by an enum extension. */
    static SignedPopulationQueue reviewedProposalOnly(boolean requested,Path retained,SignedPopulationJournal.Key key,
                                                boolean durableLocalAttested,boolean independentSpeciesAndSiteApproval){
        if(!requested||retained==null||key==null||!key.valid()||key.finalMap()||key.currentMap()||key.commercialMap()||!key.site().proposalOnly()||key.site().weedleProposal()||key.site().cleffaProposal()||key.site().chinglingProposal()||key.site().hoothootProposal()||key.site().pidgeyProposal()||key.site().rattataProposal()
                ||!durableLocalAttested||!independentSpeciesAndSiteApproval)return null;
        return new SignedPopulationQueue(retained,key);
    }
    static SignedPopulationQueue reviewedWeedleOnly(boolean requested,Path retained,SignedPopulationJournal.Key key,
                                                boolean durableLocalAttested,boolean independentWeedleApproval){
        if(!requested||retained==null||key==null||!key.valid()||key.finalMap()||key.currentMap()||key.commercialMap()||!key.site().weedleProposal()
                ||!durableLocalAttested||!independentWeedleApproval)return null;
        return new SignedPopulationQueue(retained,key);
    }
    static SignedPopulationQueue reviewedCleffaOnly(boolean requested,Path retained,SignedPopulationJournal.Key key,
                                                boolean durableLocalAttested,boolean independentCleffaApproval){
        if(!requested||retained==null||key==null||!key.valid()||key.finalMap()||key.currentMap()||key.commercialMap()||!key.site().cleffaProposal()
                ||!durableLocalAttested||!independentCleffaApproval)return null;
        return new SignedPopulationQueue(retained,key);
    }
    static SignedPopulationQueue reviewedChinglingOnly(boolean requested,Path retained,SignedPopulationJournal.Key key,
                                                boolean durableLocalAttested,boolean independentChinglingApproval){
        if(!requested||retained==null||key==null||!key.valid()||key.finalMap()||key.currentMap()||key.commercialMap()||!key.site().chinglingProposal()
                ||!durableLocalAttested||!independentChinglingApproval)return null;
        return new SignedPopulationQueue(retained,key);
    }
    static SignedPopulationQueue reviewedHoothootOnly(boolean requested,Path retained,SignedPopulationJournal.Key key,
                                                boolean durableLocalAttested,boolean independentHoothootApproval){
        if(!requested||retained==null||key==null||!key.valid()||key.finalMap()||key.currentMap()||key.commercialMap()||!key.site().hoothootProposal()
                ||!durableLocalAttested||!independentHoothootApproval)return null;
        return new SignedPopulationQueue(retained,key);
    }
    static SignedPopulationQueue reviewedPidgeyOnly(boolean requested,Path retained,SignedPopulationJournal.Key key,
                                                boolean durableLocalAttested,boolean independentPidgeyApproval){
        if(!requested||retained==null||key==null||!key.valid()||key.finalMap()||key.currentMap()||key.commercialMap()||key.laterMap()||!key.site().pidgeyProposal()
                ||!durableLocalAttested||!independentPidgeyApproval)return null;
        return new SignedPopulationQueue(retained,key);
    }
    static SignedPopulationQueue reviewedRattataOnly(boolean requested,Path retained,SignedPopulationJournal.Key key,
                                                boolean durableLocalAttested,boolean independentRattataApproval){
        if(!requested||retained==null||key==null||!key.valid()||key.finalMap()||key.currentMap()||key.commercialMap()||key.laterMap()||!key.site().rattataProposal()
                ||!durableLocalAttested||!independentRattataApproval)return null;
        return new SignedPopulationQueue(retained,key);
    }
    /** Separate exact later-map approval; the shared fleet still burns each site only once. */
    static SignedPopulationQueue reviewedLaterMapOnly(boolean requested,Path retained,SignedPopulationJournal.Key key,
                                                boolean durableLocalAttested,boolean independentMapApproval){
        if(!requested||retained==null||key==null||!key.valid()||key.finalMap()||key.currentMap()||key.commercialMap()||!key.laterMap()
                ||!durableLocalAttested||!independentMapApproval)return null;
        return new SignedPopulationQueue(retained,key);
    }
    static SignedPopulationQueue reviewedFinalMapOnly(boolean requested,Path retained,SignedPopulationJournal.Key key,
                                                boolean durableLocalAttested,boolean independentFinalMapApproval,
                                                boolean independentSiteApproval){
        if(!requested||retained==null||key==null||!key.valid()||!key.finalMap()||key.currentMap()||key.commercialMap()
                ||!durableLocalAttested||!independentFinalMapApproval||!independentSiteApproval)return null;
        return new SignedPopulationQueue(retained,key);
    }
    /** Separate V4 exact current staged map and site approval; old keys cannot migrate. */
    static SignedPopulationQueue reviewedCurrentMapOnly(boolean requested,Path retained,SignedPopulationJournal.Key key,
                                                 boolean durableLocalAttested,boolean independentCurrentMapApproval,boolean independentSiteApproval){
        if(!requested||retained==null||key==null||!key.valid()||!key.currentMap()
                ||!durableLocalAttested||!independentCurrentMapApproval||!independentSiteApproval)return null;
        return new SignedPopulationQueue(retained,key);
    }
    /** V5 exact commercial successor, no automatic V4 or historical migration. */
    static SignedPopulationQueue reviewedCommercialMapOnly(boolean requested,Path retained,SignedPopulationJournal.Key key,
                                                 boolean durableLocalAttested,boolean independentMapApproval,boolean independentSiteApproval){
        if(!requested||retained==null||key==null||!key.valid()||!key.commercialMap()||key.site().newCommercialProposal()||key.site().hoverProposal()
                ||!durableLocalAttested||!independentMapApproval||!independentSiteApproval)return null;
        return new SignedPopulationQueue(retained,key);
    }
    /** Three separately reviewed grounded agent-design proposals; no Vanillite workaround. */
    static SignedPopulationQueue reviewedNewCommercialProposalOnly(boolean requested,Path retained,SignedPopulationJournal.Key key,
            boolean durableLocalAttested,boolean independentMapApproval,boolean independentSpeciesApproval,boolean independentSiteApproval){
        if(!requested||retained==null||key==null||!key.valid()||!key.commercialMap()||!key.site().newCommercialProposal()
            ||!durableLocalAttested||!independentMapApproval||!independentSpeciesApproval||!independentSiteApproval)return null;
        return new SignedPopulationQueue(retained,key);
    }
    /** Distinct stock-grounded Vanillite insert; B says only native identity, never natural hover. */
    static SignedPopulationQueue reviewedCommercialHoverOnly(boolean requested,Path retained,SignedPopulationJournal.Key key,
            boolean durableLocalAttested,boolean independentMapApproval,boolean independentSpeciesApproval,boolean independentSiteApproval,boolean independentStockHoverReview){
        if(!requested||retained==null||key==null||!key.valid()||!key.commercialMap()||!key.site().hoverProposal()
            ||!durableLocalAttested||!independentMapApproval||!independentSpeciesApproval||!independentSiteApproval||!independentStockHoverReview)return null;
        return new SignedPopulationQueue(retained,key);
    }
    boolean available(){var s=state.get();return opened&&unused&&!failed&&(s==null||!s.closing);}
    boolean attachOnce(){return available()&&attached.compareAndSet(false,true);}
    boolean workerStopped(){return !worker.isAlive();}
    Phase status(Ticket t){var s=state.get();return s!=null&&s.ticket==t?s.phase:null;}
    Ticket submit(long now,long chosen,UUID entity,UUID pokemon){
        if(!available()||now<0||now>Long.MAX_VALUE-100||chosen-now<6||chosen-now>24)return null;
        var row=new SignedPopulationJournal.Original(chosen,entity,pokemon);
        if(!row.valid())return null;
        var ticket=new Ticket(row);
        if(!state.compareAndSet(null,new State(ticket,Phase.PREPARE,false)))return null;
        LockSupport.unpark(worker);
        return ticket;
    }
    boolean claim(Ticket t,long savedNow){
        if(t==null||!available())return false;
        if(savedNow>t.original.savedTick()){fence(t);return false;}
        return savedNow==t.original.savedTick()&&advance(t,Phase.READY,Phase.ADDING,true);
    }
    boolean commit(Ticket t,long savedNow,UUID entity,UUID pokemon){
        if(t==null||!available()||savedNow!=t.original.savedTick()||!t.original.entity().equals(entity)
            ||!t.original.pokemon().equals(pokemon)||!advance(t,Phase.ADDING,Phase.COMMIT,true))return false;
        LockSupport.unpark(worker);
        return true;
    }
    void fence(Ticket t){
        if(t==null)return;
        for(;;){
            var s=state.get();
            if(s==null||s.ticket!=t||(s.phase!=Phase.PREPARE&&s.phase!=Phase.READY&&s.phase!=Phase.ADDING))return;
            if(state.compareAndSet(s,new State(t,Phase.FENCED,s.closing)))return;
        }
    }
    void requestClose(){
        for(;;){
            var s=state.get();
            if(s!=null&&s.closing)break;
            var stop=s==null?new State(null,Phase.FENCED,true):new State(s.ticket,s.phase,true);
            if(state.compareAndSet(s,stop))break;
        }
        LockSupport.unpark(worker);
    }
    private boolean advance(Ticket t,Phase old,Phase next,boolean requireOpen){
        var s=state.get();
        return s!=null&&s.ticket==t&&s.phase==old&&(!requireOpen||!s.closing)
            &&state.compareAndSet(s,new State(t,next,s.closing));
    }
    private void persisted(Ticket t,Phase old,Phase next){
        for(;;){
            var s=state.get();
            if(s==null||s.ticket!=t||s.phase!=old)return;
            if(state.compareAndSet(s,new State(t,next,s.closing)))return;
        }
    }
    private void drain(Path file){
        try(var j=SignedPopulationJournal.open(file,key,true);
            var identity=SignedPopulationIdentityFence.open(identityScope)){
            // An older P/B may not be attached or copied into this new fleet namespace.
            unused=j.phase()==SignedPopulationJournal.Phase.EMPTY&&!identity.denies(key.site());
            opened=true;
            for(;;){
                var s=state.get();
                // Drain an already committed outcome on close, but never prepare another insertion.
                if(s!=null&&s.phase==Phase.COMMIT){
                    identity.stable();
                    boolean recorded=j.bind(s.ticket.original);
                    persisted(s.ticket,Phase.COMMIT,recorded?Phase.BOUND:Phase.FENCED);
                    if(!recorded)failed=true;
                }else if(s!=null&&s.closing){
                    return;
                }else if(s!=null&&s.phase==Phase.PREPARE){
                    // The fleet burn reaches disk first. A crash or failed site P is intentionally spent.
                    j.validateRetained();
                    boolean recorded=identity.burn(key.site(),s.ticket.original)&&j.reserve(s.ticket.original);
                    identity.stable();
                    persisted(s.ticket,Phase.PREPARE,recorded?Phase.READY:Phase.FENCED);
                    if(!recorded)failed=true;
                }else LockSupport.park(this);
            }
        }catch(IOException|RuntimeException unavailable){failed=true;}
        finally{opened=false;}
    }
}
