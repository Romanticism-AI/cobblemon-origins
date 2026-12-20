package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.RaltsEmpathicWard.*;
import static origins.partybond.root.PidgeyKeenEye.V;

public final class RaltsEmpathicWardTest {
    static final UUID OWNER=new UUID(18,1),PET_ID=new UUID(18,2),ALLY_ID=new UUID(18,3),OTHER=new UUID(18,4),OLD=new UUID(18,5);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),POKEPARTY=new Object(),
        PET=new Object(),ALLY=new Object(),ALLY_SESSION=new Object(),ALLY_LIFE=new Object(),ROOM=new Object(),PARTY=new Object(),
        BOND=new Object(),LIFE=new Object(),PROFILE=new Object(),CONSENT=new Object(),RAY=new Object(),EVAL=new Object();
    static final V EYE=new V(0,65,0);
    static Frame f(int tick,Object party,boolean self,boolean consent,Object allySession,double distance,PlayerClass role){
        var root=new Read(SERVER,WORLD,ACTOR,SESSION,POKEPARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,"cobblemon:ralts",
            true,true,true,true);var caster=new Priest(root,role,Affinity.PSYCHIC,PET_ID,BOND,LIFE,PROFILE,ROOM,true,party,EYE,true);
        var target=new Recipient(self?OWNER:ALLY_ID,self?ACTOR:ALLY,self?SESSION:allySession,self?LIFE:ALLY_LIFE,
            ROOM,party,self?null:CONSENT,new V(0,65,distance),true,true,consent);
        return new Frame(caster,target);
    }
    static Frame ally(int tick){return f(tick,PARTY,false,true,ALLY_SESSION,10,PlayerClass.PRIEST);}
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    static final class HostFake implements Host {
        Frame a,b;int reads,wardReads,writes;int h=100,max=1000,remaining;boolean blocked,changed,unknown;Plan plan;
        void set(Frame f){a=f;b=f;reads=0;wardReads=0;}
        public Frame current(UUID p,int tick,Step step){eq(OWNER,p);return reads++==0?a:b;}
        public Ray observeRay(Frame f,int tick){
            return new Ray(RAY,WORLD,ROOM,ACTOR,f.target().actor(),tick,EYE,f.target().contact(),true,!blocked);
        }
        public WardRead readPowerAndExistingWard(Frame f,int tick){
            return new WardRead(EVAL,ACTOR,f.target().actor(),f.target().life(),tick,h+(changed&&wardReads++>0?1:0),max,
                remaining==0?null:OLD,remaining);
        }
        public Commit replaceWardOnce(Plan p){
            if(p.frame()!=b||!OWNER.equals(p.owner())||!b.target().account().equals(p.recipient())
                ||p.amount()<=p.before().remaining()||p.amount()>(long)p.before().maxHP()*6/100)throw new AssertionError();
            writes++;plan=p;
            if(unknown)throw new IllegalStateException("ambiguous");
            return Commit.APPLIED;
        }
    }
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var catalog=Path.of(args[1]);var h=new HostFake();
        state(State.OFF,RaltsEmpathicWard.candidateOnly(false,null,null,null,null,null).update(0,0,Step.LINK));
        try{RaltsEmpathicWard.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError("pin");}
        catch(java.io.IOException expected){}
        var r=RaltsEmpathicWard.candidateOnly(true,roots,SERVER,OWNER,h,catalog);
        h.set(f(0,PARTY,true,true,SESSION,0,PlayerClass.PRIEST));state(State.STALE,r.update(0,0,Step.LINK));
        h.set(f(1,null,false,true,ALLY_SESSION,5,PlayerClass.PRIEST));state(State.STALE,r.update(1,1,Step.LINK));
        h.set(f(2,PARTY,false,true,ALLY_SESSION,10.001,PlayerClass.PRIEST));state(State.STALE,r.update(2,2,Step.LINK));
        h.set(f(3,PARTY,false,true,ALLY_SESSION,5,PlayerClass.MAGE));state(State.STALE,r.update(3,3,Step.LINK));
        h.set(ally(4));eq(new Result(State.LINKED,ALLY_ID,164,0),r.update(4,4,Step.LINK));
        h.set(ally(5));state(State.WINDUP,r.update(5,5,Step.WARD_AIM));
        h.set(ally(10));state(State.INVALID,r.update(6,10,Step.WARD_FINISH));
        h.set(ally(11));eq(new Result(State.SHIELDED,ALLY_ID,91,60),r.update(7,11,Step.WARD_FINISH));
        eq(true,h.plan.linked());eq(1,h.writes);
        state(State.REPLAY,r.update(7,11,Step.WARD_FINISH));
        h.set(ally(12));state(State.COOLDOWN,r.update(8,12,Step.WARD_AIM));
        h.set(f(13,PARTY,false,false,ALLY_SESSION,8,PlayerClass.PRIEST));state(State.STALE,r.update(9,13,Step.CHECK_LINK));
        h.set(ally(14));state(State.UNLINKED,r.update(10,14,Step.CHECK_LINK));
        h.set(ally(244));state(State.LINKED,r.update(11,244,Step.LINK));
        h.set(ally(291));state(State.WINDUP,r.update(12,291,Step.WARD_AIM));
        h.set(f(297,PARTY,false,true,new Object(),8,PlayerClass.PRIEST));state(State.STALE,r.update(13,297,Step.WARD_FINISH));eq(1,h.writes);
        h.set(ally(298));state(State.WINDUP,r.update(14,298,Step.WARD_AIM));
        h.set(ally(304));h.remaining=65;state(State.KEPT,r.update(15,304,Step.WARD_FINISH));eq(1,h.writes);
        h.set(ally(404));state(State.UNLINKED,r.update(16,404,Step.CHECK_LINK));
        h.remaining=0;h.max=4000;
        h.set(f(584,null,true,false,SESSION,0,PlayerClass.PRIEST));state(State.WINDUP,r.update(17,584,Step.WARD_AIM));
        h.set(f(590,null,true,false,SESSION,0,PlayerClass.PRIEST));eq(new Result(State.SHIELDED,OWNER,670,45),r.update(18,590,Step.WARD_FINISH));
        eq(true,h.plan.solo());eq(2,h.writes);
        h.set(ally(870));state(State.WINDUP,r.update(19,870,Step.WARD_AIM));
        h.set(ally(876));h.blocked=true;state(State.STALE,r.update(20,876,Step.WARD_FINISH));h.blocked=false;
        h.set(ally(877));state(State.WINDUP,r.update(21,877,Step.WARD_AIM));
        h.set(ally(883));h.changed=true;state(State.STALE,r.update(22,883,Step.WARD_FINISH));h.changed=false;
        h.set(ally(884));state(State.WINDUP,r.update(23,884,Step.WARD_AIM));
        h.set(ally(890));h.unknown=true;state(State.UNKNOWN,r.update(24,890,Step.WARD_FINISH));
        state(State.OFF,r.update(25,891,Step.LINK));eq(3,h.writes);
        h.unknown=false;
        var other=RaltsEmpathicWard.candidateOnly(true,roots,SERVER,OWNER,h,catalog);
        h.set(ally(0));state(State.WINDUP,other.update(0,0,Step.WARD_AIM));
        h.set(ally(6));eq(new Result(State.SHIELDED,ALLY_ID,86,70),other.update(1,6,Step.WARD_FINISH));
        eq(false,h.plan.linked());
        h.set(ally(286));state(State.LINKED,other.update(2,286,Step.LINK));
        h.set(ally(287));state(State.WINDUP,other.update(3,287,Step.WARD_AIM));
        h.set(ally(293));eq(new Result(State.SHIELDED,ALLY_ID,373,80),other.update(4,293,Step.WARD_FINISH));
        eq(true,h.plan.linked());
        System.out.println("PASS F018 exact Ralts single link, ward cap/no stacking, consent and lifecycle");
    }
}
