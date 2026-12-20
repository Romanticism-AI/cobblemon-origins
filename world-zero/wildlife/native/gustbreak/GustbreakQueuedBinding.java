package origins.gustbreak;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicReference;
import java.util.concurrent.locks.LockSupport;

/** One-slot asynchronous writer for existing v1 P/B rows; no Minecraft, auth or spawn code. */
final class GustbreakQueuedBinding {
    enum Phase { WAIT_P, READY, ATTEMPTED, WAIT_B, DURABLE_B, FENCED }
    static final class Ticket {
        final GustbreakPopulation.Habitat site;
        final long savedTick;
        final UUID entity,pokemon;
        private Ticket(GustbreakPopulation.Habitat h,long t,UUID e,UUID p){site=h;savedTick=t;entity=e;pokemon=p;}
        @Override public String toString(){return "[private Gustbreak pending insertion]";}
    }
    private record State(Ticket ticket,Phase phase,boolean closing){}
    private final AtomicReference<State> state=new AtomicReference<>();
    final UUID retainedWorld;
    private final Thread worker;
    private final AtomicBoolean attached=new AtomicBoolean();
    private volatile boolean ready,failed;

    static GustbreakQueuedBinding candidateOnly(boolean requested,Path file,UUID world,boolean localDurableReviewed){
        if(!requested||!localDurableReviewed||file==null||!real(world))return null;
        // No implicit creation on boot. The independently provisioned journal must already exist.
        return new GustbreakQueuedBinding(file,world);
    }
    private GustbreakQueuedBinding(Path file,UUID world){
        retainedWorld=world;
        worker=new Thread(()->drain(file),"origins-gustbreak-private-fsync");
        worker.setDaemon(true);
        worker.start();
    }
    Ticket submit(GustbreakPopulation.Habitat h,long now,long target,UUID e,UUID p){
        if(!available()||h==null||now<0||now>Long.MAX_VALUE-h.cooldown-40||target-now<6||target-now>24
            ||!real(e)||!real(p))return null;
        var old=state.get();
        if(old!=null&&(old.closing||old.phase!=Phase.DURABLE_B&&old.phase!=Phase.FENCED))return null;
        var t=new Ticket(h,target,e,p);
        if(!state.compareAndSet(old,new State(t,Phase.WAIT_P,false)))return null;
        LockSupport.unpark(worker);
        return t;
    }
    Phase status(Ticket t){
        var s=state.get();return s!=null&&s.ticket==t?s.phase:null;
    }
    /** Exactly the tick persisted by the worker. An early poll must not consume anything. */
    boolean claim(Ticket t,long now){
        if(t==null||!available())return false;
        if(now>t.savedTick){abandon(t);return false;}
        return now==t.savedTick&&advanceLive(t,Phase.READY,Phase.ATTEMPTED);
    }
    boolean queueBound(Ticket t,long now,UUID e,UUID p){
        if(!available()||t==null||now!=t.savedTick||!t.entity.equals(e)||!t.pokemon.equals(p)
            ||!advanceLive(t,Phase.ATTEMPTED,Phase.WAIT_B))return false;
        LockSupport.unpark(worker);
        return true;
    }
    void abandon(Ticket t){
        if(t==null)return;
        // A B handoff already queued cannot be revoked by an unrelated late observation.
        for(;;){
            var s=state.get();
            if(s==null||s.ticket!=t||(s.phase!=Phase.WAIT_P&&s.phase!=Phase.READY&&s.phase!=Phase.ATTEMPTED))return;
            if(state.compareAndSet(s,new State(t,Phase.FENCED,s.closing)))return;
        }
    }
    boolean attachOnce(){return available()&&attached.compareAndSet(false,true);}
    void requestClose(){
        for(;;){
            var s=state.get();
            if(s!=null&&s.closing)break;
            var stop=s==null?new State(null,Phase.FENCED,true):new State(s.ticket,s.phase,true);
            if(state.compareAndSet(s,stop))break;
        }
        LockSupport.unpark(worker);
    }
    boolean available(){return ready&&!closed()&&!failed;}
    private boolean closed(){var s=state.get();return s!=null&&s.closing;}
    boolean workerStopped(){return !worker.isAlive();}
    private boolean advance(Ticket t,Phase expected,Phase next){
        var old=state.get();
        return old!=null&&old.ticket==t&&old.phase==expected&&state.compareAndSet(old,new State(t,next,old.closing));
    }
    private boolean advanceLive(Ticket t,Phase expected,Phase next){
        var old=state.get();
        return old!=null&&!old.closing&&old.ticket==t&&old.phase==expected&&state.compareAndSet(old,new State(t,next,false));
    }
    private void drain(Path exact){
        try(var journal=GustbreakPopulationJournal.open(exact,retainedWorld,false)){
            ready=true;
            while(!closed()){
                var s=state.get();
                if(s!=null&&s.phase==Phase.WAIT_P){
                    var t=s.ticket;
                    var row=journal.rows[t.site.ordinal()];
                    if(row.phase!='E'||t.savedTick<row.notBefore||t.savedTick<row.tick||
                        journal.entities.contains(t.entity)||journal.pokemon.contains(t.pokemon)){
                        advance(t,Phase.WAIT_P,Phase.FENCED);
                        continue;
                    }
                    boolean persisted=journal.pending(t.site,t.savedTick);
                    if(!persisted){failed=true;advance(t,Phase.WAIT_P,Phase.FENCED);return;}
                    advance(t,Phase.WAIT_P,Phase.READY); // ignored if a late operator already fenced it
                }else if(s!=null&&s.phase==Phase.WAIT_B){
                    var t=s.ticket;
                    boolean persisted=journal.bound(t.site,t.savedTick,t.entity,t.pokemon);
                    if(!persisted){failed=true;advance(t,Phase.WAIT_B,Phase.FENCED);return;}
                    advance(t,Phase.WAIT_B,Phase.DURABLE_B);
                }else LockSupport.park(this);
            }
            // An authorized insertion may have handed B to the writer just before stop.
            // Acknowledge that already accepted immutable write, never a pending spawn.
            var last=state.get();
            if(last!=null&&last.phase==Phase.WAIT_B){
                var t=last.ticket;
                if(journal.bound(t.site,t.savedTick,t.entity,t.pokemon))advance(t,Phase.WAIT_B,Phase.DURABLE_B);
                else {failed=true;advance(t,Phase.WAIT_B,Phase.FENCED);}
            }
        }catch(IOException|RuntimeException unavailable){failed=true;}
        finally{ready=false;}
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
}
