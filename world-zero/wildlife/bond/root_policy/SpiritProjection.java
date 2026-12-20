package origins.partybond.root;

import java.util.IdentityHashMap;
import java.util.Objects;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;

/** Unregistered private policy; its inputs are internal observations, not a trust source. */
final class SpiritProjection {
    static final int MAX_BPS=2500, MAX_AMOUNT=1_000_000_000, MAX_ACTIONS=1024;
    enum Element { NORMAL, FIRE, WATER, ELECTRIC, GRASS, ICE, FIGHTING, POISON, GROUND, FLYING,
                   PSYCHIC, BUG, ROCK, GHOST, DRAGON, DARK, STEEL, FAIRY }
    enum Origin { DIRECT_CLASS_HIT, HEAL, DOT, COUNTER, PROC, OTHER }
    enum TargetKind { CONTROLLED_PVE, PLAYER, UNCONTROLLED }
    enum Result { OFF, ADMISSION, STALE_OR_FOREIGN, OWNERSHIP, BINDING, NOT_DIRECT_PHYSICAL,
                  TARGET, INVALID_AMOUNT, REPLAY, EXHAUSTED, NO_CONVERSION, PROJECTED }

    /** A future host must own these references; no decoding from packets, scores or command tags. */
    record Scope(Object server,Object world,Object instance,Object player,Object session,Object target) {
        boolean valid() {
            return server!=null && world!=null && instance!=null && player!=null && session!=null && target!=null;
        }
        boolean same(Scope s) {
            return s!=null && server==s.server && world==s.world && instance==s.instance
                && player==s.player && session==s.session && target==s.target;
        }
        @Override public String toString() { return "[private Spirit scope]"; }
    }
    /** Only a live host with a native binding registry may attest verifiedElement.
        A species typing/list or eligibility decision alone is insufficient. */
    record Binding(Object identity,Object specimen,UUID id,Element element,int verifiedElementCount,
                   boolean verifiedElement) {
        boolean same(Binding b) {
            return b!=null && identity==b.identity && specimen==b.specimen && Objects.equals(id,b.id)
                && element==b.element && verifiedElementCount==b.verifiedElementCount && verifiedElement==b.verifiedElement;
        }
        @Override public String toString() { return "[private Spirit binding]"; }
    }
    /** The same original pre-mitigation action must be freshly observed at both checkpoints. */
    record Action(Object identity,long sequence,Origin origin,TargetKind targetKind,
                  boolean physicalOnly,int amount) {
        boolean same(Action a) {
            return a!=null && identity==a.identity && sequence==a.sequence && origin==a.origin
                && targetKind==a.targetKind && physicalOnly==a.physicalOnly && amount==a.amount;
        }
        @Override public String toString() { return "[private Spirit action]"; }
    }
    record Readout(Scope scope,int tick,boolean admitted,PlayerClass role,Read ownership,
                   Binding binding,Action action) {}
    /** No payload for denial. A successful payload is accounting only, never a damage callback. */
    record Decision(Result result,Split split) {}
    record Split(int physical,Element element,int elemental) {}
    private final RootBondPolicy root;
    private final Scope scope;
    private final int bps;
    private final Thread ownerThread;
    private final IdentityHashMap<Object,Boolean> used=new IdentityHashMap<>();
    private long lastSequence=-1;
    private int lastTick=-1;

    private SpiritProjection(RootBondPolicy root,Scope scope,int bps) {
        this.root=root; this.scope=scope; this.bps=bps; ownerThread=Thread.currentThread();
    }
    static SpiritProjection candidateOnly(boolean enabled,RootBondPolicy root,Scope scope,int bps) {
        if(!enabled) return new SpiritProjection(null,null,0);
        if(root==null || scope==null || !scope.valid() || bps<1 || bps>MAX_BPS)
            throw new IllegalArgumentException("invalid private Spirit rehearsal configuration");
        return new SpiritProjection(root,scope,bps);
    }
    Decision assess(int currentTick,Readout before,Readout after) {
        if(root==null) return deny(Result.OFF);
        if(Thread.currentThread()!=ownerThread || before==null || after==null
                || !before.admitted || !after.admitted || before.role==null)
            return deny(Result.ADMISSION);
        if(currentTick<0 || currentTick<lastTick || before.tick!=currentTick || after.tick!=currentTick
                || !scope.same(before.scope) || !scope.same(after.scope) || before.role!=after.role
                || !linked(before.ownership) || !linked(after.ownership))
            return deny(Result.STALE_OR_FOREIGN);
        var b=before.binding;
        if(b==null || !b.same(after.binding) || b.identity==null || b.id==null
                || b.specimen==null || b.specimen!=before.ownership.pokemon()
                || b.specimen!=after.ownership.pokemon() || b.element==null
                || b.verifiedElementCount!=1 || !b.verifiedElement)
            return deny(Result.BINDING);
        if(root.assess(before.role,currentTick,b.id,before.ownership,after.ownership).reason()!=Reason.BASE_ELIGIBLE)
            return deny(Result.OWNERSHIP);
        var a=before.action;
        if(a==null || !a.same(after.action) || a.identity==null || a.sequence<0)
            return deny(Result.STALE_OR_FOREIGN);
        if(a.targetKind!=TargetKind.CONTROLLED_PVE) return deny(Result.TARGET);
        if(a.origin!=Origin.DIRECT_CLASS_HIT || !a.physicalOnly) return deny(Result.NOT_DIRECT_PHYSICAL);
        if(a.amount<1 || a.amount>MAX_AMOUNT) return deny(Result.INVALID_AMOUNT);
        if(a.sequence<=lastSequence || used.containsKey(a.identity)) return deny(Result.REPLAY);
        if(used.size()>=MAX_ACTIONS) return deny(Result.EXHAUSTED);
        used.put(a.identity,Boolean.TRUE);
        lastSequence=a.sequence;
        lastTick=currentTick;
        // A valid hit is adjudicated even when integer rounding yields zero.
        int elemental=(int)((long)a.amount*bps/10_000);
        if(elemental==0) return deny(Result.NO_CONVERSION);
        return new Decision(Result.PROJECTED,new Split(a.amount-elemental,b.element,elemental));
    }
    private boolean linked(Read read) {
        return read!=null && scope.server==read.server() && scope.world==read.world()
            && scope.player==read.player() && scope.session==read.session();
    }
    private static Decision deny(Result why) { return new Decision(why,null); }
}
