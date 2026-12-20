package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import java.util.List;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.ShroomishClearMycelium.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class ShroomishClearMyceliumTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var t=UUID.randomUUID();var slow=UUID.randomUUID();
        var server=new Object();var w=new Object();var p=new Object();var ses=new Object();var party=new Object();var pk=new Object();
        var bond=new Object();var life=new Object();var room=new Object();var target=new Object();var ts=new Object();var effect=new Object();
        class H implements Host{
            int health=98;boolean consent=true,hasSlow=true,foreign,dup;Plan plan;
            public Scope scope(UUID owner,int tick){return new Scope(new Read(server,w,p,ses,party,pk,tick,u,u,u,pid,
                "cobblemon:shroomish",true,true,true,true),PlayerClass.PRIEST,true,bond,life,room,new V(0,64,0),100);}
            public Ally exactRecipient(Scope o,UUID id,int tick){return new Ally(t,target,room,ts,new V(8,64,0),true,consent,health,100);}
            public List<Debuff> currentEffects(Scope s,Ally a,int tick){
                var ordinary=new Debuff(slow,effect,foreign?p:target,room,tick,tick+30,Kind.ENEMY_SLOW);
                var scripted=new Debuff(UUID.randomUUID(),new Object(),target,room,tick,tick+20,Kind.SCRIPTED);
                return dup?List.of(ordinary,ordinary):hasSlow?List.of(scripted,ordinary):List.of(scripted);
            }
            public boolean settleOnce(Plan p){plan=p;return true;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,server,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).finish(0,0).state()==State.OFF);
        check(a.begin(0,0,t).value()==5);h.consent=false;check(a.finish(5,0).state()==State.REFUSED);
        h.consent=true;check(a.begin(5,1,t).value()==10);h.foreign=true;check(a.finish(10,1).state()==State.REFUSED);
        h.foreign=false;h.dup=true;check(a.begin(10,2,t).value()==15);check(a.finish(15,2).state()==State.REFUSED);
        h.dup=false;check(a.begin(15,3,t).value()==20);check(a.finish(20,3).value()==2&&h.plan.remove().instance()==effect);
        check(a.finish(20,3).state()==State.REFUSED);check(a.begin(259,4,t).state()==State.REFUSED);
        h.hasSlow=false;h.health=10;check(a.begin(260,4,t).value()==265);check(a.finish(265,4).value()==45&&h.plan.remove()==null);
        h.health=100;check(a.begin(505,5,t).value()==510);check(a.finish(510,5).state()==State.REFUSED);
        h.hasSlow=true;check(a.begin(510,6,t).value()==515);check(a.finish(515,6).state()==State.APPLIED&&h.plan.healing()==0);
        System.out.println("PASS Shroomish exact ordinary enemy slow and mutually scoped capped heal");
    }
}
