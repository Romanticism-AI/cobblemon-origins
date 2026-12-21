package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.PrivateAuthenticatedSessionLedger.*;
public final class PrivateAuthenticatedSessionLedgerTest{
    private static void ok(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] ignored)throws Exception{
        var s=new Snapshot(new Object(),new Object(),new Object(),new Object(),UUID.randomUUID(),new Object());var evidence=new Object();
        var ledger=new PrivateAuthenticatedSessionLedger(true);
        ok(new PrivateAuthenticatedSessionLedger(false).join(s,evidence)==null);
        var session=ledger.join(s,evidence);ok(session!=null&&ledger.current(s)==session&&ledger.join(s,evidence)==session);
        var receiptId=session.receiptSession();ok(receiptId!=null&&!receiptId.equals(s.account())&&receiptId.equals(ledger.current(s).receiptSession()));
        var gate=new Object();ok(ledger.claimGate(session,gate)&&ledger.claimGate(session,gate)&&!ledger.claimGate(session,new Object())&&ledger.exclusiveGate(session,gate));
        var impostor=new Snapshot(s.server(),s.world(),new Object(),new Object(),s.account(),s.nativeProfile());
        ok(ledger.join(impostor,new Object())==null&&ledger.current(impostor)==null&&ledger.current(s)==session);
        var offthread=new java.util.concurrent.atomic.AtomicBoolean(false);
        Thread.ofPlatform().start(()->offthread.set(ledger.current(s)==null&&!ledger.claimGate(session,new Object()))).join();ok(offthread.get());
        ledger.invalidateActor(s.account(),s.actor());ok(ledger.current(s)==null&&!ledger.exclusiveGate(session,gate)&&ledger.join(s,new Object())==null);
        var respawn=new Snapshot(s.server(),s.world(),new Object(),s.connection(),s.account(),new Object());
        var life=ledger.transition(Transition.RESPAWN,s.actor(),s.world(),respawn,new Object());
        ok(life!=null&&life!=session&&life.login()==session.login()&&life.life()!=session.life()&&ledger.current(respawn)==life&&!ledger.exclusiveGate(session,gate));
        ok(!life.receiptSession().equals(receiptId)&&ledger.current(respawn).receiptSession().equals(life.receiptSession()));
        var newGate=new Object();ok(ledger.claimGate(life,newGate));ledger.retireGate(life,newGate);ok(!ledger.exclusiveGate(life,newGate)&&!ledger.claimGate(life,new Object()));
        var worldMove=new Snapshot(s.server(),new Object(),respawn.actor(),s.connection(),s.account(),respawn.nativeProfile());
        var worldLife=ledger.transition(Transition.WORLD_CHANGE,respawn.actor(),respawn.world(),worldMove,new Object());
        ok(worldLife!=null&&worldLife.login()==life.login()&&worldLife.life()!=life.life()&&ledger.current(worldMove)==worldLife);
        ok(!worldLife.receiptSession().equals(life.receiptSession()));
        ok(ledger.disconnectConnection(s.connection(),new Object())&&ledger.current(worldMove)==null&&ledger.join(worldMove,new Object())==null);
        var relog=new Snapshot(s.server(),s.world(),new Object(),new Object(),s.account(),new Object());
        var fresh=ledger.join(relog,new Object());ok(fresh!=null&&fresh.login()!=session.login()&&ledger.current(relog)==fresh);
        ok(!fresh.receiptSession().equals(receiptId)&&!fresh.receiptSession().equals(worldLife.receiptSession()));
        System.out.println("PASS private authenticated lifecycle ledger exact join, single gate, impostor/replay, respawn/world rebind and disconnect retirement");
    }
}
