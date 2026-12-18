package origins.gustbreak;

import java.util.UUID;
import static origins.gustbreak.BasaltRefugePolicy.Action.*;
import static origins.gustbreak.GustbreakBehavior.*;

final class BasaltRefugePolicyTest {
    private static final Object DIM=new Object(), TOKEN=new Object();
    private static final UUID A=new UUID(0,1), B=new UUID(0,2), P=new UUID(0,3);
    private static final Lease LEASE=new Lease(DIM,TOKEN,A,P,200,Site.BASALT_SHOULDER);
    private static Read near(long t) {return new Read(t,true,true,true,false,false,true,true,4,6,3);}
    private static Read far(long t) {return new Read(t,true,true,true,false,false,true,true,9,11,3);}
    private static void expect(BasaltRefugePolicy.Action actual,BasaltRefugePolicy.Action expected) {
        if(actual!=expected)throw new AssertionError(actual+" != "+expected);
    }
    public static void main(String[] args) {
        expect(new BasaltRefugePolicy(false).read(LEASE,near(0),true,true),NONE);
        var q=new BasaltRefugePolicy(true);
        expect(q.read(LEASE,near(0),false,true),NONE);
        expect(q.read(LEASE,near(1),true,true),WARN);
        var unauthorized=new Lease(DIM,TOKEN,B,P,200,Site.BASALT_SHOULDER);
        expect(q.read(unauthorized,near(2),true,true),NONE);
        expect(q.read(LEASE,near(2),true,true),NONE);
        for(int i=3;i<=40;i++)expect(q.read(LEASE,near(i),true,true),NONE);
        expect(q.read(LEASE,near(41),true,true),RETURN_STEP);
        expect(q.read(LEASE,near(41),true,true),NONE);
        // Remaining close including leaving only the eye ray never restarts.
        for(int i=42;i<48;i++)expect(q.read(LEASE,near(i),i%2==0,true),NONE);
        for(int i=48;i<53;i++)expect(q.read(LEASE,far(i),false,false),NONE);
        expect(q.read(LEASE,near(53),true,true),WARN);
        expect(q.read(LEASE,near(95),true,true),NONE); // absent observations are not being watched
        for(int i=96;i<101;i++)expect(q.read(LEASE,far(i),false,i%2==0),i%2==0?RETURN_STEP:NONE);
        expect(q.read(LEASE,near(101),true,true),WARN);
        var n=new Read(102,true,true,true,true,false,true,true,4,6,3);
        expect(q.read(LEASE,n,true,true),NONE); // captured
        expect(q.read(LEASE,near(103),true,true),NONE);
        n=new Read(104,true,true,true,false,true,true,true,4,6,3);
        expect(q.read(LEASE,n,true,true),NONE); // native battle
        expect(q.read(LEASE,near(105),true,true),NONE);
        n=new Read(106,true,false,true,false,false,true,true,4,6,3);
        expect(q.read(LEASE,n,true,true),NONE);
        n=new Read(107,true,true,true,false,false,true,false,4,6,3);
        expect(q.read(LEASE,n,true,true),NONE); // blocked, altered or unloaded native bed
        n=new Read(108,true,true,true,false,false,true,true,4,6,Double.NaN);
        expect(q.read(LEASE,n,true,true),NONE);
        n=new Read(109,true,true,true,false,false,true,true,4,6,7);
        expect(q.read(LEASE,n,true,true),NONE); // off the bounded leash
        var evasive=new Lease(DIM,TOKEN,A,P,200,Site.MOSS_LEE);
        expect(new BasaltRefugePolicy(true).read(evasive,near(0),true,true),NONE);
        var newSocket=new Lease(DIM,new Object(),A,P,240,Site.BASALT_SHOULDER);
        expect(q.read(newSocket,near(110),true,true),NONE);
        expect(q.read(LEASE,near(201),true,true),NONE);
        expect(q.read(newSocket,near(202),true,true),NONE); // new credential must retreat
        for(int i=203;i<208;i++)expect(q.read(newSocket,far(i),false,false),NONE);
        expect(q.read(newSocket,near(208),true,true),WARN);
        if(q.revokeLease(unauthorized))throw new AssertionError("other seat cancelled current lease");
        if(!q.revokeLease(newSocket))throw new AssertionError("same seat could not cancel immediately");
        for(int i=209;i<=240;i++)expect(q.read(newSocket,far(i),true,true),NONE);
        expect(q.read(newSocket,near(241),true,true),NONE);
        var replacement=new Lease(DIM,new Object(),A,P,300,Site.BASALT_SHOULDER);
        expect(q.read(replacement,near(242),true,true),NONE);
        for(int i=243;i<248;i++)expect(q.read(replacement,far(i),false,false),NONE);
        expect(q.read(replacement,near(248),true,true),WARN);
        System.out.println("Basalt refuge: armed scope, bilateral sight, 40 contiguous ticks, clear retreat, re-entry, ownership, battle, death, exact lease, and bounds assertions passed.");
    }
}
