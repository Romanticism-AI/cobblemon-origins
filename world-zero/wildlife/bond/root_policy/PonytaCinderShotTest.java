package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PonytaCinderShot.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class PonytaCinderShotTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var id=UUID.randomUUID();var s=new Object();var w=new Object();
        var p=new Object();var se=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();
        var room=new Object();var victim=new Object();
        class H implements Host{
            UUID run=UUID.randomUUID();int elapsed=25,recovery=5;boolean voluntary=true,combat=true;
            double moved=3,range=9;Impact commit=Impact.ACTUAL_HIT;Attack shot;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,se,party,pk,t,u,u,u,pid,"cobblemon:ponyta",
                true,true,true,true),PlayerClass.HUNTER,true,bond,life,room,new V(0,64,0),new V(0,64,0),combat);}
            public Enemy exactAim(Scope a,int t){return new Enemy(id,victim,room,new V(range,64,0),true,true);}
            public Progress exactRunningHistory(Scope a,int t){return new Progress(run,p,room,t-elapsed,t,new V(moved,64,0),
                new V(0,64,0),voluntary);}
            public int baseRecoveryTicks(Scope a,int t){return recovery;}
            public Impact executeExactOnce(Attack a){shot=a;return commit;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).run(25).state()==State.OFF);
        h.voluntary=false;check(a.run(25).state()==State.REFUSED);h.voluntary=true;
        h.moved=2.99;check(a.run(25).state()==State.REFUSED);h.moved=3;
        h.elapsed=26;check(a.run(26).state()==State.REFUSED);h.elapsed=25;
        h.combat=false;check(a.run(26).state()==State.REFUSED);h.combat=true;
        check(a.run(26).value()==106);check(a.begin(26,0).value()==32);
        h.commit=Impact.REFUSED;check(a.finish(32,0).state()==State.REFUSED);
        h.commit=Impact.ACTUAL_HIT;check(a.begin(32,1).value()==38);check(a.finish(38,1).value()==120&&h.shot.recovery()==4);
        check(a.begin(117,2).state()==State.REFUSED);h.range=9.01;
        check(a.begin(118,2).value()==124);check(a.finish(124,2).value()==130&&h.shot.recovery()==5);
        check(a.run(166).state()==State.REFUSED);h.run=UUID.randomUUID();check(a.run(166).value()==246);
        h.recovery=30;check(a.begin(204,3).value()==210);check(a.finish(210,3).value()==130&&h.shot.recovery()==27);
        check(a.finish(210,3).state()==State.REFUSED);
        System.out.println("PASS Ponyta legal voluntary movement and exact recovery-only Stride");
    }
}
