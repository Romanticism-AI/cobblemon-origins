package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.GibleFissureLine.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class GibleFissureLineTest {
    static final UUID OWNER=new UUID(72,1),PET_ID=new UUID(72,2),FOE_ID=new UUID(72,3);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),FOE=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),GEO=new Object();
    static final V EYE=new V(0,66,0);
    static final Pair LINE=new Pair(new V(-2.5,65,4),new V(2.5,65,4));
    static Rogue r(int tick,PlayerClass role,Object life){
        return new Rogue(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:gible",true,true,true,true),role,Affinity.DRAGON,PET_ID,BOND,REV,life,ROOM,EYE,true);
    }
    static Motion m(int id,int tick,Kind kind,boolean visible,boolean trueSweep,double height){
        return new Motion(new UUID(720,id),new Object(),FOE_ID,FOE,ROOM,kind,new V(0,height,2),new V(0,height,6),
            .25f,1.6f,tick,true,trueSweep,visible);
    }
    static Melee h(int id,int tick,Object src,boolean reflected){
        return new Melee(new UUID(721,id),new Object(),FOE_ID,src,ACTOR,ROOM,tick,true,true,reflected,false);
    }
    static class Fixture implements Host {
        Frame a,b;int reads,alarms,reflections;boolean unknown;
        void set(int tick,Pair p,Motion m,Melee h){a=new Frame(r(tick,PlayerClass.ROGUE,LIFE),p,m,h);b=a;reads=0;}
        public Frame current(UUID owner,int tick,Step step){eq(OWNER,owner);return reads++==0?a:b;}
        public Geometry validateGeometry(Rogue r,Pair p,int tick){
            return new Geometry(GEO,WORLD,ROOM,p,tick,true,true,true,true);
        }
        public Commit warnOnce(Frame f,Warning w){
            if(f!=b||f.motion()!=w.motion()||!OWNER.equals(w.owner()))throw new AssertionError();
            alarms++;return Commit.APPLIED;
        }
        public Commit reflectOnce(Frame f,Reflection d){
            if(f!=b||d.hit()!=b.attack()||d.percentOfBasePower()!=15)throw new AssertionError();
            reflections++;if(unknown)throw new IllegalStateException();
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void status(Status a,Result b){eq(a,b.status());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var path=Path.of(args[1]);var f=new Fixture();
        status(Status.OFF,GibleFissureLine.candidateOnly(false,null,null,null,null,null).dispatch(0,0,Step.AIM));
        try{GibleFissureLine.candidateOnly(true,roots,SERVER,OWNER,f,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var g=GibleFissureLine.candidateOnly(true,roots,SERVER,OWNER,f,path);
        f.set(0,LINE,null,null);f.a=new Frame(r(0,PlayerClass.WARRIOR,LIFE),LINE,null,null);
        status(Status.STALE,g.dispatch(0,0,Step.AIM));
        f.set(1,new Pair(new V(-2.5,65,8),new V(2.5,65,8)),null,null);status(Status.INVALID,g.dispatch(1,1,Step.AIM));
        f.set(2,LINE,null,null);status(Status.AIMING,g.dispatch(2,2,Step.AIM));
        f.set(9,null,null,null);eq(new Result(Status.LAID,new Line(3,LINE,109),0),g.dispatch(3,9,Step.FINISH));
        f.set(10,null,m(1,10,Kind.NORMAL,false,true,65),null);status(Status.NO_EFFECT,g.dispatch(4,10,Step.CROSS));
        f.set(11,null,m(2,11,Kind.NORMAL,true,false,65),null);status(Status.NO_EFFECT,g.dispatch(5,11,Step.CROSS));
        f.set(12,null,m(3,12,Kind.PLAYER,true,true,65),null);status(Status.NO_EFFECT,g.dispatch(6,12,Step.CROSS));
        f.set(13,null,m(4,13,Kind.NORMAL,true,true,69),null);status(Status.NO_EFFECT,g.dispatch(7,13,Step.CROSS));
        f.set(14,null,null,h(1,14,FOE,false));status(Status.NO_EFFECT,g.dispatch(8,14,Step.MELEE));
        f.set(15,null,m(5,15,Kind.NORMAL,true,true,65),null);status(Status.WARNED,g.dispatch(9,15,Step.CROSS));eq(1,f.alarms);
        f.set(16,null,m(6,16,Kind.NORMAL,true,true,65),null);status(Status.NO_EFFECT,g.dispatch(10,16,Step.CROSS));
        f.set(17,null,null,h(2,17,new Object(),false));status(Status.NO_EFFECT,g.dispatch(11,17,Step.MELEE));
        f.set(18,null,null,h(3,18,FOE,true));status(Status.NO_EFFECT,g.dispatch(12,18,Step.MELEE));
        var hit=h(4,19,FOE,false);f.set(19,null,null,hit);
        eq(new Result(Status.REFLECTED,new Line(3,LINE,109),15),g.dispatch(13,19,Step.MELEE));
        f.set(19,null,null,hit);status(Status.REPLAY,g.dispatch(14,19,Step.MELEE));eq(1,f.reflections);
        f.set(20,null,null,h(5,20,FOE,false));status(Status.NO_EFFECT,g.dispatch(15,20,Step.MELEE));
        f.set(109,null,null,h(6,109,FOE,false));status(Status.NO_EFFECT,g.dispatch(16,109,Step.MELEE));
        f.set(189,LINE,null,null);status(Status.AIMING,g.dispatch(17,189,Step.AIM));
        f.set(196,null,null,null);status(Status.LAID,g.dispatch(18,196,Step.FINISH));
        f.set(197,null,m(7,197,Kind.NORMAL,true,true,65),null);status(Status.WARNED,g.dispatch(19,197,Step.CROSS));
        f.set(198,null,null,h(7,198,FOE,false));status(Status.NO_EFFECT,g.dispatch(20,198,Step.MELEE));
        f.set(199,null,null,h(8,199,FOE,false));f.unknown=true;status(Status.UNKNOWN,g.dispatch(21,199,Step.MELEE));
        status(Status.OFF,g.dispatch(22,200,Step.MELEE));eq(2,f.reflections);
        System.out.println("PASS F072 exact Fissure warning and same crossed melee Rough Skin");
    }
}
