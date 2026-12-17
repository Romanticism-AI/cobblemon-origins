package origins.fishing;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import static origins.fishing.ReelSettlement.Status.*;

final class ReelSettlementTest {
    static final FrostpineBiteState READY=FrostpineBiteState.READY_TO_REEL;
    static final FrostpineBiteState WAIT=FrostpineBiteState.WAITING;
    static final class Handle implements ReelSettlement.Port {
        Set<UUID> ledger=new HashSet<>();
        Object server=new Object(),world=new Object(),player=new Object(),hook=new Object(),frame=new Object();
        UUID actor=UUID.randomUUID(), bobber=UUID.randomUUID();
        long tick=200;
        boolean exact=true, removed=false, original=true, clear=false, allow=true, plan=true;
        boolean failDiscard=false, throwDiscard=false, swappedLink=false, wrongWorld=false,
            expiresInPlan=false, expiresInBurn=false, foreignPlan=false, revokedAfter=false;
        int burns,discards;
        FrostpineBiteState bite=READY;
        ReelSettlement.Key key() { return new ReelSettlement.Key(server,world,player,hook,frame,tick,actor,bobber); }
        @Override public ReelSettlement.Read read() { return new ReelSettlement.Read(key(),exact,removed,original,clear,bite); }
        @Override public boolean authorized(ReelSettlement.Key k) { return allow && (!revokedAfter || !removed); }
        @Override public ReelSettlement.Planned plan(ReelSettlement.Key k) {
            if(!plan) return null;
            if(expiresInPlan) tick++;
            if(foreignPlan) return new ReelSettlement.Planned(new ReelSettlement.Key(server,world,new Object(),hook,frame,tick,actor,bobber));
            return new ReelSettlement.Planned(k);
        }
        @Override public boolean burn(ReelSettlement.Key k) { burns++; if(expiresInBurn) bite=WAIT; return ledger.add(bobber); }
        @Override public void discardOriginal() {
            discards++;
            if(throwDiscard) throw new IllegalStateException();
            if(failDiscard) return;
            removed=true; original=false; clear=!swappedLink;
            if(wrongWorld) world=new Object();
        }
    }
    static ReelSettlement conn() { return new ReelSettlement(true,1); }
    static void need(boolean ok,String cause) { if(!ok) throw new AssertionError(cause); }
    static void state(ReelSettlement.Result r,ReelSettlement.Status s,boolean cancel) {
        need(r.status()==s && r.cancelVanilla()==cancel && (r.token()!=null)==(s==SETTLED_NO_LOOT),s+" got "+r);
    }
    public static void main(String[] args) {
        var h=new Handle();
        state(new ReelSettlement(false,1).settle(h),OFF,false);
        need(h.burns==0 && h.discards==0,"OFF did not read or mutate");
        h.exact=false; state(conn().settle(h),WRONG_BINDING,false);
        h.exact=true; h.original=false; state(conn().settle(h),WRONG_BINDING,false);
        h.original=true; h.bite=WAIT; state(conn().settle(h),NOT_READY,false);
        h.bite=FrostpineBiteState.UNKNOWN; state(conn().settle(h),NOT_READY,false);
        h.bite=READY; h.allow=false; state(conn().settle(h),AUTHORITY_REFUSED,false);
        h.allow=true; h.plan=false; state(conn().settle(h),PLACEMENT_REFUSED,false);
        h.plan=true; h.foreignPlan=true; state(conn().settle(h),PLACEMENT_REFUSED,false);
        h.foreignPlan=false; h.expiresInPlan=true; state(conn().settle(h),EXPIRED,false);
        need(h.burns==0 && h.discards==0,"pre-refused requests altered float or ledger");

        h=new Handle(); h.expiresInBurn=true;
        state(conn().settle(h),EXPIRED,true);
        need(h.burns==1 && h.discards==0,"expired bite must not be discarded after burn");
        h=new Handle(); h.failDiscard=true;
        var s=conn(); state(s.settle(h),DISCARD_FAILED,true);
        state(s.settle(h),DUPLICATE_OR_LEDGER_REFUSED,true);
        state(conn().settle(h),DUPLICATE_OR_LEDGER_REFUSED,true);
        need(h.discards==1,"retry or reload performed duplicate discard");
        h=new Handle(); h.throwDiscard=true; state(conn().settle(h),DISCARD_FAILED,true);
        h=new Handle(); h.swappedLink=true; state(conn().settle(h),DISCARD_FAILED,true);
        h=new Handle(); h.wrongWorld=true; state(conn().settle(h),POST_MISMATCH,true);
        h=new Handle(); h.revokedAfter=true; state(conn().settle(h),POST_MISMATCH,true);

        h=new Handle(); s=conn();
        var done=s.settle(h);
        state(done,SETTLED_NO_LOOT,true);
        need(h.discards==1 && h.removed && h.clear,"positive must actually discard and clear");
        need(!conn().consume(done.token(),h),"other adapter accepted prior token");
        need(s.consume(done.token(),h) && !s.consume(done.token(),h),"one-shot positive failed");
        state(s.settle(h),WRONG_BINDING,false);
        h.bobber=UUID.randomUUID(); h.hook=new Object(); h.original=true; h.clear=false; h.removed=false;
        state(s.settle(h),FULL,true);
        h.tick++; done=s.settle(h); state(done,SETTLED_NO_LOOT,true);
        h.tick++; need(!s.consume(done.token(),h),"next-tick token accepted");
        h=new Handle(); s=conn(); done=s.settle(h); h.frame=new Object();
        need(!s.consume(done.token(),h),"foreign callback frame accepted");
        h=new Handle(); s=conn(); done=s.settle(h); h.actor=UUID.randomUUID();
        need(!s.consume(done.token(),h),"identity mutation accepted");
        System.out.println("PASS: OFF, foreign owner/link, WAIT/unknown/expired, host refusal, foreign/no placement, same-turn and reload duplicate, failure/throw/replaced link, changed world/admission, exact one-shot, max/next-tick and foreign token controls");
    }
}
