package origins.nativeproof;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.time.Instant;
import java.util.*;
import java.util.function.Predicate;
import net.minecraft.class_1937;
import net.minecraft.class_3218;

/**
 * Closed typed adapter for the exact proposed Guardian loadout at native PvW start.
 * It never creates a Pokemon, chooses/approves a boss, registers an event or
 * changes native state. A reviewed scheduler must first supply the reservation.
 */
final class GuardianProposalStartGate implements ReceiptAuthority.ServerView {
    record Reservation(String dungeon,GuardianEvidence.Binding binding,Object entity,Object pokemon,Object world) {
        boolean same(Reservation other){
            return other!=null&&dungeon.equals(other.dungeon)&&binding.equals(other.binding)
                &&entity==other.entity&&pokemon==other.pokemon&&world==other.world;
        }
    }
    interface Reservations {
        Optional<Reservation> current(UUID guardian,UUID pokemon);
    }
    /** Pure binding predicate kept separately testable from installed classes. */
    static final class StartFence {
        private final Map<UUID,Reservation> accepted=new HashMap<>();
        private void expire(Instant now){accepted.values().removeIf(r->!r.binding.expires().isAfter(now));}
        boolean valid(Reservation r,GuardianEvidence.NativeStart start,Instant now,GuardianLoadoutObservation.Result shape){
            if(r==null||r.dungeon==null||r.binding==null||r.entity==null||r.pokemon==null||r.world==null
                ||start==null||now==null||shape!=GuardianLoadoutObservation.Result.MATCH
                ||GuardianLoadoutSpec.target(r.dungeon)==null)return false;
            var b=r.binding;
            if (!b.encounterId().matches("[a-f0-9]{32}")||!b.world().equals("minecraft:overworld")
                ||!b.guardian().equals(start.guardian())||!b.pokemon().equals(start.pokemon())
                ||!start.matches(r.entity,r.world)||!b.expires().isAfter(now)
                ||!b.enrolled().equals(start.participants())||b.enrolled().isEmpty()||b.enrolled().size()>2)
                return false;
            boolean capstone=Set.of("whiteout","thunderhead","ashencrown").contains(r.dungeon);
            return (!capstone||b.enrolled().size()==2)
                &&(!r.dungeon.equals("reedglass")||b.enrolled().size()==1);
        }
        boolean available(Reservation r,GuardianEvidence.NativeStart start,Instant now,GuardianLoadoutObservation.Result shape){
            if(!valid(r,start,now,shape))return false;
            expire(now);
            return accepted.size()<128&&!accepted.containsKey(r.binding.guardian())
                &&accepted.values().stream().noneMatch(p->p.binding.encounterId().equals(r.binding.encounterId())
                    ||p.binding.pokemon().equals(r.binding.pokemon()));
        }
        boolean pin(Reservation r,GuardianEvidence.NativeStart start,Instant now,GuardianLoadoutObservation.Result shape){
            if(!available(r,start,now,shape))return false;
            accepted.put(r.binding.guardian(),r);
            return true;
        }
        boolean current(Reservation r,Instant now){
            if(r==null||now==null||r.binding==null)return false;
            expire(now);
            var old=accepted.get(r.binding.guardian());
            return old!=null&&old.same(r);
        }
    }

    private final ReceiptAuthority.ServerView room;
    private final Reservations reservations;
    private final StartFence fence=new StartFence();
    GuardianProposalStartGate(ReceiptAuthority.ServerView room,Reservations reservations){
        this.room=Objects.requireNonNull(room);this.reservations=Objects.requireNonNull(reservations);
    }
    @Override public boolean onServerThread(){return room.onServerThread();}
    @Override public Instant now(){return room.now();}
    @Override public Optional<ReceiptAuthority.Seat> currentSeat(UUID actor){return room.currentSeat(actor);}

    private static GuardianLoadoutObservation.Result nativeShape(Reservation r,GuardianEvidence.NativeStart observed){
        if(r==null||r.binding==null||!(r.entity instanceof PokemonEntity e)||!(r.pokemon instanceof Pokemon mon)
            ||!(r.world instanceof class_3218 world)||!observed.matches(e,world))
            return GuardianLoadoutObservation.Result.UNAVAILABLE;
        try {
            var server=world.method_8503();
            if(!server.method_18854()||!server.method_3860()||!server.method_3828()
                ||server.method_30002()!=world||!class_1937.field_25179.equals(world.method_27983())
                ||world.method_14190(e.method_5667())!=e||e.method_37908()!=world||!e.method_5805()
                ||!e.isUncatchable()||e.isBattleClone()||e.getPokemon()!=mon
                ||!r.binding.guardian().equals(e.method_5667())||!r.binding.pokemon().equals(mon.getUuid())
                ||mon.getOwnerUUID()!=null||mon.isBattleClone()||mon.getOriginalTrainer()!=null)
                return GuardianLoadoutObservation.Result.ENTITY_STATE_MISMATCH;
            return GuardianLoadoutObservation.inspect(r.dungeon,mon);
        } catch(RuntimeException|LinkageError rejected){
            return GuardianLoadoutObservation.Result.UNAVAILABLE;
        }
    }
    @Override public Optional<GuardianEvidence.Binding> activeAtStart(GuardianEvidence.NativeStart start,
                        Predicate<GuardianEvidence.Binding> policy){
        if(!onServerThread()||start==null||policy==null)return Optional.empty();
        var candidate=reservations.current(start.guardian(),start.pokemon()).orElse(null);
        if(candidate==null)return Optional.empty();
        // Check typed exact original native specimen before the existing
        // room delegate is allowed to freeze its late binding.
        var shape=nativeShape(candidate,start);
        var observed=now();
        if(!fence.available(candidate,start,observed,shape))return Optional.empty();
        var delegated=room.activeAtStart(start,b->candidate.binding.equals(b)&&policy.test(b));
        if(delegated.isEmpty()||!candidate.binding.equals(delegated.get())||!policy.test(delegated.get())
            ||!onServerThread()||!candidate.same(reservations.current(start.guardian(),start.pokemon()).orElse(null))
            ||!fence.pin(candidate,start,now(),nativeShape(candidate,start)))return Optional.empty();
        return delegated;
    }
    @Override public Optional<GuardianEvidence.Binding> active(UUID guardian,UUID pokemon){
        if(!onServerThread())return Optional.empty();
        var candidate=reservations.current(guardian,pokemon).orElse(null);
        // A terminal read cannot demand full HP or a still-loaded defeated
        // entity; it must retain exact original reservation object identity.
        return candidate!=null&&candidate.binding!=null&&candidate.binding.guardian().equals(guardian)
            &&candidate.binding.pokemon().equals(pokemon)&&fence.current(candidate,now())
            ?room.active(guardian,pokemon).filter(candidate.binding::equals)
            :Optional.empty();
    }
}
