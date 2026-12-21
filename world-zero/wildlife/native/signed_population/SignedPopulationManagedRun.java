package origins.population.signed;

import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** An explicit one-shot prepared original and saved-clock pump, no boot/JOIN trigger,
 * no respawn loop, no new admission or drop authority. */
final class SignedPopulationManagedRun {
    enum Status { WAITING, DRAINING, DURABLY_BOUND, FENCED }
    private enum Hooks { NEW, INSTALLED, POISONED }
    private static Hooks hooks=Hooks.NEW;
    private static boolean preparing;
    private static final AtomicReference<SignedPopulationManagedRun> ACTIVE=new AtomicReference<>();
    private final SignedPopulationNativeInsertion insertion;
    private final class_3218 world;
    private final SignedPopulationQueue.Ticket ticket;
    private boolean terminal;

    private SignedPopulationManagedRun(SignedPopulationNativeInsertion i,class_3218 w,SignedPopulationQueue.Ticket t){
        insertion=i;world=w;ticket=t;
    }

    /** Caller must already hold the independently admitted, exact armed insertion.
     * No native species string, position, level or actor identity is request-supplied. */
    static synchronized SignedPopulationManagedRun start(boolean explicitlyRequested,SignedPopulationNativeInsertion i,
            class_3218 world,class_3222 actor,int delay){
        return startExact(explicitlyRequested,i,world,actor,delay,false);
    }
    static synchronized SignedPopulationManagedRun startHover(boolean explicitlyRequested,SignedPopulationNativeInsertion i,
            class_3218 world,class_3222 actor,int delay){
        return startExact(explicitlyRequested,i,world,actor,delay,true);
    }
    private static SignedPopulationManagedRun startExact(boolean explicitlyRequested,SignedPopulationNativeInsertion i,
            class_3218 world,class_3222 actor,int delay,boolean hover){
        if(!explicitlyRequested||i==null||world==null||actor==null||delay<6||delay>24
                ||!world.method_8503().method_18854()||preparing||ACTIVE.get()!=null||hooks==Hooks.POISONED)return null;
        preparing=true;
        boolean claimed=false,accepted=false;
        try{
            var site=hover?i.claimManagedHoverPreparation(world,actor):i.claimManagedPreparation(world,actor);
            if(site==null)return null;
            claimed=true;
            // Exact enum-owned species, level and canonical bed only. Still unloaded
            // and not yet visible to the world; the insertion rechecks all live scope.
            var prepared=PokemonProperties.Companion.parse(site.species+" level="+site.level+" uncatchable").createEntity(world);
            // Stock Vanillite's released spawn pool is grounded. Initial unloaded placement only;
            // do not setFlying, levitate, teleport a loaded body or claim hover from this insertion.
            if(hover&&(!prepared.canFly()||prepared.canWalk()))return null;
            prepared.method_5814(site.bed.x()+.5,site.bed.y(),site.bed.z()+.5);
            var t=i.offer(actor,site,prepared,delay);
            if(t==null)return null;
            var run=new SignedPopulationManagedRun(i,world,t);
            if(hooks==Hooks.NEW){
                hooks=Hooks.POISONED;
                ServerTickEvents.END_WORLD_TICK.register(w->{
                    var live=ACTIVE.get();
                    if(live!=null&&live.world==w&&w.method_8503().method_18854())live.pump();
                });
                ServerLifecycleEvents.SERVER_STOPPING.register(s->{
                    var live=ACTIVE.get();
                    if(live!=null&&live.world.method_8503()==s)live.stop();
                });
                hooks=Hooks.INSTALLED;
            }
            accepted=i.managedLive()&&ACTIVE.compareAndSet(null,run);
            return accepted?run:null;
        }catch(RuntimeException|LinkageError denied){return null;}
        finally{
            if(claimed&&!accepted)i.close();
            preparing=false;
        }
    }

    private void pump(){
        if(terminal)return;
        try{
            if(!insertion.managedStillCurrent(ticket)){stop();return;}
            long now=world.method_8510();
            var next=due(now,ticket.original.savedTick(),insertion.retainedStatus(ticket),insertion.retainedWorkerStopped());
            if(next==Due.WAIT)return;
            if(next==Due.ATTEMPT)insertion.attempt(ticket); // exactly one saved-tick native attempt
            // Once submitted B, worker must drain it on close; a mere QUEUED_B
            // is not a durable B. Any overdue/not-ready/failed path is fenced.
            stop();
        }catch(RuntimeException|LinkageError denied){stop();}
    }

    /** Server-thread stop; worker drains already queued B only. Never removes
     * any original or unsafely retries a missed native insertion. */
    private void stop(){
        if(terminal)return;
        terminal=true;
        ACTIVE.compareAndSet(this,null);
        insertion.close();
    }

    Status status(){
        boolean stopped=insertion.retainedWorkerStopped(); // acquire termination before phase snapshot
        return observe(insertion.retainedStatus(ticket),stopped);
    }
    UUID boundEntity(){return status()==Status.DURABLY_BOUND?ticket.original.entity():null;}
    UUID boundPokemon(){return status()==Status.DURABLY_BOUND?ticket.original.pokemon():null;}
    long boundSavedTick(){return status()==Status.DURABLY_BOUND?ticket.original.savedTick():-1;}

    // Pure pump policy; only the exact native saved-clock tick and READY
    // journal may try the add. Waiting never blocks the server thread.
    enum Due { WAIT, ATTEMPT, FENCE }
    static Due due(long now,long target,SignedPopulationQueue.Phase phase,boolean stopped){
        if(stopped||now<0||target<0||phase==null||phase==SignedPopulationQueue.Phase.FENCED)return Due.FENCE;
        if(now<target)return phase==SignedPopulationQueue.Phase.PREPARE||phase==SignedPopulationQueue.Phase.READY?Due.WAIT:Due.FENCE;
        return now==target&&phase==SignedPopulationQueue.Phase.READY?Due.ATTEMPT:Due.FENCE;
    }
    static Status observe(SignedPopulationQueue.Phase phase,boolean stopped){
        if(stopped)return phase==SignedPopulationQueue.Phase.BOUND?Status.DURABLY_BOUND:Status.FENCED;
        return phase==SignedPopulationQueue.Phase.PREPARE||phase==SignedPopulationQueue.Phase.READY
                ?Status.WAITING:Status.DRAINING;
    }
}
