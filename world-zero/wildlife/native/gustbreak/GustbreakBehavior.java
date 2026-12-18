package origins.gustbreak;

import java.util.UUID;

/** Server-thread-only candidate. Returns intents, never schedules or directly alters an entity. */
final class GustbreakBehavior {
    enum Site {
        MOSS_LEE(2287.5,136,-830.5,"cobblemon:rattata",7),
        BASALT_SHOULDER(2349.5,167,-835.5,"cobblemon:geodude",8);
        final double x,y,z;
        final String species;
        final int level;
        Site(double x,double y,double z,String species,int level) {
            this.x=x;this.y=y;this.z=z;this.species=species;this.level=level;
        }
    }
    enum Action { NONE, WITHDRAW_TO_BED, WARN_LEASED_PLAYER, RETURN_TO_BED }
    record Lease(Object instance,Object leaseIdentity,UUID actor,UUID specimen,long deadline,Site site) { }
    record Read(long tick,boolean authorized,boolean actorAlive,boolean specimenAlive,
        boolean owned,boolean inBattle,boolean visible,boolean loadedClearBed,
        double actorToSpecimen,double actorToBed,double specimenToBed) { }
    record Intent(Action action,Site site,UUID actor,UUID specimen) { }
    private final boolean armed;
    private final Entry[] states=new Entry[Site.values().length];
    private record Entry(Lease lease,long watched,long last,boolean emitted) { }

    GustbreakBehavior(boolean armed) { this.armed=armed; }
    private static boolean matches(Lease a,Lease b) {
        return a.instance()==b.instance() && a.leaseIdentity()==b.leaseIdentity()
            && a.actor().equals(b.actor()) && a.specimen().equals(b.specimen())
            && a.deadline()==b.deadline() && a.site()==b.site();
    }
    private static boolean distance(double d) {return Double.isFinite(d)&&d>=0;}
    Intent read(Lease lease, Read view) {
        if(!armed || lease==null || view==null || lease.instance()==null || lease.leaseIdentity()==null
                || lease.actor()==null || lease.specimen()==null || lease.site()==null) return null;
        var id=lease.site().ordinal(); var saved=states[id];
        if(saved!=null && view.tick()<saved.last()) return null;
        if(saved!=null && (view.tick()>saved.lease().deadline() || view.tick()-saved.last()>100)) {
            saved=null; states[id]=null;
        }
        // Neither an unauthorized input nor a different live actor can steal or reset a lease.
        if(saved!=null && !matches(lease,saved.lease())) return null;
        if(!view.authorized() || !view.actorAlive() || !view.specimenAlive() || view.owned() || view.inBattle()
                || view.tick()<0 || view.tick()>lease.deadline() || lease.deadline()-view.tick()>240
                || !view.loadedClearBed() || !distance(view.actorToSpecimen()) || !distance(view.actorToBed())
                || !distance(view.specimenToBed()) || view.actorToBed()>14 || view.specimenToBed()>18) {
            states[id]=null; return null;
        }
        boolean near=view.visible() && view.actorToSpecimen()<=5;
        long watched=saved==null?-1:saved.watched();
        boolean emitted=saved!=null&&saved.emitted();
        Action action=Action.NONE;
        if(lease.site()==Site.MOSS_LEE) {
            // No threat, retaliation or forced displacement, even if the actor crowds the refuge.
            if(near && !emitted && view.actorToBed()>4 && view.specimenToBed()>1.5) {
                action=Action.WITHDRAW_TO_BED; emitted=true;
            } else if(!near) emitted=false;
        } else if(view.specimenToBed()>8 && view.actorToBed()>4) {
            if(!emitted) action=Action.RETURN_TO_BED;
            emitted=true;
        } else if(!near) {
            watched=-1;emitted=false;
        } else if(watched<0) {
            watched=view.tick();action=Action.WARN_LEASED_PLAYER;
        } else if(view.tick()-watched>=40 && !emitted && view.actorToBed()>4 && view.specimenToBed()>1.5) {
            action=Action.RETURN_TO_BED;emitted=true;
        }
        states[id]=new Entry(lease,watched,view.tick(),emitted);
        return action==Action.NONE?null:new Intent(action,lease.site(),lease.actor(),lease.specimen());
    }
}
