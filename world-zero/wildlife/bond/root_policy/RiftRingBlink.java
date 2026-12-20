package origins.partybond.root;
import java.util.Objects;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.TideSlidePolicy.*;

/** F007 Rift Ring Blink effect policy. No callback registration or authentication authority. */
final class RiftRingBlink {
    static final int COOLDOWN_TICKS=500;
    enum Outcome { OFF, BUSY, INVALID, REPLAY, NOT_READY, DENIED, BLOCKED, MOVED }
    /** An already verified native equipped instance, not a model ID, tag, name or client packet. */
    record Equipment(Object ring, Object bond, UUID pokemon, boolean verifiedPsychic, boolean exactRiftRing) {
        boolean valid(UUID expected) {
            return ring!=null && bond!=null && expected!=null && expected.equals(pokemon)
                && verifiedPsychic && exactRiftRing;
        }
        boolean same(Equipment o) {
            return o!=null && ring==o.ring && bond==o.bond && Objects.equals(pokemon,o.pokemon)
                && verifiedPsychic==o.verifiedPsychic && exactRiftRing==o.exactRiftRing;
        }
    }
    /** The host must derive Articuno and canMove from live room/admission policy. */
    record Witness(Frame frame, PlayerClass role, Equipment equipment, boolean articuno, boolean canMove, int level) {
        boolean same(Witness o) {
            return o!=null && role==o.role && articuno==o.articuno && canMove==o.canMove && level==o.level
                && equipment.same(o.equipment) && frame.sameCast(o.frame) && frame.read().same(o.frame.read());
        }
    }
    interface Attempt {
        Witness current();
        Ground ground();
        /** Atomic compare-and-commit: independently recheck the same exact witness and path.
         * No immunity, damage, movement-control reset, threat reset, or cooldown write here.
         * False guarantees no movement; thrown failures are treated as ambiguous and disable this lease.
         */
        boolean move(Witness expected, Path path);
    }
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID account;
    private final Thread serverThread=Thread.currentThread();
    private boolean disabled,busy;
    private int lastTick=-1,readyTick;
    private long lastSequence=-1;

    private RiftRingBlink(RootBondPolicy roots,Object server,UUID account) {
        this.roots=roots;this.server=server;this.account=account;
    }
    static RiftRingBlink candidateOnly(boolean enabled,RootBondPolicy roots,Object server,UUID account) {
        if(!enabled)return new RiftRingBlink(null,null,null);
        if(roots==null||server==null||account==null||account.equals(new UUID(0,0)))
            throw new IllegalArgumentException("exact private Blink scope required");
        return new RiftRingBlink(roots,server,account);
    }
    private boolean valid(Witness w,int tick,UUID pokemon) {
        if(w==null||!w.articuno||!w.canMove||w.role!=PlayerClass.MAGE||w.level<2||w.level>10||w.frame==null
            ||!w.frame.valid(tick)||w.equipment==null||!w.equipment.valid(pokemon))return false;
        var read=w.frame.read();
        var result=roots.assess(w.role,tick,pokemon,read,read);
        return read.server()==server&&account.equals(read.account())
            &&"cobblemon:abra".equals(read.species())
            &&result.reason()==Reason.BASE_ELIGIBLE&&"F007".equals(result.family());
    }
    private static Path forward(Witness w,Ground ground) {
        var f=w.frame;
        // Minecraft forward is (-sin(yaw),0,cos(yaw)); the audited flat
        // 4-block back-vector at the opposite yaw is that exact heading.
        var reversed=new Frame(f.read(),f.room(),f.leash(),f.position(),
            (float)(Math.IEEEremainder(f.yaw(),360)+180),f.body());
        return sweep(reversed,Input.BACK,ground);
    }
    Outcome cast(long sequence,int tick,UUID pokemon,Attempt attempt) {
        if(roots==null||disabled||Thread.currentThread()!=serverThread)return Outcome.OFF;
        if(busy)return Outcome.BUSY;
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN_TICKS||attempt==null||pokemon==null)
            return Outcome.INVALID;
        if(sequence<0||sequence<=lastSequence)return Outcome.REPLAY;
        lastTick=tick;
        lastSequence=sequence;
        if(tick<readyTick)return Outcome.NOT_READY;
        busy=true;
        try {
            var a=attempt.current();
            if(!valid(a,tick,pokemon))return Outcome.DENIED;
            var first=forward(a,attempt.ground());
            if(first==null)return Outcome.BLOCKED;
            var b=attempt.current();
            if(!valid(b,tick,pokemon)||!a.same(b))return Outcome.DENIED;
            if(!first.equals(forward(b,attempt.ground())))return Outcome.BLOCKED;
            var c=attempt.current();
            if(!valid(c,tick,pokemon)||!b.same(c))return Outcome.DENIED;
            if(disabled||!attempt.move(c,first))return Outcome.BLOCKED;
            readyTick=tick+COOLDOWN_TICKS;
            return Outcome.MOVED;
        } catch(RuntimeException|LinkageError unknown) {
            disabled=true;
            return Outcome.OFF;
        } finally {
            busy=false;
        }
    }
    void revoke(){if(Thread.currentThread()==serverThread)disabled=true;}
}
