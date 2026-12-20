package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.DuskullWatchfulGaze.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class DuskullWatchfulGazeTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var account=UUID.randomUUID();var pokemon=UUID.randomUUID();var id=UUID.randomUUID();
        var server=new Object();var world=new Object();var p=new Object();var session=new Object();var party=new Object();
        var pk=new Object();var role=new Object();var bond=new Object();var life=new Object();var room=new Object();var attacker=new Object();
        class H implements Host {
            boolean guardian=true,los=true,direct=true;Object live=life,victim=p,actor=attacker;UUID hit=UUID.randomUUID();int amount;
            public Scope scope(UUID owner,int tick){return new Scope(new Read(server,world,p,session,party,pk,tick,account,
                account,account,pokemon,"cobblemon:duskull",true,true,true,true),role,true,bond,live,room,new V(0,64,0));}
            public boolean currentReservedGuardian(Scope scope,int tick){return guardian;}
            public Enemy firstVisibleHostile(Scope s,int tick){return new Enemy(id,actor,room,new V(7,64,0),true,true,true,los);}
            public boolean completeGazeOnce(Gaze x){return x.percentB()==85&&x.observedUntil()==x.tick()+120;}
            public Hit pendingHit(Scope s,int tick){return new Hit(hit,new Object(),firstVisibleHostile(s,tick),victim,tick,los,direct,true);}
            public boolean mitigateOnce(Defense d){amount=d.percent();return true;}
            void fresh(){hit=UUID.randomUUID();}
        }
        var h=new H();
        var d=candidateOnly(true,RootBondPolicy.readExact(Path.of(args[0])),server,account,h,Path.of(args[1]));
        check(candidateOnly(false,null,null,null,null,null).begin(0,0,Skill.GAZE).state()==State.OFF);
        h.guardian=false;check(d.begin(0,0,Skill.GAZE).state()==State.REFUSED);
        h.guardian=true;check(d.begin(0,0,Skill.GAZE).value()==5);check(d.finish(5,0).value()==125);
        check(d.begin(6,1,Skill.GRAVE_STAND).value()==15);check(d.finish(15,1).value()==95);
        check(d.protect(16).state()==State.STAND&&h.amount==18);
        check(d.protect(16).state()==State.REFUSED);
        h.los=false;h.fresh();check(d.protect(17).state()==State.STAND&&h.amount==10);
        h.direct=false;h.fresh();check(d.protect(18).state()==State.REFUSED);
        h.los=true;h.direct=true;h.actor=new Object();h.fresh();check(d.protect(19).state()==State.STAND&&h.amount==10);
        h.actor=attacker;h.victim=new Object();h.fresh();check(d.protect(95).state()==State.REFUSED);
        h.victim=p;h.fresh();check(d.protect(96).state()==State.FRISK&&h.amount==12);
        h.fresh();check(d.protect(97).state()==State.BASE);
        check(d.begin(125,2,Skill.GAZE).value()==130);check(d.finish(130,2).value()==250);
        h.live=new Object();h.fresh();check(d.protect(131).state()==State.BASE);
        System.out.println("PASS Duskull exact owner mark and greater-only mitigation");
    }
}
