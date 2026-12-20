package origins.partybond.root;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.SeelDivingRescue.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class SeelDivingRescueTest {
    static final UUID OWNER=new UUID(20,1),PET_ID=new UUID(20,2),ALLY_ID=new UUID(20,3);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ALLY=new Object(),ALLY_SESSION=new Object(),ALLY_LIFE=new Object(),GROUP=new Object(),ROOM=new Object(),
        LIFE=new Object(),REV=new Object(),BOND=new Object(),CONSENT=new Object(),RAY=new Object(),HEALTH=new Object(),STATUS=new Object();
    static final V EYE=new V(0,65,0);
    static Frame frame(int tick,boolean self,boolean allies,boolean consent,double d,Object session,PlayerClass role){
        var read=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,"cobblemon:seel",true,true,true,true);
        var p=new Priest(read,role,true,PET_ID,BOND,LIFE,REV,allies?GROUP:null,ROOM,EYE,true,allies,true);
        var r=new Recipient(self?OWNER:ALLY_ID,self?ACTOR:ALLY,self?SESSION:session,self?LIFE:ALLY_LIFE,allies?GROUP:null,
            ROOM,CONSENT,new V(0,65,d),true,true,consent);
        return new Frame(p,r);
    }
    static Frame ally(int tick){return frame(tick,false,true,true,8,ALLY_SESSION,PlayerClass.PRIEST);}
    static Effect fx(int id,Kind type,int until,boolean removable,boolean script){
        return new Effect(new UUID(200,id),new Object(),ALLY,ALLY_LIFE,type,until,true,removable,script);
    }
    static class Authority implements Host {
        Frame a,b;int reads,healthReads,effectReads,hp=10,max=100,power=100,heals;boolean blocked,changed,ambiguous;
        List<Effect> list=List.of(),next=List.of();Plan last;
        void set(Frame x,List<Effect> s){a=x;b=x;list=s;next=s;reads=healthReads=effectReads=0;}
        public Frame current(UUID p,int tick,Step step){eq(OWNER,p);return reads++==0?a:b;}
        public Ray ray(Frame f,int tick){return new Ray(RAY,WORLD,ROOM,ACTOR,f.target().actor(),tick,EYE,f.target().contact(),true,!blocked);}
        public Health nativeHealth(Frame f,int tick){
            return new Health(HEALTH,ACTOR,f.target().actor(),f.target().life(),tick,hp+(changed&&healthReads++>0?1:0),max,power);
        }
        public Effects nativeEffects(Frame f,int tick){
            return new Effects(STATUS,f.target().actor(),f.target().life(),tick,true,effectReads++==0?list:next);
        }
        public Commit rescueOnce(Plan p){
            if(p.scope()!=b||!p.recipient().equals(b.target().owner())||p.heal()>max-hp)throw new AssertionError();
            heals++;last=p;
            if(ambiguous)throw new IllegalStateException("ambiguous");
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void status(Status a,Result b){eq(a,b.status());}
    public static void main(String[] args)throws Exception {
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var path=Path.of(args[1]);var h=new Authority();
        status(Status.OFF,SeelDivingRescue.candidateOnly(false,null,null,null,null,null).rescue(0,0,Step.AIM));
        try{SeelDivingRescue.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError("wrong catalog");}
        catch(java.io.IOException expected){}
        var s=SeelDivingRescue.candidateOnly(true,roots,SERVER,OWNER,h,path);
        h.set(frame(0,false,true,true,8,ALLY_SESSION,PlayerClass.MAGE),List.of());status(Status.STALE,s.rescue(0,0,Step.AIM));
        h.set(frame(1,true,true,true,0,ALLY_SESSION,PlayerClass.PRIEST),List.of());status(Status.STALE,s.rescue(1,1,Step.AIM));
        h.set(frame(2,false,true,true,8.01,ALLY_SESSION,PlayerClass.PRIEST),List.of());status(Status.STALE,s.rescue(2,2,Step.AIM));
        h.set(ally(3),List.of());status(Status.WINDUP,s.rescue(3,3,Step.AIM));
        h.set(frame(10,false,true,false,8,ALLY_SESSION,PlayerClass.PRIEST),List.of());status(Status.STALE,s.rescue(4,10,Step.FINISH));
        h.set(ally(11),List.of());status(Status.WINDUP,s.rescue(5,11,Step.AIM));
        h.set(frame(18,false,true,true,8,new Object(),PlayerClass.PRIEST),List.of());status(Status.STALE,s.rescue(6,18,Step.FINISH));
        h.set(ally(19),List.of());status(Status.WINDUP,s.rescue(7,19,Step.AIM));
        h.set(ally(25),List.of());status(Status.NOT_READY,s.rescue(8,25,Step.FINISH));
        var longSlow=fx(1,Kind.SLOW,140,true,false);var shortSlow=fx(2,Kind.SLOW,60,true,false);
        var root=fx(3,Kind.ROOT,999,true,false);var script=fx(4,Kind.SLOW,9999,true,true);
        var sealed=fx(5,Kind.SLOW,999,false,false);var boss=fx(6,Kind.BOSS_MECHANIC,9999,true,false);
        h.set(ally(26),List.of(shortSlow,longSlow,root,script,sealed,boss));h.next=List.of(script,boss,root,longSlow,shortSlow,sealed);
        eq(new Result(Status.RESCUED,ALLY_ID,78,true),s.rescue(9,26,Step.FINISH));eq(longSlow,h.last.remove());
        status(Status.REPLAY,s.rescue(9,26,Step.FINISH));eq(1,h.heals);
        h.set(ally(325),List.of());status(Status.NOT_READY,s.rescue(10,325,Step.AIM));
        h.set(frame(326,true,false,false,0,ALLY_SESSION,PlayerClass.PRIEST),List.of());status(Status.WINDUP,s.rescue(11,326,Step.AIM));
        h.set(frame(333,true,false,false,0,ALLY_SESSION,PlayerClass.PRIEST),List.of());
        eq(new Result(Status.RESCUED,OWNER,55,false),s.rescue(12,333,Step.FINISH));
        h.set(ally(633),List.of());status(Status.WINDUP,s.rescue(13,633,Step.AIM));
        h.set(ally(640),List.of());h.changed=true;status(Status.STALE,s.rescue(14,640,Step.FINISH));h.changed=false;
        h.set(ally(641),List.of());status(Status.WINDUP,s.rescue(15,641,Step.AIM));
        h.set(ally(648),List.of());h.blocked=true;status(Status.STALE,s.rescue(16,648,Step.FINISH));h.blocked=false;
        h.set(ally(649),List.of());status(Status.WINDUP,s.rescue(17,649,Step.AIM));
        h.set(ally(656),List.of());h.hp=100;status(Status.EMPTY,s.rescue(18,656,Step.FINISH));
        h.set(ally(657),List.of());status(Status.WINDUP,s.rescue(19,657,Step.AIM));
        h.set(ally(664),List.of(fx(9,Kind.SLOW,900,true,false)));
        eq(new Result(Status.RESCUED,ALLY_ID,0,true),s.rescue(20,664,Step.FINISH));eq(3,h.heals);
        h.set(ally(964),List.of());status(Status.WINDUP,s.rescue(21,964,Step.AIM));
        h.set(ally(971),List.of());h.hp=97;h.ambiguous=true;
        status(Status.UNKNOWN,s.rescue(22,971,Step.FINISH));eq(3,h.last.heal());status(Status.OFF,s.rescue(23,972,Step.FINISH));
        eq(4,h.heals);
        System.out.println("PASS F020 exact Diving Rescue consent, heal cap, and one removable non-scripted slow");
    }
}
