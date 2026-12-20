package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.TaillowGuts.*;
public final class TaillowGutsTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var s=new Object();var w=new Object();var p=new Object();var se=new Object();
        var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();var room=new Object();var enemy=new Object();
        class H implements Host{
            int hp=34,prior=35;UUID event=UUID.randomUUID();boolean hostile=true,commit=true;Object killer=enemy,live=life;Output saved;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,se,party,pk,t,u,u,u,pid,"cobblemon:taillow",
                true,true,true,true),PlayerClass.ROGUE,true,live,bond,room,hp,100);}
            public Wound completedPostDamage(Scope scope,int t){return new Wound(event,new Object(),killer,p,room,t,prior,hp,100,hostile);}
            public boolean applyOwnerBuffOnce(Output out){if(commit)saved=out;return commit;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).damage(0).state()==State.OFF);
        h.hp=35;check(a.damage(0).state()==State.REFUSED);
        h.hp=34;h.prior=34;check(a.damage(0).state()==State.REFUSED);
        h.prior=35;h.hostile=false;check(a.damage(0).state()==State.REFUSED);
        h.hostile=true;h.killer=p;check(a.damage(0).state()==State.REFUSED);
        h.killer=enemy;h.hp=0;check(a.damage(0).state()==State.REFUSED);
        h.hp=34;h.commit=false;check(a.damage(0).state()==State.REFUSED);
        h.commit=true;check(a.damage(0).state()==State.REFUSED);h.event=UUID.randomUUID();
        check(a.damage(0).expires()==80&&h.saved.speedPercent()==15&&h.saved.directDamagePercent()==8);
        check(a.current(79).state()==State.BUFFED);check(a.current(80).state()==State.REFUSED);
        h.event=UUID.randomUUID();check(a.damage(439).state()==State.REFUSED);check(a.damage(440).expires()==520);
        h.live=new Object();check(a.current(441).state()==State.REFUSED);
        System.out.println("PASS Taillow exact living hostile damage threshold crossing and cooldown");
    }
}
