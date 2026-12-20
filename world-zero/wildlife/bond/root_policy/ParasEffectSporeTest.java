package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.ParasEffectSpore.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class ParasEffectSporeTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var ally=UUID.randomUUID();var s=new Object();var w=new Object();
        var p=new Object();var se=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();
        var room=new Object();var target=new Object();var ts=new Object();
        class H implements Host{
            int pre=55,actual=1;UUID event=UUID.randomUUID(),cast=UUID.randomUUID();boolean pulse,permit=true,consent=true;
            double range=12;Object visible=target;Pulses applied;
            public Scope scope(UUID a,int t){return new Scope(new Read(s,w,p,se,party,pk,t,u,u,u,pid,"cobblemon:paras",
                true,true,true,true),PlayerClass.PRIEST,true,bond,life,room,new V(0,64,0),100);}
            public Heal exactEffectiveHeal(Scope a,int t){return new Heal(event,cast,p,exactAlly(a,ally,t),t,pre,100,actual,true,pulse);}
            public Ally exactAlly(Scope a,UUID id,int t){return new Ally(ally,visible,room,ts,new V(range,64,0),true,consent);}
            public boolean beginTwoDeferredExactPulses(Pulses x){if(permit)applied=x;return permit;}
            void fresh(){event=UUID.randomUUID();cast=UUID.randomUUID();}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).heal(0).state()==State.OFF);
        check(a.heal(0).state()==State.NO_MARK);h.pre=54;h.fresh();h.actual=0;check(a.heal(1).state()==State.NO_MARK);
        h.actual=1;h.fresh();check(a.heal(2).value()==122);
        h.event=UUID.randomUUID();check(a.heal(3).state()==State.REFUSED);h.fresh();h.pulse=true;check(a.heal(3).state()==State.REFUSED);
        h.pulse=false;h.permit=false;check(a.heal(3).state()==State.REFUSED);check(a.tick(3).state()==State.MARKED);
        h.permit=true;h.fresh();check(a.heal(4).value()==28&&h.applied.firstBudget()==14&&h.applied.secondBudget()==14);
        h.fresh();check(a.heal(181).state()==State.NO_MARK);h.fresh();check(a.heal(182).value()==302);
        h.range=12.01;check(a.tick(183).state()==State.NO_MARK);h.range=12;check(a.tick(184).state()==State.NO_MARK);
        h.fresh();check(a.heal(362).value()==482);h.visible=new Object();check(a.tick(363).state()==State.NO_MARK);
        System.out.println("PASS Paras exact injured effective ally mark and one bounded two-pulse budget");
    }
}
