package origins.fishing;

import java.util.UUID;
import static origins.fishing.ReelSettlementTest.need;

final class MeltwaterReadyWindowTest {
    private static final UUID DEPLOY=new UUID(1,1),JOIN=new UUID(2,1),PLAYER=new UUID(3,1),FLOAT=new UUID(4,1);
    public static void main(String[] args) {
        var gate=new MeltwaterReadyWindow();
        var world=new Object(); var player=new Object(); var old=new Object(); var fresh=new Object();
        need(gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,100,0)==null,"no READY");
        var first=gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,100,30);
        need(first!=null&&first.lastTick()==129&&gate.tryRequest(frame->true)&&!gate.tryRequest(frame->true),"first READY request only");
        need(gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,100,30)==first,"exact same frame instance before click");
        var second=gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,101,30);
        need(second!=first&&first.still(second)&&second.lastTick()==129&&!gate.tryRequest(frame->true),"tick ordering cannot extend native deadline");
        need(gate.sample(DEPLOY,world,player,fresh,JOIN,PLAYER,new UUID(4,2),101,25)==null,"same tick hook replacement revoked");
        need(gate.sample(DEPLOY,world,player,fresh,JOIN,PLAYER,new UUID(4,2),101,25)==null,
            "repeated callback cannot reopen a revoked tick");
        var newer=gate.sample(DEPLOY,world,player,fresh,JOIN,PLAYER,new UUID(4,2),102,24);
        need(newer!=null&&gate.tryRequest(frame->true),"new exact observed hook next tick");
        gate.revoke();
        need(gate.sample(DEPLOY,world,player,fresh,JOIN,PLAYER,new UUID(4,2),102,24)==null,
            "same-tick callback after explicit revoke cannot publish");
        var reopened=gate.sample(DEPLOY,world,player,fresh,JOIN,PLAYER,new UUID(4,2),103,23);
        need(reopened!=null&&reopened.sameNative(newer)&&!newer.still(reopened)&&gate.tryRequest(frame->true),
            "fresh READY window with same actor/hook cannot inherit the old worker grant");
        need(gate.sample(DEPLOY,world,player,fresh,JOIN,PLAYER,new UUID(4,2),126,1)==null,"expired original deadline");
        need(gate.sample(DEPLOY,world,player,fresh,JOIN,PLAYER,new UUID(4,2),126,1)==null,"expired tick cannot rearm");
        var next=gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,127,20);
        need(next!=null,"fresh frame prior to proof loss");
        gate.revokeAt(128);
        need(gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,128,19)==null,
            "real native tick of lost proof is fenced even when last positive sample was earlier");
        need(gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,129,18)!=null,"fresh later native sample");
        need(gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,130,0)==null
            &&gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,130,12)==null,
            "invalid sampled countdown also fences its native observation tick");
        gate.revoke();
        need(!gate.tryRequest(frame->true),"logout or disarm revoked current authority");
        need(gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,130,41)==null,"invalid native window");
        // Buffer still occupied by the previous hook on the first authoritative tick.
        var busyGate=new MeltwaterReadyWindow();
        var debut=busyGate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,180,3);
        var attempted=new java.util.ArrayList<PrivateMeltwaterLeaseService.Frame>();
        need(!busyGate.tryRequest(frame->{ attempted.add(frame); return false; }),"busy buffer refused");
        need(!busyGate.tryRequest(frame->{ throw new AssertionError("retried same tick"); }),"one attempt per native frame");
        var retry=busyGate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,181,2);
        need(retry!=null&&retry!=debut&&retry.readyWindow()==debut.readyWindow()&&retry.lastTick()==182,
            "retry must preserve original native window and deadline");
        need(busyGate.tryRequest(frame->{ attempted.add(frame); return true; }),"next observed tick can enqueue");
        need(attempted.equals(java.util.List.of(debut,retry)),"only exact latest frames go to queue");
        busyGate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,182,1);
        need(!busyGate.tryRequest(frame->{ throw new AssertionError("duplicate successful enqueue"); }),"accepted handoff is unique");
        var expiredGate=new MeltwaterReadyWindow();
        expiredGate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,200,1);
        need(!expiredGate.tryRequest(frame->false),"one-tick window may miss a full queue");
        need(expiredGate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,201,1)==null
            &&!expiredGate.tryRequest(frame->{ throw new AssertionError("retried expired window"); }),"no retry past deadline");
        var clockGate=new MeltwaterReadyWindow();
        long saved=1L<<33;
        var original=clockGate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,4,20,saved);
        need(original!=null&&original.worldTick()==saved&&original.tick()==4,"separate long saved clock");
        need(clockGate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,4,20,saved)==original,"both clocks same frame");
        var advanced=clockGate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,5,19,saved+1);
        need(advanced!=null&&original.still(advanced),"unchanged live clock and saved elapsed");
        need(clockGate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,6,18,saved+1)==null,"stalled game time cannot reuse frame");
        need(clockGate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,6,18,saved+2)==null,"cannot rearm a mismatched tick");
        need(clockGate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,7,17,saved)==null,"rollback refused across revoke");
        need(clockGate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,8,16,saved+4)!=null,"new positive observation");
        System.out.println("PASS native countdown bound, same-tick identity, no deadline inflation, one accepted request, bounded next-tick queue retry, same-tick revoke fence, and no reuse across reopened READY windows");
    }
}
