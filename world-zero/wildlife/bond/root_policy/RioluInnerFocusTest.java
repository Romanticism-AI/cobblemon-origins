package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.RioluInnerFocus.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class RioluInnerFocusTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var s=new Object();var w=new Object();var p=new Object();
        var session=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();var room=new Object();
        var end=new V(1,64,0);var start=new V(1,64,2.8);
        class H implements Host {
            UUID step=UUID.randomUUID(),attack=UUID.randomUUID();boolean old=true,after=false,sweep=true,permit=true;
            Object currentLife=life;V feet=end;
            public Scope scope(UUID a,int t){return new Scope(new Read(s,w,p,session,party,pk,t,u,u,u,pid,"cobblemon:riolu",
                true,true,true,true),PlayerClass.WARRIOR,true,bond,currentLife,room,feet,new V(1,0,0));}
            public Step settledStep(Scope o,int t){return new Step(step,p,room,t,start,end,true,sweep,true);}
            public Telegraph settledAttack(Scope o,Step d,int t){return new Telegraph(attack,new Object(),p,room,t,d.id(),true,true,old,after);}
            public boolean hammerOnce(Hammer h){check(h.range()==4&&h.fullAngle()==70);return permit;}
            void newStep(){step=UUID.randomUUID();}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).observeStep(0).state()==State.OFF);
        h.sweep=false;check(a.observeStep(0).state()==State.REFUSED);
        h.sweep=true;check(a.observeStep(0).value()==7);
        h.old=false;check(a.observeAttack(1).state()==State.REFUSED);
        h.old=true;h.after=true;check(a.observeAttack(2).state()==State.REFUSED);
        h.after=false;h.feet=start;check(a.observeAttack(3).state()==State.REFUSED);
        h.feet=end;check(a.observeAttack(7).value()==1);
        check(a.observeAttack(7).state()==State.REFUSED);
        h.newStep();check(a.observeStep(80).value()==87);check(a.observeAttack(86).state()==State.REFUSED);
        check(a.observeAttack(87).state()==State.REFUSED);h.attack=UUID.randomUUID();check(a.observeAttack(87).value()==2);
        check(a.beginHammer(87,0).value()==95);h.permit=false;check(a.finishHammer(95,0).state()==State.REFUSED);
        h.permit=true;check(a.beginHammer(95,1).value()==103);check(a.finishHammer(103,1).value()==173);
        check(a.beginHammer(383,2).value()==391);check(a.finishHammer(391,2).value()==125);
        var b=candidateOnly(true,roots,s,u,h,cat);
        check(b.observeStep(0).value()==7);check(b.observeAttack(8).state()==State.REFUSED);
        h.newStep();check(b.observeStep(8).value()==15);h.currentLife=new Object();check(b.observeAttack(9).state()==State.REFUSED);
        System.out.println("PASS Riolu authenticated old-hit/new-miss evasion and capped Aura Hammer");
    }
}
