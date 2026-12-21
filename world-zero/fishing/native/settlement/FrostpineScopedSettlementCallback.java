package origins.fishing;

import java.lang.reflect.Field;
import java.util.Objects;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.minecraft.class_1268;
import net.minecraft.class_1271;
import net.minecraft.class_1536;
import net.minecraft.class_1657;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_1937;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Unregistered, no-award callback prototype. Never construct without private host authority. */
final class FrostpineScopedSettlementCallback implements UseItemCallback {
    interface PrivateHost {
        // Certifies reviewed world hash, active private lease, owned session, realm, and stance.
        // Must still certify this original frame after exact discard; never trust a packet nonce.
        boolean allows(class_3222 player, class_3218 world, class_1536 original);
        // Durable one-shot world/bobber claim. Failure (including uncertainty) must decline.
        boolean burnOnce(class_3222 player, class_3218 world, class_1536 original);
    }

    private record Frame(class_3222 owner, class_3218 world, class_1536 hook, class_1268 hand,
                         class_1799 rod, long tick) { }
    interface ManagedHost extends PrivateHost {
        /** For this lane burnOnce must use an already worker-committed reservation;
         * never run the unwired synchronous filesystem primitive on the game thread. */
        @Override boolean burnOnce(class_3222 player,class_3218 world,class_1536 original);
        /** Nonblocking take-once of a durable exclusive reservation of the site and exact float.
         * A single transaction must fence both the world site cooldown and the durable float burn. */
        F005ManagedHandoff.Reservation takeCommittedMeltwaterLease(class_3222 owner,class_3218 world,
            class_1536 original,long tick);
        /** This is a same-frame delivery to a private authority service, not a spawn outcome. */
        void onMeltwaterAuthorization(class_3222 owner,class_3218 world,class_1536 original,
            F005ManagedHandoff.Reservation reservation);
    }
    private final Field connection;
    private final PrivateHost host;
    private final FrostpineReelSettlement settlement;
    private final ManagedHost encounterHost;
    private final F005ManagedHandoff handoff;
    private final MeltwaterF005Spawn spawn;
    private Frame active;

    private FrostpineScopedSettlementCallback(PrivateHost host, Field connection,ManagedHost encounterHost,MeltwaterF005Spawn spawn) {
        this.host=host;
        this.spawn=spawn;
        this.connection=connection;
        this.encounterHost=encounterHost;
        this.handoff=new F005ManagedHandoff(encounterHost!=null);
        settlement=FrostpineReelSettlement.candidateOnly(true,new FrostpineReelSettlement.Host() {
            @Override public boolean verifiedFrame(Object frame,class_3222 owner,class_3218 world,class_1536 hook) {
                return frame==active && active!=null && active.owner()==owner && active.world()==world
                    && active.hook()==hook && scope(active);
            }
            @Override public boolean burnOnce(Object frame,class_3222 owner,class_3218 world,class_1536 hook) {
                return verifiedFrame(frame,owner,world,hook) && host.burnOnce(owner,world,hook);
            }
        });
    }
    static UseItemCallback candidateOnly(boolean armed, PrivateHost host) throws ReflectiveOperationException {
        if(!armed) return (actor,world,hand)->class_1271.method_22430(actor.method_5998(hand));
        return new FrostpineScopedSettlementCallback(Objects.requireNonNull(host),
                                                    FabricFrostpineReel.exactConnectionField(),null,null);
    }
    static UseItemCallback managedCandidateOnly(boolean armed,ManagedHost host) throws ReflectiveOperationException {
        if(!armed) return candidateOnly(false,null);
        return new FrostpineScopedSettlementCallback(Objects.requireNonNull(host),
                                                     FabricFrostpineReel.exactConnectionField(),host,null);
    }
    static UseItemCallback managedSpawnCandidateOnly(boolean armed,ManagedHost host,MeltwaterF005Spawn spawn)
            throws ReflectiveOperationException {
        if(!armed) return candidateOnly(false,null);
        return new FrostpineScopedSettlementCallback(Objects.requireNonNull(host),
            FabricFrostpineReel.exactConnectionField(),host,Objects.requireNonNull(spawn));
    }
    private F005ManagedHandoff.Gateway gateway(Frame frame) {
        return new F005ManagedHandoff.Gateway() {
            @Override public boolean canOffer(ReelSettlement.Key key) {
                return key.frame()==frame && frame==active && scope(frame)
                    && FrostpinePsyduckReadiness.placementStillClear(frame.world());
            }
            @Override public F005ManagedHandoff.Reservation takePreviouslyCommitted(ReelSettlement.Key key) {
                return encounterHost.takeCommittedMeltwaterLease(frame.owner(),frame.world(),frame.hook(),frame.tick());
            }
            @Override public void offerExact(F005ManagedHandoff.Offer offer) {
                if(spawn!=null) spawn.accept(offer);
                else F005ManagedHandoff.Gateway.super.offerExact(offer);
            }
            @Override public void offer(ReelSettlement.Key key,F005ManagedHandoff.Reservation lease) {
                encounterHost.onMeltwaterAuthorization(frame.owner(),frame.world(),frame.hook(),lease);
            }
        };
    }
    private static FrostpineReelGate.Cell cell(class_1536 hook) {
        return new FrostpineReelGate.Cell((int)Math.floor(hook.method_23317()),
                   (int)Math.floor(hook.method_23318()),(int)Math.floor(hook.method_23321()));
    }
    private boolean scope(Frame f) {
        try {
            return f.owner().method_37908()==f.world() && f.hook().method_37908()==f.world()
                && f.tick()==f.world().method_8503().method_3780()
                && f.owner().method_5998(f.hand())==f.rod() && f.rod().method_31574(class_1802.field_8378)
                && f.world().method_27983().equals(class_1937.field_25179)
                && FabricFrostpineReel.onAuthenticatedAdventure(connection,f.owner(),f.world())
                && FrostpineReelGate.POOL.stream().allMatch(p->FabricFrostpineReel.stillWater(f.world(),p))
                && host.allows(f.owner(),f.world(),f.hook());
        } catch(IllegalAccessException | RuntimeException | LinkageError refused) { return false; }
    }
    @Override public class_1271<class_1799> interact(class_1657 actor,class_1937 world,class_1268 hand) {
        var stack=actor.method_5998(hand);
        var pass=class_1271.method_22430(stack);
        if(!(actor instanceof class_3222 owner) || !(world instanceof class_3218 level)
                || !level.method_8503().method_18854() || active!=null
                || owner.method_37908()!=level || !stack.method_31574(class_1802.field_8378)) return pass;
        var hook=owner.field_7513;
        if(hook==null || hook.method_37908()!=level || hook.method_31481() || hook.method_6947()!=owner
                || hook.method_26957()!=null || !hook.method_5799()
                || !FrostpineReelGate.POOL.contains(cell(hook))
                || FrostpineNativeBite.readCurrent(owner,hook)!=FrostpineBiteState.READY_TO_REEL) return pass;
        var frame=new Frame(owner,level,hook,hand,stack,level.method_8503().method_3780());
        if(!scope(frame)) return pass;
        // A consumed one-shot is not a retry and cannot fall through to Vanilla fish payout.
        if(spawn!=null&&!spawn.available(level)) return class_1271.method_22431(stack);
        active=frame;
        try {
            var prepared=settlement.prepare(frame,owner,level,hook);
            var result=prepared.settle();
            // Remain cancelled after any consumed/uncertain post-claim result, even when the
            // optional private authority refused. Original suppression-only behavior stays intact.
            if(result.token()!=null) {
                if(encounterHost==null) prepared.consume(result.token());
                else prepared.offer(result.token(),handoff,gateway(frame));
            }
            // A legally admitted managed READY float must never pay Vanilla fish merely because
            // a prior native specimen is still present after restart or placement is refused.
            // The historical provider retains its original behavior.
            return result.cancelVanilla()||(spawn!=null&&spawn.pacedPolicy())?class_1271.method_22431(stack):pass;
        } finally { active=null; }
    }
}
