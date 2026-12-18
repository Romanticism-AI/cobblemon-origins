package origins.fishing;

import net.minecraft.class_1536;
import net.minecraft.class_1937;
import net.minecraft.class_1297;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Typed caller draft. No initializer, listener, mixin registration, command or insertion. */
final class FrostpineReelSettlement {
    interface Host {
        /** Server-owned active exact rod-use frame, independently certified to have reached
         * the admitted private Articuno reel ingress. Must reject offline/synthetic actors,
         * exempt anglers and scope changes. This authorization must not require a live float
         * link AFTER successful discard; it verifies the same original frame and participant. */
        boolean verifiedFrame(Object frame,class_3222 owner,class_3218 world,class_1536 original);
        /** Future host durability contract, keyed by exact original world/bobber across reloads;
         * unknown/ambiguous/unavailable storage must decline. Never a packet assertion. */
        boolean burnOnce(Object frame,class_3222 owner,class_3218 world,class_1536 original);
    }
    final class PreparedCall implements ReelSettlement.Port {
        private final Object frame;
        private final class_3222 owner;
        private final class_3218 world;
        private final class_1536 original;
        private PreparedCall(Object frame,class_3222 owner,class_3218 world,class_1536 original) {
            this.frame=frame; this.owner=owner; this.world=world; this.original=original;
        }
        ReelSettlement.Result settle() { return seam.settle(this); }
        boolean consume(ReelSettlement.Token token) { return seam.consume(token,this); }
        F005ManagedHandoff.Status offer(ReelSettlement.Token token,F005ManagedHandoff handoff,F005ManagedHandoff.Gateway gateway) {
            return handoff.complete(seam,token,this,gateway);
        }

        @Override public ReelSettlement.Read read() {
            if(!serverContext() || original==null) return null;
            var server=world.method_8503();
            var key=new ReelSettlement.Key(server,world,owner,original,frame,server.method_3780(),
                    owner.method_5667(),original.method_5667());
            boolean own=original.method_6947()==owner;
            boolean removed=original.method_31481()
                && original.method_35049()==class_1297.class_5529.field_26999;
            var linked=owner.field_7513;
            return new ReelSettlement.Read(key,own,removed,linked==original,linked==null,
                own && !original.method_31481() && linked==original ? FrostpineNativeBite.readCurrent(owner,original)
                    : FrostpineBiteState.UNKNOWN);
        }
        @Override public boolean authorized(ReelSettlement.Key key) {
            return serverContext() && host.verifiedFrame(frame,owner,world,original);
        }
        @Override public ReelSettlement.Planned plan(ReelSettlement.Key key) {
            var readiness=FrostpinePsyduckReadiness.candidateOnly(true,
                (p,w,b)->p==owner && w==world && b==original && authorized(key));
            return PsyduckPlacementGate.Status.PREPARED_NOT_SETTLED.name().equals(readiness.inspect(owner,world,original))
                ? new ReelSettlement.Planned(key) : null;
        }
        @Override public boolean burn(ReelSettlement.Key key) {
            return serverContext() && host.burnOnce(frame,owner,world,original);
        }
        @Override public void discardOriginal() { original.method_31472(); }
        private boolean serverContext() {
            return host!=null && frame!=null && owner!=null && world!=null && original!=null
                && world.method_8503().method_18854() && world.method_8503().method_3860()
                && world.method_8503().method_3828() && owner.method_5805()
                && owner.field_13974.method_14257().method_8379()==2
                && world.method_27983().equals(class_1937.field_25179)
                && owner.method_37908()==world && original.method_37908()==world;
        }
    }
    private final Host host;
    private final ReelSettlement seam;
    private FrostpineReelSettlement(boolean armed,Host host) {
        this.host=armed?java.util.Objects.requireNonNull(host):null;
        this.seam=new ReelSettlement(armed,4);
    }
    static FrostpineReelSettlement candidateOnly(boolean armed,Host host) { return new FrostpineReelSettlement(armed,host); }
    PreparedCall prepare(Object frame,class_3222 owner,class_3218 world,class_1536 original) {
        return new PreparedCall(frame,owner,world,original);
    }
}
