package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.EkansCoilvenom.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class EkansCoilvenomTest {
    static final UUID OWNER=new UUID(70,1),PET_ID=new UUID(70,2),FOE_ID=new UUID(70,3);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),FOE=new Object(),AUTH=new Object();
    static Frame f(int tick,PlayerClass role,Object foe,boolean pve,boolean visible,int b){
        var r=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,"cobblemon:ekans",true,true,true,true);
        return new Frame(new Rogue(r,role,true,PET_ID,BOND,REV,LIFE,ROOM,new V(0,65,0)),
            new Target(FOE_ID,foe,ROOM,new V(0,65,3),true,pve,true,visible,true),AUTH,b);
    }
    static Frame plain(int tick){return f(tick,PlayerClass.ROGUE,FOE,true,true,1000);}
    static class Fixture implements Host {
        Frame a,b;int reads,attacks,pulses;boolean cleansed,unknown;Plan last;
        void set(Frame w){a=w;b=w;reads=0;}
        public Frame current(UUID owner,int tick,Step step,Skill s){eq(OWNER,owner);return reads++==0?a:b;}
        public boolean doseStillEligible(Frame f,long id,int tick){return !cleansed;}
        public Commit mainAttackOnce(Frame f,Plan p,Skill s){
            if(f!=b||!p.allowExternalProcs()||p.ordinal()!=-1)throw new AssertionError();
            attacks++;last=p;if(unknown)throw new IllegalStateException();
            return Commit.HIT;
        }
        public Commit dosePulseOnce(Frame f,Plan p){
            if(f!=b||p.allowExternalProcs()||p.basisPercent()!=15)throw new AssertionError();
            pulses++;last=p;return Commit.HIT;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception {
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var path=Path.of(args[1]);var h=new Fixture();
        state(State.OFF,EkansCoilvenom.candidateOnly(false,null,null,null,null,null).update(0,0,Step.AIM,Skill.NEEDLE));
        try{EkansCoilvenom.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var x=EkansCoilvenom.candidateOnly(true,roots,SERVER,OWNER,h,path);
        h.set(f(0,PlayerClass.WARRIOR,FOE,true,true,1000));state(State.STALE,x.update(0,0,Step.AIM,Skill.NEEDLE));
        h.set(f(1,PlayerClass.ROGUE,FOE,false,true,1000));state(State.STALE,x.update(1,1,Step.AIM,Skill.NEEDLE));
        h.set(plain(2));state(State.WINDUP,x.update(2,2,Step.AIM,Skill.NEEDLE));
        h.set(plain(6));state(State.HIT,x.update(3,6,Step.FINISH,Skill.NEEDLE));eq(90,h.last.basisPercent());
        h.set(plain(26));eq(new Result(State.PULSE,1,106,false),x.update(4,26,Step.TICK_DOSE,null));
        state(State.REPLAY,x.update(4,26,Step.TICK_DOSE,null));
        h.set(plain(46));eq(new Result(State.PULSE,2,106,false),x.update(5,46,Step.TICK_DOSE,null));
        h.set(plain(66));eq(new Result(State.PULSE,3,106,false),x.update(6,66,Step.TICK_DOSE,null));
        h.set(plain(86));eq(new Result(State.PULSE,4,106,false),x.update(7,86,Step.TICK_DOSE,null));eq(4,h.pulses);
        h.set(plain(87));eq(new Result(State.MATURED,4,106,false),x.update(8,87,Step.TICK_DOSE,null));eq(4,h.pulses);
        h.set(plain(88));state(State.WINDUP,x.update(9,88,Step.AIM,Skill.TURN));
        h.set(plain(93));eq(new Result(State.HIT,4,-1,true),x.update(10,93,Step.FINISH,Skill.TURN));eq(140,h.last.basisPercent());
        h.set(plain(94));state(State.NOT_READY,x.update(11,94,Step.TICK_DOSE,null));eq(4,h.pulses);
        h.set(plain(95));state(State.WINDUP,x.update(12,95,Step.AIM,Skill.NEEDLE));
        h.set(plain(99));state(State.HIT,x.update(13,99,Step.FINISH,Skill.NEEDLE));
        h.set(plain(139));eq(new Result(State.PULSE,1,199,false),x.update(14,139,Step.TICK_DOSE,null)); // no missed first catch-up
        h.set(f(179,PlayerClass.ROGUE,FOE,true,true,400));state(State.WINDUP,x.update(15,179,Step.AIM,Skill.NEEDLE));
        h.set(f(183,PlayerClass.ROGUE,FOE,true,true,400));state(State.HIT,x.update(16,183,Step.FINISH,Skill.NEEDLE));
        h.set(f(203,PlayerClass.ROGUE,FOE,true,true,200));eq(new Result(State.PULSE,1,283,false),x.update(17,203,Step.TICK_DOSE,null));
        eq(1000,h.last.basePower());eq(6,h.pulses);
        h.set(plain(223));h.cleansed=true;state(State.NOT_READY,x.update(18,223,Step.TICK_DOSE,null));h.cleansed=false;
        h.set(plain(293));state(State.WINDUP,x.update(19,293,Step.AIM,Skill.TURN));
        h.set(plain(298));eq(new Result(State.HIT,0,-1,false),x.update(20,298,Step.FINISH,Skill.TURN));eq(80,h.last.basisPercent());
        h.set(plain(299));state(State.WINDUP,x.update(21,299,Step.AIM,Skill.NEEDLE));
        h.set(plain(303));h.unknown=true;state(State.UNKNOWN,x.update(22,303,Step.FINISH,Skill.NEEDLE));
        state(State.OFF,x.update(23,304,Step.AIM,Skill.NEEDLE));
        System.out.println("PASS F070 exact safe Needle pulse cadence, mature no-hit and owned Venom Turn spend");
    }
}
