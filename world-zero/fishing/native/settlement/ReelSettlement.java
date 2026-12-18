package origins.fishing;

import java.util.HashSet;
import java.util.Objects;
import java.util.Set;
import java.util.UUID;

/** Internal, same-turn no-loot settlement seam; no public or native registration. */
final class ReelSettlement {
    enum Status { OFF, WRONG_BINDING, NOT_READY, AUTHORITY_REFUSED, PLACEMENT_REFUSED,
        DUPLICATE_OR_LEDGER_REFUSED, FULL, EXPIRED, DISCARD_FAILED, POST_MISMATCH, SETTLED_NO_LOOT }
    /** Object identities are native instance identities, not serializable request assertions. */
    record Key(Object server,Object world,Object player,Object hook,Object frame,long tick,UUID actor,UUID bobber) {
        Key { Objects.requireNonNull(server); Objects.requireNonNull(world); Objects.requireNonNull(player);
            Objects.requireNonNull(hook); Objects.requireNonNull(frame); Objects.requireNonNull(actor); Objects.requireNonNull(bobber); }
        boolean same(Key k) {
            return k!=null && server==k.server && world==k.world && player==k.player && hook==k.hook
                && frame==k.frame && tick==k.tick && actor.equals(k.actor) && bobber.equals(k.bobber);
        }
    }
    record Read(Key key,boolean exactOwner,boolean removed,boolean originalLink,boolean linkClear,
                FrostpineBiteState bite) {
        boolean ready(Key expected) {
            return expected.same(key) && exactOwner && originalLink && !removed && !linkClear
                && bite==FrostpineBiteState.READY_TO_REEL;
        }
        boolean discarded(Key expected) {
            return expected.same(key) && exactOwner && removed && linkClear && !originalLink;
        }
    }
    record Planned(Key key) {}
    interface Port {
        /** Re-read actual native state. READY is only valid before mutation. */
        Read read();
        /** Current frame, scope and admitted original player; must still work after link removal. */
        boolean authorized(Key key);
        /** Site witness is minted by the native placement implementation, not by a client. */
        Planned plan(Key key);
        /** Must return true exactly once across adapter reloads for this world/hook; burns on failure too. */
        boolean burn(Key key);
        void discardOriginal();
    }
    record Result(Status status, boolean cancelVanilla, Token token) {}
    static final class Token {
        private final ReelSettlement issuer;
        private final Key key;
        private boolean consumed;
        private Token(ReelSettlement issuer,Key key) { this.issuer=issuer; this.key=key; }
    }
    private final boolean enabled;
    private final int maximum;
    private final Set<UUID> claimedThisTurn=new HashSet<>();
    private long tick=-1;
    private Object server;
    ReelSettlement(boolean enabled,int maximum) {
        if(maximum<1 || maximum>64) throw new IllegalArgumentException("bounded per-turn claims");
        this.enabled=enabled;
        this.maximum=maximum;
    }
    synchronized Result settle(Port port) {
        if(!enabled) return result(Status.OFF,false);
        boolean cancellation=false;
        try {
            var initial=port.read();
            if(initial==null || initial.key()==null || !initial.exactOwner() || !initial.originalLink())
                return result(Status.WRONG_BINDING,false);
            var key=initial.key();
            if(!initial.ready(key)) return result(Status.NOT_READY,false);
            if(!port.authorized(key)) return result(Status.AUTHORITY_REFUSED,false);
            var plan=port.plan(key);
            if(plan==null || !key.same(plan.key())) return result(Status.PLACEMENT_REFUSED,false);
            if(key.tick()<0 || (server!=null && server!=key.server()) || key.tick()<tick)
                return result(Status.EXPIRED,false);
            if(key.tick()!=tick) { tick=key.tick(); claimedThisTurn.clear(); }
            server=key.server();
            if(claimedThisTurn.contains(key.bobber())) return result(Status.DUPLICATE_OR_LEDGER_REFUSED,true);
            if(claimedThisTurn.size()>=maximum) return result(Status.FULL,true);
            // Recheck real READY after completing the read-only geometry witness.
            var check=port.read();
            if(check==null || !check.ready(key) || !port.authorized(key)) return result(Status.EXPIRED,false);
            claimedThisTurn.add(key.bobber());
            cancellation=true; // never fall through to Vanilla retrieval after the exact local claim has begun
            if(!port.burn(key)) return result(Status.DUPLICATE_OR_LEDGER_REFUSED,true);
            // The durable host claim may take time or revoke an admission: re-read again before discard.
            if(!port.authorized(key)) return result(Status.EXPIRED,true);
            check=port.read();
            if(check==null || !check.ready(key)) return result(Status.EXPIRED,true);
            port.discardOriginal();
            var after=port.read();
            if(after==null || !key.same(after.key())) return result(Status.POST_MISMATCH,true);
            if(!after.removed() || !after.linkClear()) return result(Status.DISCARD_FAILED,true);
            if(!after.discarded(key) || !port.authorized(key)) return result(Status.POST_MISMATCH,true);
            return new Result(Status.SETTLED_NO_LOOT,true,new Token(this,key));
        } catch(RuntimeException | LinkageError failed) {
            return result(cancellation?Status.DISCARD_FAILED:Status.AUTHORITY_REFUSED,cancellation);
        }
    }
    /** Once, same exact server callback frame and identity; no runtime side effects. */
    synchronized boolean consume(Token token,Port port) { return consumeExact(token,port)!=null; }

    /** Same one-shot rules as consume; relay only the exact key verified from the token. */
    synchronized Key consumeExact(Token token,Port port) {
        if(!enabled || token==null || token.issuer!=this || token.consumed) return null;
        token.consumed=true;
        try {
            var value=port.read();
            return value!=null && value.discarded(token.key) && port.authorized(token.key)
                && tick==token.key.tick() && server==token.key.server()?token.key:null;
        } catch(RuntimeException | LinkageError unavailable) { return null; }
    }
    private static Result result(Status status,boolean cancel) { return new Result(status,cancel,null); }
}
