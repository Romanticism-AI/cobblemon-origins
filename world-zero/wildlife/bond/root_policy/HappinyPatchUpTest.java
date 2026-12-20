package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.HappinyPatchUp.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class HappinyPatchUpTest {
    static final UUID OWNER=new UUID(74,1),PET_ID=new UUID(74,2),ALLY_ID=new UUID(74,3);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE_OBJ=new Object(),REV=new Object(),BOND=new Object(),GROUP=new Object(),
        ALLY=new Object(),ALLY_SESSION=new Object(),ALLY_LIFE=new Object(),CONSENT=new Object(),MEDIC=new Object(),RECEIPT=new Object();
    static final V EYE=new V(0,65,0);
    static Frame f(int tick,boolean self,boolean yes,boolean currentLiving,double range,Healed h){
        var read=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:happiny",true,true,true,true);
        var p=new Priest(read,PlayerClass.PRIEST,true,PET_ID,BOND,LIFE_OBJ,ROOM,GROUP,REV,EYE,true,true);
        var ally=new Ally(self?OWNER:ALLY_ID,self?ACTOR:ALLY,self?SESSION:ALLY_SESSION,self?LIFE_OBJ:ALLY_LIFE,
            ROOM,GROUP,CONSENT,new V(0,65,range),true,currentLiving,yes,true,true);
        return new Frame(p,ally,h);
    }
    static Frame ally(int tick,double range){return f(tick,false,true,true,range,null);}
    static Healed h(int id,int tick,int before,int after,boolean direct){
        return new Healed(new UUID(740,id),RECEIPT,ACTOR,ALLY,ALLY_LIFE,tick,before,after,1000,direct,true);
    }
    static class Fixture implements Host {
        Frame a,b;int reads,calls,hp=200,max=1000,power=100;boolean unsure;Plan last;
        void set(Frame w){a=w;b=w;reads=0;}
        public Frame current(UUID owner,int tick,Phase p){eq(OWNER,owner);return reads++==0?a:b;}
        public Health health(Frame f,int tick){return new Health(MEDIC,ACTOR,f.target().actor(),f.target().life(),tick,hp,max,power);}
        public Commit healPatchOnce(Plan p){
            if(p.exact()!=b||!OWNER.equals(p.owner())||p.amount()>max-hp)throw new AssertionError();
            calls++;last=p;if(unsure)throw new IllegalStateException();
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var source=Path.of(args[1]);var k=new Fixture();
        state(State.OFF,HappinyPatchUp.candidateOnly(false,null,null,null,null,null).update(0,0,Phase.AIM));
        try{HappinyPatchUp.candidateOnly(true,roots,SERVER,OWNER,k,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var x=HappinyPatchUp.candidateOnly(true,roots,SERVER,OWNER,k,source);
        k.set(f(0,false,true,true,5,h(1,0,900,900,true)));state(State.INVALID,x.update(0,0,Phase.OBSERVE_HEAL));
        k.set(f(1,false,true,true,5,h(2,1,300,400,false)));state(State.INVALID,x.update(1,1,Phase.OBSERVE_HEAL));
        var receipt=h(3,2,900,901,true);k.set(f(2,false,true,true,5,receipt));
        eq(new Result(State.LOGGED,false,0),x.update(2,2,Phase.OBSERVE_HEAL));
        k.set(f(2,false,true,true,5,receipt));state(State.REPLAY,x.update(3,2,Phase.OBSERVE_HEAL));
        k.set(f(162,false,true,true,5,h(4,162,900,901,true)));eq(new Result(State.LOGGED,false,0),x.update(4,162,Phase.OBSERVE_HEAL));
        k.set(f(163,false,true,true,5,h(5,163,900,940,true)));eq(new Result(State.RESERVED,true,0),x.update(5,163,Phase.OBSERVE_HEAL));
        k.set(ally(164,12.001));state(State.STALE,x.update(6,164,Phase.AIM));
        k.set(ally(165,12));state(State.WINDUP,x.update(7,165,Phase.AIM));
        k.set(f(172,false,false,true,12,null));state(State.STALE,x.update(8,172,Phase.FINISH));eq(0,k.calls);
        k.set(ally(173,12));state(State.WINDUP,x.update(9,173,Phase.AIM));
        k.set(ally(180,12));k.hp=400;eq(new Result(State.HEALED,true,100),x.update(10,180,Phase.FINISH));eq(false,k.last.reserve());
        state(State.REPLAY,x.update(10,180,Phase.FINISH));
        k.set(ally(279,12));state(State.NOT_READY,x.update(11,279,Phase.AIM));
        k.set(f(280,true,false,true,0,null));state(State.WINDUP,x.update(12,280,Phase.AIM));
        k.set(f(287,true,false,true,0,null));k.hp=399;eq(new Result(State.HEALED,true,100),x.update(13,287,Phase.FINISH));
        k.set(ally(387,12));state(State.WINDUP,x.update(14,387,Phase.AIM));
        k.set(ally(394,12));eq(new Result(State.HEALED,false,115),x.update(15,394,Phase.FINISH));eq(true,k.last.reserve());
        k.set(f(442,false,true,true,5,h(6,442,200,300,true)));state(State.LOGGED,x.update(16,442,Phase.OBSERVE_HEAL));
        k.set(f(443,false,true,true,5,h(7,443,100,200,true)));state(State.RESERVED,x.update(17,443,Phase.OBSERVE_HEAL));
        k.set(ally(494,12));state(State.WINDUP,x.update(18,494,Phase.AIM));
        k.set(ally(501,12));k.hp=998;eq(new Result(State.HEALED,true,2),x.update(19,501,Phase.FINISH));
        k.set(ally(601,12));state(State.WINDUP,x.update(20,601,Phase.AIM));
        k.set(ally(608,12));k.unsure=true;k.hp=300;state(State.UNKNOWN,x.update(21,608,Phase.FINISH));
        state(State.OFF,x.update(22,609,Phase.AIM));eq(5,k.calls);
        System.out.println("PASS F074 genuine reserved low-HP triage, no overheal farm or recipient replay");
    }
}
