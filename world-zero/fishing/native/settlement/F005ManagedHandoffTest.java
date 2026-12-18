package origins.fishing;

import java.util.UUID;
import static origins.fishing.F005ManagedHandoff.Status.*;
import static origins.fishing.ReelSettlementTest.need;

final class F005ManagedHandoffTest {
    private static final UUID DEPLOYMENT=new UUID(5,600);
    private static final class Host implements F005ManagedHandoff.Gateway {
        boolean open=true,wrong=false,refuse=false,expire=false,throwTake=false,throwOffer=false;
        int takes,offers;
        boolean consumeInside;
        F005ManagedHandoff.Offer escaped;
        @Override public void offerExact(F005ManagedHandoff.Offer original) {
            escaped=original;
            if(consumeInside) need(original.consume()&&!original.consume(),"same-frame offer must be one-use");
            F005ManagedHandoff.Gateway.super.offerExact(original);
        }
        @Override public boolean canOffer(ReelSettlement.Key key) { return open; }
        @Override public F005ManagedHandoff.Reservation takePreviouslyCommitted(ReelSettlement.Key k) {
            takes++;
            if(throwTake) throw new IllegalStateException("uncertain take");
            if(refuse) return null;
            if(expire) open=false;
            return new F005ManagedHandoff.Reservation(DEPLOYMENT,wrong?new UUID(2,2):k.bobber(),
                                                     k.actor(),F005ManagedHandoff.SITE,k.tick());
        }
        @Override public void offer(ReelSettlement.Key k,F005ManagedHandoff.Reservation r) {
            offers++; need(r.same(k),"wrong immutable binding handed off");
            if(throwOffer) throw new IllegalStateException("uncertain consumer");
        }
    }
    private static ReelSettlement.Token paid(ReelSettlement app,ReelSettlementTest.Handle h) {
        var r=app.settle(h);
        need(r.cancelVanilla()&&r.status()==ReelSettlement.Status.SETTLED_NO_LOOT,"must use real settled seam token in model");
        return r.token();
    }
    private static ReelSettlementTest.Handle next(ReelSettlementTest.Handle h,int later) {
        var n=new ReelSettlementTest.Handle(); n.server=h.server; n.world=h.world;
        n.tick=h.tick+later;n.ledger=h.ledger;
        return n;
    }
    public static void main(String[] args) {
        var h=new ReelSettlementTest.Handle(); var app=new ReelSettlement(true,4); var host=new Host();
        var off=new F005ManagedHandoff(false);
        need(off.complete(app,null,h,host)==OFF&&host.takes==0,"OFF must not consult host");
        var handoff=new F005ManagedHandoff(true);
        need(handoff.complete(app,null,h,host)==NOT_SETTLED&&host.offers==0,"plain reel cannot offer");
        host.consumeInside=true;
        var token=paid(app,h);
        need(handoff.complete(app,token,h,host)==PROVIDER_OUTCOME_SEPARATE&&host.takes==1&&host.offers==1,
             "one eligible live frame relays exactly once");
        need(handoff.complete(app,token,h,host)==NOT_SETTLED&&host.offers==1,"same token replay");
        var p=next(h,F005ManagedHandoff.COOLDOWN-1);
        need(handoff.complete(app,paid(app,p),p,host)==COOLDOWN_OR_PENDING&&host.takes==1,"other float cannot bypass site guard");
        host.consumeInside=false;
        p=next(h,F005ManagedHandoff.COOLDOWN);
        need(handoff.complete(app,paid(app,p),p,host)==AUTHORIZATION_OFFERED_NOT_SPAWNED&&host.offers==2,
            "new uniquely committed reservation after cooldown");
        need(!host.escaped.consume()&&!host.escaped.current(),"retaining an unused synchronous offer never conveys authority");
        for(int which=0;which<6;which++) {
            h=new ReelSettlementTest.Handle(); host=new Host(); app=new ReelSettlement(true,4);
            handoff=new F005ManagedHandoff(true); token=paid(app,h);
            switch(which) {
                case 0 -> host.wrong=true;
                case 1 -> host.refuse=true;
                case 2 -> host.expire=true;
                case 3 -> host.throwTake=true;
                case 4 -> host.throwOffer=true;
                default -> h.tick++;
            }
            var verdict=handoff.complete(app,token,h,host);
            var expected=which<2?RESERVATION_REFUSED:which<5?HANDOFF_UNCERTAIN_BURNED:NOT_SETTLED;
            need(verdict==expected,"fail closed "+which+" "+verdict);
            need(handoff.complete(app,token,h,host)==NOT_SETTLED,"failure cannot manufacture a retry");
            need(host.offers==(which==4?1:0),"failed auth reached encounter offer");
        }
        System.out.println("PASS: OFF, no token, exact one-shot, second-float cooldown, fresh lease, foreign/missing lease, changed site, uncertain take/offer, stale tick and burned retry");
    }
}
