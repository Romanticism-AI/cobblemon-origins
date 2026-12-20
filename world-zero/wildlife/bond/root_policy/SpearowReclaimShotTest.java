package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.SpearowReclaimShot.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class SpearowReclaimShotTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pId=UUID.randomUUID();var s=new Object();var w=new Object();var p=new Object();var se=new Object();
        var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();var room=new Object();var e=new Object();
        var id=UUID.randomUUID();
        class H implements Host{
            UUID cast=UUID.randomUUID(),event=UUID.randomUUID(),enemy=id;
            boolean stationary=true,actual=true;Object body=e;Confirm confirm=Confirm.HIT;double range=18;
            public Scope scope(UUID owner,int t){return new Scope(new Read(s,w,p,se,party,pk,t,u,u,u,pId,
                "cobblemon:spearow",true,true,true,true),PlayerClass.HUNTER,true,bond,life,room,new V(0,64,0));}
            public Enemy firstVisibleRay(Scope a,int t){return new Enemy(enemy,body,room,new V(range,64,0),true,true,true);}
            public Strike provenStrike(Scope a,int t){return new Strike(cast,event,p,firstVisibleRay(a,t),t,true,actual);}
            public boolean stationarySince(Scope a,int x,int t){return stationary;}
            public Confirm shootOnce(Shot shot){return confirm;}
            void fresh(){cast=UUID.randomUUID();event=UUID.randomUUID();}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).strike(0).state()==State.OFF);
        check(a.strike(0).state()==State.TRACKED);h.event=UUID.randomUUID();check(a.strike(1).state()==State.REFUSED);
        h.fresh();h.body=new Object();h.enemy=UUID.randomUUID();check(a.strike(2).state()==State.TRACKED);
        h.fresh();h.body=e;h.enemy=id;h.actual=false;check(a.strike(3).state()==State.REFUSED);
        h.actual=true;check(a.strike(3).value()==103);check(a.begin(3,0).value()==12);
        h.stationary=false;check(a.finish(12,0).state()==State.REFUSED);
        h.stationary=true;check(a.begin(12,1).value()==21);h.confirm=Confirm.REFUSED;check(a.finish(21,1).state()==State.REFUSED);
        h.confirm=Confirm.HIT;check(a.begin(21,2).value()==30);check(a.finish(30,2).value()==180);
        check(a.finish(30,2).state()==State.REFUSED);h.range=18.01;check(a.begin(310,3).state()==State.REFUSED);
        h.range=18;check(a.begin(310,3).value()==319);check(a.finish(319,3).value()==145);
        var b=candidateOnly(true,roots,s,u,h,cat);h.fresh();check(b.strike(0).state()==State.TRACKED);
        h.fresh();check(b.strike(121).state()==State.TRACKED);
        h.fresh();check(b.strike(122).value()==222);check(b.begin(213,0).value()==222);check(b.finish(222,0).value()==145);
        System.out.println("PASS Spearow scoped double-hit Read and exact stationary Reclaim");
    }
}
