package origins.partybond.root;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.OddishNightPowder.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class OddishNightPowderTest {
    private static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception {
        var catalog=Path.of(args[1]);var roots=RootBondPolicy.readExact(Path.of(args[0]));
        var account=UUID.randomUUID();var pokemon=UUID.randomUUID();var mob=UUID.randomUUID();var boss=UUID.randomUUID();
        var s=new Object();var world=new Object();var p=new Object();var session=new Object();var party=new Object();
        var pk=new Object();var bond=new Object();var life=new Object();var room=new Object();var victim=new Object();
        var eye=new V(0,64,0);var center=new V(10,64,0);
        class H implements Host {
            boolean permit=true,dupe,visible=true;Object live=life;Plan latest;
            public Scope scope(UUID owner,int tick){return new Scope(new Read(s,world,p,session,party,pk,tick,account,
                account,account,pokemon,"cobblemon:oddish",true,true,true,true),PlayerClass.MAGE,true,bond,live,room,eye);}
            public Aim point(Scope owner,V intended,int tick){return new Aim(intended,permit,true,true,room);}
            public List<Target> area(Scope u,V c,int tick){
                var a=new Target(mob,victim,room,center,Kind.NORMAL,true,true,visible,true);
                var b=new Target(boss,new Object(),room,center,Kind.BOSS,true,true,true,true);
                var player=new Target(account,p,room,center,Kind.NORMAL,true,true,true,true);
                var far=new Target(UUID.randomUUID(),new Object(),room,new V(14,64,0),Kind.NORMAL,true,true,true,true);
                return dupe?List.of(a,a):List.of(a,b,player,far);
            }
            public boolean settleExactOnce(Scope s,Plan plan){latest=plan;return true;}
        }
        var h=new H();var o=candidateOnly(true,roots,s,account,h,catalog);
        check(candidateOnly(false,null,null,null,null,null).begin(0,1,center).state()==State.OFF);
        check(o.begin(0,1,new V(12,64,0)).state()==State.REFUSED);
        check(o.begin(0,1,center).due()==6);
        check(o.finish(5,1).state()==State.REFUSED);
        h.permit=false;check(o.finish(6,1).state()==State.REFUSED);
        h.permit=true;check(o.begin(6,1,center).state()==State.REFUSED);
        check(o.begin(6,2,center).due()==12);check(o.finish(12,2).mode()==Mode.VIOLET);
        check(o.pulse(51).state()==State.NO_PULSE);check(o.pulse(52).mode()==Mode.VIOLET);
        check(h.latest.effects().size()==2&&h.latest.effects().stream().allMatch(e->e.ownedVioletMark()
            &&e.expires()==132&&e.percentSlow()==0));
        check(o.pulse(52).state()==State.NO_PULSE);check(o.pulse(93).state()==State.NO_PULSE);
        h.dupe=true;check(o.pulse(132).state()==State.REFUSED);
        check(o.pulse(132).state()==State.NO_PULSE);
        check(o.begin(171,3,center).state()==State.REFUSED);
        check(o.begin(172,3,center).due()==178);check(o.finish(178,3).mode()==Mode.GREEN);
        h.dupe=false;check(o.pulse(218).mode()==Mode.GREEN);check(h.latest.effects().size()==1&&h.latest.effects().getFirst().expires()==238
            &&h.latest.effects().getFirst().percentSlow()==15&&!h.latest.effects().getFirst().ownedVioletMark());
        h.live=new Object();check(o.pulse(258).state()==State.REFUSED);
        h.live=life;check(o.pulse(298).state()==State.NO_PULSE);
        System.out.println("PASS Oddish exact dual mode owned marks and normal-only slow");
    }
}
