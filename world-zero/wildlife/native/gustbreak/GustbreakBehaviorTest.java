package origins.gustbreak;

import java.util.UUID;
import static origins.gustbreak.GustbreakBehavior.*;

final class GustbreakBehaviorTest {
    private static final Object DIM=new Object(), LEASE=new Object();
    private static final UUID PLAYER=new UUID(0,1), OTHER=new UUID(0,2), MOB=new UUID(0,3);
    private static Lease lease(Site s) { return new Lease(DIM,LEASE,PLAYER,MOB,180,s); }
    private static Read safe(long tick) {return new Read(tick,true,true,true,false,false,true,true,4,6,2);}
    private static void action(Intent actual,Action expected) {
        if(actual==null || actual.action()!=expected || !actual.actor().equals(PLAYER) || !actual.specimen().equals(MOB))
            throw new AssertionError("unexpected intent "+actual);
    }
    private static void empty(Intent value) { if(value!=null) throw new AssertionError("unexpected "+value); }
    public static void main(String[] args) {
        var rat=lease(Site.MOSS_LEE);var rock=lease(Site.BASALT_SHOULDER);
        empty(new GustbreakBehavior(false).read(rat,safe(10)));
        var p=new GustbreakBehavior(true);
        action(p.read(rat,safe(10)),Action.WITHDRAW_TO_BED);
        empty(p.read(rat,safe(11)));
        action(p.read(rock,safe(10)),Action.WARN_LEASED_PLAYER);
        var other=new Lease(DIM,LEASE,OTHER,MOB,180,Site.BASALT_SHOULDER);
        empty(p.read(other,safe(49)));
        empty(p.read(rock,safe(49)));
        action(p.read(rock,safe(50)),Action.RETURN_TO_BED);
        empty(p.read(rock,safe(51)));
        var moveAway=new Read(52,true,true,true,false,false,true,true,6,8,2);
        empty(p.read(rock,moveAway));
        action(p.read(rock,safe(53)),Action.WARN_LEASED_PLAYER);
        empty(p.read(rock,new Read(54,true,true,true,true,false,true,true,4,6,2)));
        empty(p.read(rock,new Read(55,true,true,true,false,true,true,true,4,6,2)));
        empty(p.read(rock,new Read(56,true,false,true,false,false,true,true,4,6,2)));
        empty(p.read(rock,new Read(57,true,true,false,false,false,true,true,4,6,2)));
        empty(p.read(rock,new Read(58,true,true,true,false,false,true,false,4,6,2)));
        empty(p.read(rock,new Read(59,true,true,true,false,false,true,true,4,6,19)));
        empty(p.read(rat,new Read(60,true,true,true,false,false,true,true,4,3,2)));
        empty(p.read(rock,safe(181))); // expired
        var q=new GustbreakBehavior(true);
        action(q.read(rock,safe(10)),Action.WARN_LEASED_PLAYER);
        empty(q.read(new Lease(new Object(),LEASE,PLAYER,MOB,180,rock.site()),safe(11)));
        empty(q.read(new Lease(DIM,new Object(),PLAYER,MOB,180,rock.site()),safe(11)));
        empty(q.read(rock,safe(9))); // clock rollback
        empty(q.read(rock,new Read(12,false,true,true,false,false,true,true,4,6,2)));
        action(q.read(rock,safe(13)),Action.WARN_LEASED_PLAYER);
        System.out.println("PASS: OFF, Rattata withdraw only, Geodude warning/leash, exact owner isolation, retreat, death, ownership, battle, expiry, wrong instance and rekey");
    }
}
