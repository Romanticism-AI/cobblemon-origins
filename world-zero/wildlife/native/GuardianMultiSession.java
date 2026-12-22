package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.events.battles.*;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.battles.actor.PokemonBattleActor;
import java.util.*;

/** Closed explicit coordinator: no event subscription, native battle start,
 * scheduler writer, or spawned entity. Future reviewed host owns all of those. */
final class GuardianMultiSession {
    enum Phase{NEW,PREPARED,STARTING,ACTIVE,ENDED,CLOSED}
    static final class Lifecycle {
        private Phase phase=Phase.NEW;
        private Object prepared,battle;
        private long dispatchTick=-1;
        Phase phase(){return phase;}
        boolean prepare(Object exact){
            if(phase!=Phase.NEW||exact==null)return false;
            prepared=exact;phase=Phase.PREPARED;return true;
        }
        boolean dispatch(Object exact,long tick){
            if(phase!=Phase.PREPARED||prepared!=exact||tick<0)return false;
            dispatchTick=tick;phase=Phase.STARTING;return true;
        }
        boolean start(Object exact,Object observed,long tick){
            if(phase!=Phase.STARTING||exact!=prepared||observed==null||tick!=dispatchTick)return false;
            battle=observed;phase=Phase.ACTIVE;return true;
        }
        boolean end(Object exact){
            if(phase!=Phase.ACTIVE||battle!=exact)return false;
            phase=Phase.ENDED;return true;
        }
        boolean finish(Object exact){
            if(phase!=Phase.ENDED||battle!=exact)return false;
            phase=Phase.CLOSED;return true;
        }
        void close(){phase=Phase.CLOSED;}
    }
    private final GuardianMultiEvidence.Reservation reservation;
    private final GuardianMultiArena arena;
    private final GuardianMultiSeatAuthority.Upstream upstream;
    private final Lifecycle lifecycle=new Lifecycle();
    private GuardianMultiSeatAuthority authority;
    private GuardianMultiRoster roster;
    private GuardianMultiRoster.Prepared prepared;
    private GuardianMultiEvidence evidence;
    private PokemonBattle battle;
    GuardianMultiSession(GuardianMultiEvidence.Reservation reservation,GuardianMultiArena arena,
                         GuardianMultiSeatAuthority.Upstream upstream){
        this.reservation=Objects.requireNonNull(reservation);this.arena=Objects.requireNonNull(arena);
        this.upstream=Objects.requireNonNull(upstream);
    }
    boolean terminalPending(){return lifecycle.phase()==Phase.ENDED;}
    boolean expired(){return !reservation.expires().isAfter(java.time.Instant.now())||evidence!=null&&!evidence.unexpired();}
    GuardianMultiEvidence.Reservation reservation(){return reservation;}
    GuardianMultiArena.Scope scope(){return arena.scope();}
    private long tick(){return reservation.world().method_8510();}
    static boolean scopeMatches(GuardianMultiArena.Scope exact,Optional<GuardianMultiArena.Scope> independent){
        return exact!=null&&independent!=null&&independent.filter(exact::equals).isPresent();
    }
    private boolean scopeMatches(){
        try{return scopeMatches(arena.scope(),upstream.geometryScope(reservation));}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    private boolean geometry(){
        if(!scopeMatches())return false;
        return switch(lifecycle.phase()){
            case NEW,PREPARED -> arena.beforeBattle(reservation);
            case STARTING,ACTIVE,ENDED -> arena.duringBattle(reservation);
            case CLOSED -> false;
        };
    }
    Optional<GuardianMultiRoster.Prepared> prepare(boolean explicitlyReviewed,GuardianMultiRoster.Lead first,GuardianMultiRoster.Lead second){
        return prepare(explicitlyReviewed,first,second,null);
    }
    Optional<GuardianMultiRoster.Prepared> prepare(boolean explicitlyReviewed,GuardianMultiRoster.Lead first,GuardianMultiRoster.Lead second,
                                                    GuardianMultiChoiceAI.CueSink optionalCues){
        if(!explicitlyReviewed||lifecycle.phase()!=Phase.NEW)return Optional.empty();
        if(!scopeMatches())return Optional.empty();
        try{
            var guarded=new GuardianMultiSeatAuthority.Upstream(){
                @Override public Optional<GuardianMultiSeatAuthority.Ticket> current(GuardianMultiEvidence.Reservation r){
                    return r==reservation?upstream.current(r):Optional.empty();
                }
                @Override public Optional<GuardianMultiArena.Scope> geometryScope(GuardianMultiEvidence.Reservation r){
                    return r==reservation&&scopeMatches()?Optional.of(arena.scope()):Optional.empty();
                }
                @Override public boolean arena(GuardianMultiEvidence.Reservation r,GuardianMultiSeatAuthority.Ticket exact){
                    return r==reservation&&geometry()&&upstream.arena(r,exact);
                }
                @Override public boolean linkedRoot(GuardianMultiEvidence.Reservation r,GuardianMultiRoster.Lead lead){
                    return r==reservation&&upstream.linkedRoot(r,lead);
                }
            };
            authority=GuardianMultiSeatAuthority.reviewedCandidateOnly(true,guarded,reservation).orElse(null);
            if(authority==null)return Optional.empty();
            roster=new GuardianMultiRoster(authority,arena.scope());
            var plan=roster.prepare(reservation,first,second,optionalCues).orElse(null);
            if(plan==null||!lifecycle.prepare(plan)){close();return Optional.empty();}
            prepared=plan;return Optional.of(plan);
        }catch(RuntimeException|LinkageError denied){close();return Optional.empty();}
    }
    /** A future host may dispatch this exact prepared roster once immediately.
     * The candidate intentionally does not call the native registry. */
    boolean dispatchReady(GuardianMultiRoster.Prepared plan){
        if(plan==null||plan!=prepared||lifecycle.phase()!=Phase.PREPARED)return false;
        try{
            if(!authority.current(reservation)||!roster.stillReady(plan)||!arena.beforeBattle(reservation))return false;
            return lifecycle.dispatch(plan,tick());
        }catch(RuntimeException|LinkageError denied){close();return false;}
    }
    boolean started(BattleStartedEvent.Post event){
        if(event==null||lifecycle.phase()!=Phase.STARTING||prepared==null)return false;
        try{
            var b=event.getBattle();
            // Other concurrent battles do not consume the prepared attempt.
            if(b==null||b.getFormat()!=prepared.format()||b.getSide1()!=prepared.humans()||b.getSide2()!=prepared.wilds())return false;
            if(!lifecycle.start(prepared,b,tick())){close();return false;}
            battle=b;evidence=new GuardianMultiEvidence(authority,arena.scope());
            if(!evidence.bind(event,prepared)||!GuardianMultiHpBoundary.attach(b,evidence)){close();return false;}
            for(var raw:prepared.wilds().getActors()){
                if(raw instanceof PokemonBattleActor a&&a.getBattleAI() instanceof GuardianMultiChoiceAI ai
                    &&!ai.bind(evidence,reservation,b,a)){close();return false;}
            }
            return true;
        }catch(RuntimeException|LinkageError denied){close();return false;}
    }
    boolean ended(BattleEndedEvent event){
        if(event==null||event.getBattle()!=battle||lifecycle.phase()!=Phase.ACTIVE)return false;
        try{
            if(!evidence.ended(event)||!lifecycle.end(battle)){close();return false;}
            return true;
        }catch(RuntimeException|LinkageError denied){close();return false;}
    }
    Optional<GuardianMultiEvidence.Review> victory(BattleVictoryEvent event){
        if(event==null||event.getBattle()!=battle||lifecycle.phase()!=Phase.ENDED)return Optional.empty();
        // An early callback cannot consume an otherwise exact post-close outcome.
        try{if(BattleRegistry.getBattle(battle.getBattleId())!=null)return Optional.empty();}
        catch(RuntimeException|LinkageError denied){close();return Optional.empty();}
        try{
            var review=evidence.victory(event);
            if(review.isEmpty()){close();return Optional.empty();}
            if(!lifecycle.finish(battle))return Optional.empty();
            return review;
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
        finally{close();}
    }
    /** A private capability from the actual verified post-close native
     * pair callback. Old 31db and generic review receipts cannot acquire it. */
    static final class Stage33Terminal {
        private final GuardianMultiEvidence.Review review;
        private final GuardianMultiEvidence.Reservation reservation;
        private final UUID firstLead,secondLead;
        private final long worldTick;
        private final List<GuardianMultiEvidence.DirectChange> changes;
        private Stage33Terminal(GuardianMultiEvidence.Review r,GuardianMultiEvidence.Reservation reserve,UUID first,UUID second,long tick,List<GuardianMultiEvidence.DirectChange> changes){
            review=r;reservation=reserve;firstLead=first;secondLead=second;worldTick=tick;this.changes=List.copyOf(changes);
        }
        GuardianMultiEvidence.Review review(){return review;} GuardianMultiEvidence.Reservation reservation(){return reservation;}
        UUID firstLead(){return firstLead;} UUID secondLead(){return secondLead;} long worldTick(){return worldTick;}
        List<GuardianMultiEvidence.DirectChange> changes(){return changes;}
    }
    Optional<Stage33Terminal> verifiedStage33Victory(BattleVictoryEvent event){
        if(!GuardianMultiArena.stage33PairScope(reservation.site()).equals(scope())||prepared==null)return Optional.empty();
        try{
            var review=victory(event).orElse(null);if(review==null)return Optional.empty();
            var changes=evidence.terminalChanges();if(changes.isEmpty())return Optional.empty();
            return Optional.of(new Stage33Terminal(review,reservation,prepared.first().mon().getUuid(),prepared.second().mon().getUuid(),tick(),changes));
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    void close(){
        lifecycle.close();
        if(evidence!=null)evidence.retire();if(battle!=null)GuardianMultiHpBoundary.detach(battle);
        if(prepared!=null)for(var raw:prepared.wilds().getActors())
            if(raw instanceof PokemonBattleActor a&&a.getBattleAI() instanceof GuardianMultiChoiceAI ai)ai.retire();
    }
}
