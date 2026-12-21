package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.events.CobblemonEvents;
import com.cobblemon.mod.common.api.events.battles.*;
import com.cobblemon.mod.common.api.reactive.*;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.interpreter.instructions.WinInstruction;
import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.Consumer;
import net.minecraft.class_3218;

/** Dormant explicit native game source path, no shipped registration or
 * caller. Real start only under independently reviewed exact host scope.
 * Never directly rewards, marks progression, or ends native combat. */
final class GuardianMultiNativeBridge implements AutoCloseable {
    enum Result { REFUSED,CANCELLED,STARTED_REVIEW_CANDIDATE,HOLD_NATIVE_MAY_HAVE_STARTED }
    interface Host {
        class_3218 world();
        GuardianMultiArena.Scope scope();
        String reviewKeyPin();
        boolean openReviewed();
        /** Current independently approved original map, reservation, boss,
         * support, leads, native access and explicit dispatch permission. */
        boolean allowStart(GuardianMultiRoster.Prepared plan);
        /** Same independently reviewed original reservation and terminal
         * session still current, before no-clobber review-only spool. */
        boolean allowReview(GuardianMultiEvidence.Reservation reserve,GuardianMultiEvidence.Review review);
    }
    static final class DispatchFence {
        private final Set<Object> attempts=Collections.newSetFromMap(new IdentityHashMap<>());
        private final Set<String> runs=new HashSet<>();
        boolean consume(Object plan,String run){
            if(plan==null||run==null||!run.matches("[a-f0-9]{32}")||runs.size()>=4096||attempts.contains(plan)||runs.contains(run))return false;
            attempts.add(plan);runs.add(run);return true;
        }
    }
    static final class RunDirectory {
        record Slot(Object owner,Object session,String run) {}
        private final Map<String,Slot> byRun=new HashMap<>();
        private final Map<Object,Slot> bySession=new IdentityHashMap<>();
        private final Map<Object,Slot> byOwner=new IdentityHashMap<>();
        boolean register(Object owner,Object session,String run){
            if(owner==null||session==null||run==null||!run.matches("[a-f0-9]{32}"))return false;
            var old=byRun.get(run);
            if(old!=null)return old.owner()==owner&&old.session()==session;
            if(bySession.containsKey(session)||byOwner.containsKey(owner)||byRun.size()>=128)return false;
            var slot=new Slot(owner,session,run);byRun.put(run,slot);bySession.put(session,slot);byOwner.put(owner,slot);return true;
        }
        Object owner(Object session){var s=bySession.get(session);return s==null?null:s.owner();}
        void remove(Object session){var s=bySession.remove(session);if(s!=null){byRun.remove(s.run(),s);byOwner.remove(s.owner(),s);}}
        List<Object> sessions(){return List.copyOf(bySession.keySet());}
    }
    private record Pending(GuardianMultiSession session,GuardianMultiRoster.Prepared plan,GuardianMultiPrivateHost owner){}
    private static final AtomicBoolean OPEN=new AtomicBoolean();
    private final GuardianMultiPrivateHost deployment;
    private final GuardianMultiReviewSpool spool;
    private final class_3218 pinnedWorld;
    private final GuardianMultiArena.Scope pinnedScope;
    private final GuardianEvidence.Publishers publisher=new GuardianEvidence.Publishers(com.cobblemon.mod.common.api.reactive.Observable.class,ObservableSubscription.class,
        SimpleObservable.class,BattleRegistry.class,PokemonBattle.class,WinInstruction.class);
    private final List<ObservableSubscription<?>> subscriptions=new ArrayList<>();
    private final Map<PokemonBattle,Pending> active=new IdentityHashMap<>();
    private final DispatchFence fence=new DispatchFence();
    private final RunDirectory directory=new RunDirectory();
    private Pending pending;
    private boolean closed,dispatching,publishingReview;
    private GuardianMultiNativeBridge(GuardianMultiPrivateHost host,GuardianMultiReviewSpool spool){
        this.deployment=host;this.spool=spool;this.pinnedWorld=host.world();this.pinnedScope=host.scope();
    }
    static Optional<GuardianMultiNativeBridge> reviewedCandidateOnly(boolean explicit,Host host,GuardianMultiReviewSpool spool){
        if(!explicit||!(host instanceof GuardianMultiPrivateHost exact)||spool==null||!OPEN.compareAndSet(false,true))return Optional.empty();
        GuardianMultiNativeBridge candidate=null;
        try{
            candidate=new GuardianMultiNativeBridge(exact,spool);
            if(!candidate.context()||!exact.openReviewed()||candidate.attachReviewed(exact).isEmpty()){candidate.close();return Optional.empty();}
            var installed=candidate;
            candidate.subscriptions.add(CobblemonEvents.BATTLE_STARTED_POST.subscribe((Consumer<BattleStartedEvent.Post>)installed::started));
            candidate.subscriptions.add(CobblemonEvents.BATTLE_ENDED.subscribe((Consumer<BattleEndedEvent>)installed::ended));
            candidate.subscriptions.add(CobblemonEvents.BATTLE_VICTORY.subscribe((Consumer<BattleVictoryEvent>)installed::victory));
            return Optional.of(candidate);
        }catch(RuntimeException|LinkageError denied){if(candidate!=null)candidate.close();else OPEN.set(false);return Optional.empty();}
    }
    private boolean context(){
        var w=deployment.world();return !closed&&w!=null&&w==pinnedWorld&&w.method_8503().method_18854()&&deployment.deploymentCurrent()
            &&Objects.equals(deployment.scope(),pinnedScope)&&Objects.equals(pinnedScope,spool.scope())
            &&Objects.equals(deployment.reviewKeyPin(),spool.keyPin())&&Objects.equals(deployment.lateStage(),spool.stage());
    }
    /** Additional independently reviewed original party in the identical
     * installed deployment. Native events remain one subscriber set. */
    Optional<GuardianMultiSession> attachReviewed(GuardianMultiPrivateHost exact){
        try{
            if(exact==null||!context()||!deployment.sameDeployment(exact)||!exact.openReviewed())return Optional.empty();
            for(var candidate:directory.sessions())if(candidate instanceof GuardianMultiSession s&&s.expired()){
                s.close();directory.remove(s);active.values().removeIf(p->p.session()==s);
            }
            var session=exact.newSession().orElse(null);
            return session!=null&&directory.register(exact,session,exact.run())?Optional.of(session):Optional.empty();
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    private void retire(GuardianMultiSession session){session.close();directory.remove(session);}
    Result startReviewed(GuardianMultiSession session,GuardianMultiRoster.Prepared plan){
        if(session==null||plan==null||pending!=null||closed||dispatching||publishingReview
            ||!(directory.owner(session) instanceof GuardianMultiPrivateHost exact)||!exact.owns(session))return Result.REFUSED;
        dispatching=true;boolean called=false;
        try{
            if(!context())return Result.REFUSED;
            active.values().removeIf(p->{if(!p.session().expired())return false;retire(p.session());return true;});
            if(active.size()>=128)return Result.REFUSED;
            if(!context()||plan.reservation()!=session.reservation()||plan.reservation().world()!=exact.world()
                ||!session.scope().equals(exact.scope())||!exact.allowStart(plan)||!session.dispatchReady(plan))
                return Result.REFUSED;
            if(!context()||!exact.allowStart(plan)||!fence.consume(plan,plan.reservation().run())
                ||!spool.claimDispatch(plan)||!context()||!exact.allowStart(plan)){
                retire(session);return Result.REFUSED;
            }
            pending=new Pending(session,plan,exact);called=true;
            // Single guarded call. Native PRE cancellation remains enabled;
            // only its genuine POST signal can attach the observer.
            var result=BattleRegistry.startBattle(plan.format(),plan.humans(),plan.wilds(),true);
            if(result instanceof SuccessfulBattleStart ok){
                var b=ok.getBattle();var entry=active.get(b);
                if(entry!=null&&entry.session()==session&&entry.plan()==plan
                    &&BattleRegistry.getBattle(b.getBattleId())==b)return Result.STARTED_REVIEW_CANDIDATE;
                retire(session);active.values().removeIf(p->p.session()==session);return Result.HOLD_NATIVE_MAY_HAVE_STARTED;
            }
            boolean observed=active.values().removeIf(p->p.session()==session);
            retire(session);return observed?Result.HOLD_NATIVE_MAY_HAVE_STARTED:Result.CANCELLED;
        }catch(java.io.IOException|RuntimeException|LinkageError denied){
            retire(session);active.values().removeIf(p->p.session()==session);
            return called?Result.HOLD_NATIVE_MAY_HAVE_STARTED:Result.REFUSED;
        }finally{pending=null;dispatching=false;}
    }
    private void started(BattleStartedEvent.Post event){
        try{
            if(!context()||event==null||pending==null||!publisher.current(GuardianEvidence.Phase.START))return;
            var b=event.getBattle();var plan=pending.plan();
            if(b.getFormat()!=plan.format()||b.getSide1()!=plan.humans()||b.getSide2()!=plan.wilds())return;
            // A repeated authentic Post for the same already attached object
            // must be inert, not retire the valid pending terminal route.
            if(active.containsKey(b))return;
            if(!pending.owner().allowStart(plan)||!pending.session().started(event)){retire(pending.session());return;}
            active.put(b,pending);
        }catch(RuntimeException|LinkageError denied){if(pending!=null)retire(pending.session());}
    }
    private void ended(BattleEndedEvent event){
        if(event==null||closed)return;
        var b=event.getBattle();var entry=active.get(b);
        if(entry==null)return;
        try{
            if(!publisher.current(GuardianEvidence.Phase.END))return;
            if(!context()){active.remove(b);retire(entry.session());return;}
            if(entry.session().terminalPending())return;
            if(!entry.session().ended(event)){active.remove(b);retire(entry.session());}
        }catch(RuntimeException|LinkageError denied){active.remove(b);retire(entry.session());}
    }
    private void victory(BattleVictoryEvent event){
        if(event==null||closed)return;
        var b=event.getBattle();var entry=active.get(b);if(entry==null)return;
        try{
            if(!publisher.current(GuardianEvidence.Phase.VICTORY)||BattleRegistry.getBattle(b.getBattleId())!=null)return;
            if(!context()){active.remove(b);retire(entry.session());return;}
            // Only matching genuine post-close callback consumes the observer.
            active.remove(b);publishingReview=true;
            var review=entry.session().victory(event).orElse(null);
            if(review!=null&&Objects.equals(review.scope(),entry.owner().scope())
                &&entry.session().scope().equals(review.scope())&&entry.owner().allowReview(entry.plan().reservation(),review))
                spool.publish(review);
            retire(entry.session());
        }catch(java.io.IOException|RuntimeException|LinkageError denied){active.remove(b);retire(entry.session());}
        finally{publishingReview=false;}
    }
    @Override public void close(){
        if(closed)return;closed=true;
        try{
            if(pending!=null)retire(pending.session());pending=null;
            for(var e:active.values())retire(e.session());active.clear();
            for(var s:directory.sessions())if(s instanceof GuardianMultiSession exact)retire(exact);
            for(var sub:subscriptions)try{sub.unsubscribe();}catch(RuntimeException|LinkageError ignored){}
            subscriptions.clear();
        }finally{OPEN.set(false);}
    }
}
