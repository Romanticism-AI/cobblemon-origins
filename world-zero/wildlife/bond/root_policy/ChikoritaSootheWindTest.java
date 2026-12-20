package origins.partybond.root;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.ChikoritaSootheWind.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class ChikoritaSootheWindTest {
    static final UUID OWNER=new UUID(38,1),PET_ID=new UUID(38,2),FAN_ID=new UUID(38,3),GEN=new UUID(38,4),OTHER=new UUID(38,5);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),GROUP=new Object(),HEALTH=new Object(),
        STACK=new Object();
    static final V EYE=new V(0,65,0);
    static final Weapon REAL=new Weapon(FAN,FAN_ID,GEN,OWNER,STACK,true);
    static Priest p(int tick,Weapon h,Object g,double dx,double dz){
        var r=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,"cobblemon:chikorita",true,true,true,true);
        return new Priest(r,PlayerClass.PRIEST,true,PET_ID,BOND,LIFE,REV,ROOM,g,true,EYE,dx,dz,true,true,h);
    }
    static Recipient ally(int i,double degree,double d,Object group,int hp,boolean visible,boolean willing){
        double angle=Math.toRadians(degree);
        return new Recipient(new UUID(380,i),new Object(),new Object(),new Object(),ROOM,group,new Object(),
            new V(Math.sin(angle)*d,65,Math.cos(angle)*d),true,true,willing,true,visible,hp,100);
    }
    static Recipient self(Object group){return new Recipient(OWNER,ACTOR,SESSION,LIFE,ROOM,group,null,EYE,true,true,false,true,true,50,100);}
    static class Fixture implements Host {
        Frame a,b;int reads,calls;Pulse last;boolean uncertain;
        void set(int tick,Weapon h,Object g,List<Recipient> as,List<Recipient> bs){
            var p=p(tick,h,g,0,1);var powers=new Power(HEALTH,ACTOR,LIFE,tick,100);
            a=new Frame(p,powers,true,as);b=new Frame(p,powers,true,bs);reads=0;
        }
        public Frame current(UUID owner,int tick,Step step){eq(OWNER,owner);return reads++==0?a:b;}
        public Commit healPulseOnce(Frame exact,Pulse p){
            if(exact!=b||!OWNER.equals(p.owner()))throw new AssertionError();
            for(var x:p.amounts())if(x.amount()>x.exact().max()-x.exact().hp())throw new AssertionError();
            calls++;last=p;if(uncertain)throw new IllegalStateException();
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);var h=new Fixture();
        state(State.OFF,ChikoritaSootheWind.candidateOnly(false,null,null,null,null,null).breathe(0,0,Step.START));
        try{ChikoritaSootheWind.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var c=ChikoritaSootheWind.candidateOnly(true,roots,SERVER,OWNER,h,cat);
        var group=new ArrayList<Recipient>();for(int i=1;i<=32;i++)group.add(ally(i,0,7,GROUP,10,true,true));
        var close=ally(33,39.99,6,GROUP,99,true,true);var outside=ally(34,40.01,6,GROUP,10,true,true);
        var fanOnly=ally(35,54.99,5.49,GROUP,10,true,true);var tooFarFan=ally(36,0,5.501,GROUP,10,true,true);
        var refusal=ally(37,0,2,GROUP,10,true,false);var hidden=ally(38,0,2,GROUP,10,false,true);
        var other=ally(39,0,2,new Object(),10,true,true);
        var me=self(GROUP);
        group.addAll(List.of(me,group.get(0),close,outside,fanOnly,tooFarFan,refusal,hidden,other));
        var reverse=new ArrayList<>(group);Collections.reverse(reverse);
        h.set(0,null,GROUP,group,reverse);eq(new Result(State.WINDUP,0,0,Shape.BASE),c.breathe(0,0,Step.START));
        h.set(6,null,GROUP,group,reverse);state(State.NOT_READY,c.breathe(1,6,Step.PULSE));
        h.set(7,null,GROUP,group,reverse);eq(new Result(State.PULSED,0,35,Shape.BASE),c.breathe(2,7,Step.PULSE));
        eq(20,h.last.amounts().stream().filter(x->x.exact().actor()==ACTOR).findFirst().orElseThrow().amount());
        eq(1,h.last.amounts().stream().filter(x->x.exact().id().equals(close.id())).findFirst().orElseThrow().amount());
        state(State.REPLAY,c.breathe(2,7,Step.PULSE));
        var behind=ally(50,180,6.5,GROUP,10,true,true);
        h.set(27,null,GROUP,List.of(behind,me),List.of(me,behind));
        var rotated=p(27,null,GROUP,0,-1);h.a=new Frame(rotated,h.a.healing(),true,h.a.recipients());h.b=new Frame(rotated,h.b.healing(),true,h.b.recipients());
        eq(new Result(State.PULSED,1,2,Shape.BASE),c.breathe(3,27,Step.PULSE));
        h.set(206,REAL,GROUP,group,reverse);state(State.NOT_READY,c.breathe(4,206,Step.START));
        var fake=new Weapon(FAN,FAN_ID,GEN,OTHER,STACK,true);
        h.set(207,fake,GROUP,group,reverse);state(State.STALE,c.breathe(5,207,Step.START));
        h.set(208,REAL,GROUP,group,reverse);state(State.WINDUP,c.breathe(6,208,Step.START));
        h.set(215,REAL,GROUP,group,reverse);
        eq(new Result(State.PULSED,0,2,Shape.CROSSBREEZE),c.breathe(7,215,Step.PULSE)); // me + wide short
        h.set(235,new Weapon(FAN,FAN_ID,OTHER,OWNER,STACK,true),GROUP,group,reverse);
        state(State.STALE,c.breathe(8,235,Step.PULSE));eq(3,h.calls);
        var lone=self(null);
        h.set(415,null,null,List.of(lone),List.of(lone));state(State.WINDUP,c.breathe(9,415,Step.START));
        h.set(442,null,null,List.of(lone),List.of(lone)); // first callback was missed
        eq(new Result(State.PULSED,1,1,Shape.BASE),c.breathe(10,442,Step.PULSE));eq(20,h.last.amounts().getFirst().amount());
        h.set(622,null,null,List.of(lone),List.of(lone));state(State.WINDUP,c.breathe(11,622,Step.START));
        h.set(629,null,null,List.of(lone),List.of(lone));h.uncertain=true;state(State.UNKNOWN,c.breathe(12,629,Step.PULSE));
        state(State.OFF,c.breathe(13,649,Step.PULSE));eq(5,h.calls);
        System.out.println("PASS F038 cone healing pulse orientation, capped recipients and Fan geometry tradeoff");
    }
}
