package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import origins.partybond.root.RootBondPolicy.Read;
import static origins.partybond.root.TrapinchPitMarker.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class TrapinchPitMarkerTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var id=UUID.randomUUID();var server=new Object();var w=new Object();
        var p=new Object();var se=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();
        var room=new Object();var body=new Object();var pit=new V(8,64,0);
        class H implements Host{
            UUID event=UUID.randomUUID();double past=11,now=8;int slows;boolean visible=true;
            Tier tier=Tier.NORMAL;Slow last;Commit result=Commit.HIT;
            public Scope scope(UUID a,int t){return new Scope(new Read(server,w,p,se,party,pk,t,u,u,u,pid,"cobblemon:trapinch",
                true,true,true,true),RootBondPolicy.PlayerClass.HUNTER,true,bond,life,room,new V(0,64,0));}
            public boolean visibleGround(Scope a,V v,int t){return visible;}
            public Enemy exactFirstVisible(Scope a,int t){return new Enemy(id,body,room,new V(now,64,0),tier,true,true,visible);}
            public Entry exactEntry(Scope a,long cast,int t){return new Entry(event,cast,exactFirstVisible(a,t),new V(past,64,0),t,true);}
            public boolean slowOnce(Slow x){last=x;slows++;return true;}
            public Commit spitOnce(Shot x){return result;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,server,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).entry(0).state()==State.OFF);
        check(a.begin(0,0,Skill.PIT,pit).value()==7);check(a.finish(7,0).value()==19);
        check(a.entry(18).state()==State.REFUSED);h.past=9;check(a.entry(19).state()==State.REFUSED);
        h.past=11;check(a.entry(19).value()==119&&h.slows==1&&h.last.percent()==20&&h.last.expires()==49);
        check(a.entry(19).state()==State.REFUSED);h.event=UUID.randomUUID();check(a.entry(20).value()==119&&h.slows==1);
        h.now=6.99;check(a.begin(20,1,Skill.SPIT,null).value()==25);check(a.finish(25,1).value()==118);
        h.now=7;h.result=Commit.REFUSED;check(a.begin(105,2,Skill.SPIT,null).value()==110);check(a.finish(110,2).state()==State.REFUSED);
        h.result=Commit.HIT;check(a.begin(110,3,Skill.SPIT,null).value()==115);check(a.finish(115,3).value()==148);
        check(a.finish(115,3).state()==State.REFUSED);
        check(a.begin(207,4,Skill.PIT,pit).value()==214);check(a.finish(214,4).value()==226);
        h.tier=Tier.BOSS;h.event=UUID.randomUUID();check(a.entry(226).value()==326&&h.slows==1);
        System.out.println("PASS Trapinch exact armed entry, boss no-control and remote mark use");
    }
}
