package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.JoltikClingThread.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class JoltikClingThreadTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pkid=UUID.randomUUID();var mid=UUID.randomUUID();
        var server=new Object();var w=new Object();var p=new Object();var ses=new Object();var party=new Object();var pk=new Object();
        var life=new Object();var bond=new Object();var room=new Object();var e=new Object();
        class H implements Host{
            double range=8;boolean los=true,front=true;Object body=e;int hits;
            public Scope scope(UUID owner,int t){return new Scope(new Read(server,w,p,ses,party,pk,t,u,u,u,pkid,
                "cobblemon:joltik",true,true,true,true),PlayerClass.ROGUE,true,life,bond,room,new V(0,64,0));}
            public Enemy firstVisible(Scope s,int t){return new Enemy(mid,body,room,new V(range,64,0),true,true,true,los,front);}
            public Enemy exactTarget(Scope s,UUID id,int t){return firstVisible(s,t);}
            public boolean tapOnce(Tap t){hits++;return t.usesAnchor()?t.percentB()==155:t.percentB()==115;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var catalog=Path.of(args[1]);
        var a=candidateOnly(true,roots,server,u,h,catalog);
        check(candidateOnly(false,null,null,null,null,null).tick(0).state()==State.OFF);
        check(a.begin(0,0,Skill.THREAD).value()==4);check(a.finish(4,0).value()==104);
        h.range=5;h.front=false;check(a.begin(5,1,Skill.VOLT).value()==11);
        for(int t=6;t<=10;t++)check(a.tick(t).state()==State.ANCHORED);
        check(a.finish(11,1).value()==155&&h.hits==1);
        check(a.finish(11,1).state()==State.REFUSED&&h.hits==1);
        h.los=false;check(a.tick(12).state()==State.EMPTY);
        h.los=true;check(a.tick(13).state()==State.EMPTY);
        check(a.begin(183,2,Skill.THREAD).state()==State.REFUSED);
        h.front=true;check(a.begin(184,2,Skill.THREAD).value()==188);check(a.finish(188,2).value()==288);
        check(a.tick(190).state()==State.EMPTY);
        h.range=2.71;check(a.begin(271,3,Skill.VOLT).state()==State.REFUSED);
        h.range=2.7;check(a.begin(271,3,Skill.VOLT).value()==277);check(a.finish(277,3).value()==115);
        check(h.hits==2);
        var b=candidateOnly(true,roots,server,u,h,catalog);
        check(b.begin(0,0,Skill.THREAD).value()==4);check(b.finish(4,0).value()==104);
        h.body=new Object();check(b.tick(5).state()==State.EMPTY);
        System.out.println("PASS Joltik sticky line continuity, exact identity and Volt Tap tiers");
    }
}
