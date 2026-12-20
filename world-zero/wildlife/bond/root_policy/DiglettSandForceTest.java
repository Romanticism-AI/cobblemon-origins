package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.DiglettSandForce.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class DiglettSandForceTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var id=UUID.randomUUID();var s=new Object();var w=new Object();
        var p=new Object();var se=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();
        var room=new Object();var victim=new Object();
        class H implements Host{
            UUID cast=UUID.randomUUID();boolean real=true,own=true,clear=true;double distance=2,range=2.4;
            Impact impact=Impact.ACTUAL_HIT;
            public Scope scope(UUID a,int t){return new Scope(new Read(s,w,p,se,party,pk,t,u,u,u,pid,
                "cobblemon:diglett",true,true,true,true),PlayerClass.ROGUE,true,bond,life,room,new V(0,64,0),new V(0,64,0));}
            public Enemy exactAim(Scope a,int t){return new Enemy(id,victim,room,new V(range,64,0),true,true);}
            public Slip exactSettledSlip(Scope a,int t){return new Slip(cast,p,room,t,new V(distance,64,0),new V(0,64,0),own,clear,real);}
            public Impact executeExactOnce(Attack x){check(x.normalPercentB()==136);return impact;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).moved(0).state()==State.OFF);
        h.real=false;check(a.moved(0).state()==State.REFUSED);h.real=true;
        h.distance=1.99;check(a.moved(0).state()==State.REFUSED);h.distance=3.81;check(a.moved(0).state()==State.REFUSED);
        h.distance=2;check(a.moved(0).value()==80);
        h.range=2.41;check(a.begin(0,0).state()==State.REFUSED);h.range=2.4;
        check(a.begin(0,0).value()==5);h.impact=Impact.REFUSED;check(a.finish(5,0).state()==State.REFUSED);
        h.impact=Impact.ACTUAL_HIT;check(a.begin(5,1).value()==10);check(a.finish(10,1).value()==32);
        check(a.finish(10,1).state()==State.REFUSED);
        check(a.begin(110,2).value()==115);check(a.finish(115,2).state()==State.HIT&&a.finish(115,2).state()==State.REFUSED);
        check(a.moved(159).state()==State.REFUSED);check(a.moved(160).state()==State.REFUSED);
        h.cast=UUID.randomUUID();check(a.moved(160).value()==240);check(a.begin(235,3).value()==240);check(a.finish(240,3).value()==0);
        System.out.println("PASS Diglett exact legal Burrow Slip and one explicit Ground rider");
    }
}
