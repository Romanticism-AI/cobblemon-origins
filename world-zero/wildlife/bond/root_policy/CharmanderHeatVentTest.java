package origins.partybond.root;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.CharmanderHeatVent.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class CharmanderHeatVentTest {
    static final UUID OWNER=new UUID(65,1),PET_ID=new UUID(65,2),ITEM=new UUID(65,3),GEN=new UUID(65,4),ALT=new UUID(65,5);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),ROOM=new Object(),STACK=new Object(),EVAL=new Object();
    static final Weapon REAL=new Weapon(FOCUS,ITEM,GEN,OWNER,STACK,true);
    static final V EYE=new V(0,65,0);
    static Mage m(int tick,Weapon gear,boolean combat){
        var r=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:charmander",true,true,true,true);
        return new Mage(r,PlayerClass.MAGE,true,PET_ID,BOND,REV,LIFE,ROOM,EYE,0,1,true,combat,true,gear);
    }
    static Rival t(int id,double x,double z,boolean pve){
        return new Rival(new UUID(650,id),new Object(),ROOM,new V(x,65,z),pve,true,true,true);
    }
    static Hit hit(int id,int tick,Skill s,Rival r,boolean proc){
        return new Hit(new UUID(651,id),s,EVAL,ACTOR,r,tick,true,true,proc);
    }
    static class Fixture implements Host {
        Frame a,b;int reads,calls;boolean unknown;Plan last;
        void set(int tick,Weapon gear,Hit h,List<Rival> r,List<Rival> t){
            var mage=m(tick,gear,true);a=new Frame(mage,h,true,r);b=new Frame(mage,h,true,t);reads=0;
        }
        public Frame current(UUID owner,int tick,Step step){eq(OWNER,owner);return reads++==0?a:b;}
        public Commit ventOnce(Frame f,Plan p){
            if(f!=b||!OWNER.equals(p.owner()))throw new AssertionError();
            last=p;calls++;if(unknown)throw new IllegalStateException();
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception {
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var path=Path.of(args[1]);var h=new Fixture();
        state(State.OFF,CharmanderHeatVent.candidateOnly(false,null,null,null,null,null).update(0,0,Step.AIM));
        try{CharmanderHeatVent.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var x=CharmanderHeatVent.candidateOnly(true,roots,SERVER,OWNER,h,path);
        var target=t(1,0,3,true);var wide=t(2,1.6,3,true);var length=t(3,.8,5,true);
        var tooWide=t(4,.8001,5,true);var pvp=t(5,0,3,false);var list=new ArrayList<Rival>();
        for(int i=6;i<39;i++)list.add(t(i,0,3,true));list.addAll(List.of(target,wide,length,tooWide,pvp,target));
        var reverse=new ArrayList<>(list);Collections.reverse(reverse);
        h.set(0,null,hit(0,0,Skill.EMBER,target,false),list,reverse);
        h.a=new Frame(m(0,null,false),h.a.earned(),true,list);state(State.STALE,x.update(0,0,Step.IMPACT));
        h.set(1,null,hit(1,1,Skill.EMBER,target,true),list,reverse);state(State.INVALID,x.update(1,1,Step.IMPACT));
        h.set(2,null,hit(2,2,Skill.SMOKE_STEP,target,false),list,reverse);state(State.INVALID,x.update(2,2,Step.IMPACT));
        h.set(3,null,hit(3,3,Skill.EMBER,target,false),list,reverse);eq(1,x.update(3,3,Step.IMPACT).heat());
        h.set(4,null,hit(3,4,Skill.EMBER,wide,false),list,reverse);state(State.REPLAY,x.update(4,4,Step.IMPACT));
        h.set(5,null,hit(4,5,Skill.FIRELINE,target,false),list,reverse);eq(2,x.update(5,5,Step.IMPACT).heat());
        h.set(6,null,hit(5,6,Skill.EMBER,target,false),list,reverse);eq(3,x.update(6,6,Step.IMPACT).heat());
        h.set(7,null,hit(6,7,Skill.EMBER,target,false),list,reverse);eq(3,x.update(7,7,Step.IMPACT).heat());
        h.set(8,new Weapon(FOCUS,ITEM,GEN,ALT,STACK,true),null,list,reverse);state(State.STALE,x.update(8,8,Step.AIM));
        h.set(9,REAL,null,list,reverse);eq(new Result(State.WINDUP,3,0,Shape.COLLAR,0),x.update(9,9,Step.AIM));
        h.set(13,new Weapon(FOCUS,ITEM,ALT,OWNER,STACK,true),null,list,reverse);state(State.STALE,x.update(10,13,Step.VENT));
        h.set(14,REAL,null,list,reverse);state(State.WINDUP,x.update(11,14,Step.AIM));
        h.set(18,REAL,null,list,reverse);eq(new Result(State.CONSUMED,0,3,Shape.COLLAR,35),x.update(12,18,Step.VENT));
        eq(true,h.last.targets().contains(length));eq(false,h.last.targets().contains(wide));eq(1,h.calls);
        state(State.REPLAY,x.update(12,18,Step.VENT));
        h.set(19,null,hit(7,19,Skill.HEAT_VENT,target,false),list,reverse);state(State.INVALID,x.update(13,19,Step.IMPACT));
        h.set(30,null,hit(8,30,Skill.EMBER,target,false),list,reverse);eq(1,x.update(14,30,Step.IMPACT).heat());
        h.set(197,null,null,list,reverse);state(State.NOT_READY,x.update(15,197,Step.AIM));
        h.set(198,null,null,list,reverse);eq(new Result(State.WINDUP,0,0,Shape.BASE,0),x.update(16,198,Step.AIM));
        h.set(202,null,null,list,reverse);eq(new Result(State.CONSUMED,0,0,Shape.BASE,35),x.update(17,202,Step.VENT));
        eq(true,h.last.targets().contains(wide));eq(false,h.last.targets().contains(length));eq(2,h.calls);
        h.set(382,null,null,List.of(),List.of());state(State.WINDUP,x.update(18,382,Step.AIM));
        h.set(386,null,null,List.of(),List.of());h.unknown=true;state(State.UNKNOWN,x.update(19,386,Step.VENT));
        state(State.OFF,x.update(20,387,Step.VENT));eq(3,h.calls);
        System.out.println("PASS F065 exact Blaze heat and scoped Heat Vent/Cinderrail geometry");
    }
}
