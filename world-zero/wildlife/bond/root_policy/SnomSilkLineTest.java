package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.SnomSilkLine.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class SnomSilkLineTest {
    static final UUID OWNER=new UUID(23,1),PET_ID=new UUID(23,2),FOE_ID=new UUID(23,3),ELITE_ID=new UUID(23,4);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),FOE=new Object(),ELITE=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),
        BOND=new Object(),GEOM=new Object(),CHANGE=new Object();
    static final V EYE=new V(0,66,0);
    static final Pair LINE=new Pair(new V(-2.5,65,0),new V(2.5,65,0));
    static Mage m(int tick,PlayerClass role,Object life){
        return new Mage(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:snom",true,true,true,true),role,Affinity.BUG,PET_ID,BOND,REV,life,ROOM,EYE,true);
    }
    static Motion c(int id,int tick,Kind k,UUID uuid,Object rival,V a,V b,boolean swept){
        return new Motion(new UUID(230,id),new Object(),uuid,rival,ROOM,k,a,b,.25f,1.6f,tick,true,swept);
    }
    static Motion crossing(int id,int tick,Kind k,UUID uuid,Object r){
        return c(id,tick,k,uuid,r,new V(0,65,-2),new V(0,65,2),true);
    }
    static class Fixture implements Host {
        Frame a,b;int reads,calls;boolean stale,loaded=true,uncertain;Plan out;
        void set(int tick,Pair p,Motion v){a=new Frame(m(tick,PlayerClass.MAGE,LIFE),p,v);b=a;reads=0;}
        public Frame current(UUID owner,int tick,Step step){eq(OWNER,owner);return reads++==0?a:b;}
        public Geometry validateGeometry(Mage m,Pair p,int tick){
            return new Geometry(stale&&reads>1?CHANGE:GEOM,WORLD,ROOM,p,tick,loaded,true,true,true);
        }
        public Commit slowOnce(Frame current,Plan p){
            if(current!=b||p.target()!=b.motion()||!p.owner().equals(OWNER))throw new AssertionError();
            out=p;calls++;
            if(uncertain)throw new IllegalStateException("ambiguous");
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void status(Status a,Result b){eq(a,b.status());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var p=Path.of(args[1]);var f=new Fixture();
        status(Status.OFF,SnomSilkLine.candidateOnly(false,null,null,null,null,null).dispatch(0,0,Step.AIM));
        try{SnomSilkLine.candidateOnly(true,roots,SERVER,OWNER,f,Path.of(args[0]));throw new AssertionError("pin");}
        catch(java.io.IOException expected){}
        var s=SnomSilkLine.candidateOnly(true,roots,SERVER,OWNER,f,p);
        f.set(0,LINE,null);f.a=new Frame(m(0,PlayerClass.WARRIOR,LIFE),LINE,null);
        status(Status.STALE,s.dispatch(0,0,Step.AIM));
        f.set(1,new Pair(LINE.a(),new V(2.501,65,0)),null);status(Status.INVALID,s.dispatch(1,1,Step.AIM));
        f.set(2,new Pair(new V(0,65,9),new V(1,65,9)),null);status(Status.INVALID,s.dispatch(2,2,Step.AIM));
        f.set(3,LINE,null);f.loaded=false;status(Status.STALE,s.dispatch(3,3,Step.AIM));f.loaded=true;
        f.set(4,LINE,null);status(Status.AIMING,s.dispatch(4,4,Step.AIM));
        f.set(10,LINE,null);status(Status.NOT_READY,s.dispatch(5,10,Step.FINISH));
        f.set(11,null,null);eq(new Result(Status.LAID,new Line(6,LINE,131),0,0),s.dispatch(6,11,Step.FINISH));
        f.set(12,null,c(1,12,Kind.NORMAL,FOE_ID,FOE,new V(0,68,-2),new V(0,68,2),true));status(Status.NO_EFFECT,s.dispatch(7,12,Step.CROSS));
        f.set(13,null,c(2,13,Kind.NORMAL,FOE_ID,FOE,new V(0,65,-2),new V(0,65,2),false));status(Status.NO_EFFECT,s.dispatch(8,13,Step.CROSS));
        f.set(14,null,c(3,14,Kind.NORMAL,FOE_ID,FOE,new V(0,65,0),new V(0,65,.5),true));status(Status.NO_EFFECT,s.dispatch(9,14,Step.CROSS));
        f.set(15,null,crossing(4,15,Kind.BOSS,FOE_ID,FOE));status(Status.NO_EFFECT,s.dispatch(10,15,Step.CROSS));
        f.set(16,null,crossing(5,16,Kind.PLAYER,FOE_ID,FOE));status(Status.NO_EFFECT,s.dispatch(11,16,Step.CROSS));
        var n=crossing(6,17,Kind.NORMAL,FOE_ID,FOE);f.set(17,null,n);
        status(Status.SLOWED,s.dispatch(12,17,Step.CROSS));eq(15,f.out.slowPercent());eq(40,f.out.duration());
        f.set(17,null,n);status(Status.REPLAY,s.dispatch(13,17,Step.CROSS));
        f.set(18,null,crossing(7,18,Kind.SUSCEPTIBLE_ELITE,ELITE_ID,ELITE));
        status(Status.SLOWED,s.dispatch(14,18,Step.CROSS));eq(8,f.out.slowPercent());eq(20,f.out.duration());
        f.set(96,null,crossing(8,96,Kind.NORMAL,FOE_ID,FOE));status(Status.NO_EFFECT,s.dispatch(15,96,Step.CROSS));
        f.set(97,null,c(9,97,Kind.NORMAL,FOE_ID,FOE,new V(3.25,65,-2),new V(3.25,65,2),true));
        status(Status.SLOWED,s.dispatch(16,97,Step.CROSS));eq(3,f.calls); // half-width + native radius at outer endpoint
        f.set(130,null,c(10,130,Kind.SUSCEPTIBLE_ELITE,ELITE_ID,ELITE,new V(3.251,65,-2),new V(3.251,65,2),true));
        status(Status.NO_EFFECT,s.dispatch(17,130,Step.CROSS));
        f.set(131,null,crossing(11,131,Kind.SUSCEPTIBLE_ELITE,ELITE_ID,ELITE));status(Status.NO_EFFECT,s.dispatch(18,131,Step.CROSS));
        f.set(170,LINE,null);status(Status.NOT_READY,s.dispatch(19,170,Step.AIM));
        f.set(171,LINE,null);status(Status.AIMING,s.dispatch(20,171,Step.AIM));
        f.set(178,null,null);status(Status.LAID,s.dispatch(21,178,Step.FINISH));
        f.set(179,null,crossing(12,179,Kind.NORMAL,FOE_ID,FOE));f.stale=true;
        status(Status.STALE,s.dispatch(22,179,Step.CROSS));f.stale=false;
        f.set(180,null,crossing(13,180,Kind.NORMAL,FOE_ID,FOE));status(Status.NO_EFFECT,s.dispatch(23,180,Step.CROSS));
        f.set(338,LINE,null);status(Status.AIMING,s.dispatch(24,338,Step.AIM));
        f.set(345,null,null);status(Status.LAID,s.dispatch(25,345,Step.FINISH));
        f.set(346,null,crossing(14,346,Kind.NORMAL,FOE_ID,FOE));f.uncertain=true;
        status(Status.UNKNOWN,s.dispatch(26,346,Step.CROSS));status(Status.OFF,s.dispatch(27,347,Step.CROSS));eq(4,f.calls);
        System.out.println("PASS F023 bounded Silk Line native sweep, per-creature rearm and no boss control");
    }
}
