package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.TorchicHearthKick.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class TorchicHearthKickTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var s=new Object();var w=new Object();var p=new Object();var r=new Object();
        var session=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();
        class H implements Host{
            UUID cast=UUID.randomUUID();double range=3,dist=.99;int prior=16;boolean actual=true,proc,permit=true;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,session,party,pk,t,u,u,u,pid,"cobblemon:torchic",
                true,true,true,true),PlayerClass.WARRIOR,true,bond,life,r,new V(0,64,0),new V(1,0,0));}
            public Hit exactSettledCast(Scope a,int t){return new Hit(cast,p,r,t,range,dist,prior,actual,proc);}
            public boolean kickOnce(Kick x){check(x.fullAngle()==85&&x.reach()==2.9);return permit;}
            void fresh(){cast=UUID.randomUUID();}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).hit(0).state()==State.OFF);
        h.range=3.01;check(a.hit(0).state()==State.REFUSED);h.range=3;
        h.dist=1;check(a.hit(0).state()==State.REFUSED);h.dist=.99;
        h.prior=15;check(a.hit(0).state()==State.REFUSED);h.prior=16;
        h.proc=true;check(a.hit(0).state()==State.REFUSED);h.proc=false;
        check(a.hit(0).value()==1);check(a.hit(20).state()==State.REFUSED);
        h.fresh();check(a.hit(20).value()==2);h.fresh();check(a.hit(40).value()==3);
        h.fresh();check(a.hit(60).state()==State.REFUSED);
        check(a.begin(60,0).value()==71);h.permit=false;check(a.finish(71,0).state()==State.REFUSED);
        h.permit=true;check(a.begin(71,1).value()==82);check(a.finish(82,1).value()==206);
        check(a.finish(82,1).state()==State.REFUSED);
        h.fresh();check(a.hit(83).value()==1);
        check(a.begin(401,2).state()==State.REFUSED);check(a.begin(402,2).value()==413);check(a.finish(413,2).value()==140);
        System.out.println("PASS Torchic exact stable close Heat and once-only Hearth Kick");
    }
}
