package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.RhyhornRockHead.*;
public final class RhyhornRockHeadTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var s=new Object();var w=new Object();var p=new Object();
        var se=new Object();var party=new Object();var pk=new Object();var role=new Object();var room=new Object();
        var life=new Object();var bond=new Object();var foe=new Object();
        class H implements Host{
            UUID cast=UUID.randomUUID(),hit=UUID.randomUUID();boolean guardian=true,actual=true,hitable=true,hold,ordinary=true;
            double length=5,angle=50;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,se,party,pk,t,u,u,u,pid,"cobblemon:rhyhorn",
                true,true,true,true),role,room,life,bond,true);}
            public boolean currentlyReservedGuardian(Scope s,int t){return guardian;}
            public Charge exactCharge(Scope s,int t){return new Charge(cast,p,room,t,foe,length,1.4,true,hitable,actual);}
            public boolean currentOwnedHoldTheLine(Scope s,int t){return hold;}
            public Hit pendingIncoming(Scope s,int t){return new Hit(hit,new Object(),foe,p,room,t,true,angle,ordinary,100);}
            public boolean reduceOnce(Reduction r){return true;}
            void fresh(){hit=UUID.randomUUID();}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).charge(0).state()==State.OFF);
        h.guardian=false;check(a.charge(0).state()==State.REFUSED);h.guardian=true;
        h.hitable=false;check(a.charge(0).state()==State.REFUSED);h.hitable=true;
        h.actual=false;check(a.charge(0).state()==State.REFUSED);h.actual=true;
        h.length=5.1;check(a.charge(0).state()==State.REFUSED);h.length=5;
        check(a.charge(0).value()==50);
        check(a.protect(0).value()==20);check(a.protect(0).state()==State.REFUSED);
        h.angle=50.1;h.fresh();check(a.protect(1).state()==State.BASE);
        h.hold=true;h.fresh();check(a.protect(2).value()==23);
        h.angle=30;h.fresh();check(a.protect(3).value()==23);
        h.ordinary=false;h.fresh();check(a.protect(4).state()==State.BASE);
        h.ordinary=true;h.hold=false;h.fresh();check(a.protect(50).state()==State.BASE);
        check(a.charge(159).state()==State.REFUSED);check(a.charge(160).state()==State.REFUSED);
        h.cast=UUID.randomUUID();check(a.charge(160).value()==210);
        System.out.println("PASS Rhyhorn actual first charge hit, frontal geometry and nonstacked mitigation");
    }
}
