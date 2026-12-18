package origins.gustbreak;

import java.util.Objects;
import static origins.gustbreak.GustbreakBehavior.*;

/** A next action, not an attack target, reward, scheduler or stored player effect. */
final class BasaltRefugePolicy {
    enum Action { NONE, WARN, RETURN_STEP }
    enum Phase { READY, WATCHING, NEED_RETREAT }
    private final boolean armed;
    private Lease current;
    private boolean terminalRevocation;
    private long last=-1;
    private int watch,withdraw;
    private Phase phase=Phase.READY;

    BasaltRefugePolicy(boolean armed) {this.armed=armed;}

    static boolean same(Lease a,Lease b) {
        return a!=null && b!=null && a.instance()==b.instance() &&
            a.leaseIdentity()==b.leaseIdentity() && Objects.equals(a.actor(),b.actor()) &&
            Objects.equals(a.specimen(),b.specimen()) && a.site()==b.site() && a.deadline()==b.deadline();
    }
    private static boolean validDistance(double d) {return Double.isFinite(d)&&d>=0;}
    static boolean eligible(Lease a,Read r) {
        return a!=null && r!=null && a.site()==Site.BASALT_SHOULDER &&
            a.instance()!=null && a.leaseIdentity()!=null && a.actor()!=null && a.specimen()!=null &&
            r.tick()>=0 && r.tick()<=a.deadline() && a.deadline()-r.tick()<=240 &&
            r.authorized() && r.actorAlive() && r.specimenAlive() && !r.owned() && !r.inBattle() &&
            r.loadedClearBed() && validDistance(r.actorToSpecimen()) && validDistance(r.actorToBed()) &&
            validDistance(r.specimenToBed()) && r.actorToBed()<=16 && r.specimenToBed()<=6;
    }
    void revoke() {
        // A gap, changed owner, battle, lost host or missing frame cannot
        // preserve old pressure. A renewed approach first requires retreat.
        phase=Phase.NEED_RETREAT;watch=withdraw=0;
    }
    boolean revokeLease(Lease lease) {
        if(!same(current,lease))return false;
        revoke();terminalRevocation=true;return true;
    }
    Action read(Lease lease,Read r,boolean mobCanSee,boolean canReturn) {
        if(!armed || r==null || lease==null || lease.site()!=Site.BASALT_SHOULDER || r.tick()<0)
            return Action.NONE;
        if(terminalRevocation && same(current,lease))return Action.NONE;
        if(current!=null && !same(current,lease)) {
            if(r.tick()<=current.deadline())return Action.NONE;
            if(r.tick()<=last || !eligible(lease,r))return Action.NONE;
            revoke();
            current=null;terminalRevocation=false;
        }
        if(r.tick()<=last)return Action.NONE;
        if(current!=null && last>=0 && r.tick()!=last+1)revoke();
        last=r.tick();
        if(!eligible(lease,r)){revoke();return Action.NONE;}
        current=lease;
        boolean visible=r.visible()&&mobCanSee;
        boolean near=visible && r.actorToSpecimen()<=5;
        boolean physicallyRetreated=r.actorToSpecimen()>=8 || r.actorToBed()>=10;
        if(phase==Phase.NEED_RETREAT) {
            if(physicallyRetreated) {
                if(++withdraw>=5){phase=Phase.READY;watch=withdraw=0;}
                if(canReturn && r.specimenToBed()>=1)return Action.RETURN_STEP;
            } else withdraw=0;
            return Action.NONE;
        }
        if(phase==Phase.READY) {
            if(near){phase=Phase.WATCHING;watch=0;return Action.WARN;}
            return Action.NONE;
        }
        if(!near) {
            revoke();
            // A corner/visibility break alone is not proof of retreat.
            if(!physicallyRetreated)return Action.NONE;
            withdraw=1;
            return canReturn && r.specimenToBed()>=1?Action.RETURN_STEP:Action.NONE;
        }
        if(++watch>=40) {
            revoke();
            return canReturn && r.specimenToBed()>=1?Action.RETURN_STEP:Action.NONE;
        }
        return Action.NONE;
    }
}
