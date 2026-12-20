package origins.partybond.root;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.SneaselKeenEye.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class SneaselKeenEyeTest {
    static final UUID OWNER=new UUID(22,1),PET_ID=new UUID(22,2),FOE_ID=new UUID(22,3),OTHER=new UUID(22,4);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),FOE=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),
        RANGE=new Object(),MOVE=new Object();
    static final V AT=new V(0,65,0);
    static final Rival TARGET=new Rival(FOE_ID,FOE,ROOM,AT,Kind.HOSTILE_ELIGIBLE,true);
    static Rival r(int id,double x,Kind k){return new Rival(new UUID(220,id),new Object(),ROOM,new V(x,65,0),k,true);}
    static Frame f(int id,int tick,UUID owner,PlayerClass role,Rival r,boolean initial){
        var n=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,owner,PET_ID,
            "cobblemon:sneasel",true,true,true,true);
        return new Frame(n,role,Affinity.DARK,PET_ID,BOND,LIFE,REV,ROOM,
            new Strike(new UUID(221,id),new Object(),ACTOR,r.actor(),r.id(),ROOM,tick,true,initial,true),r);
    }
    static Frame make(int id,int tick){return f(id,tick,OWNER,PlayerClass.ROGUE,TARGET,true);}
    static Escape e(int id,int tick,Object life,boolean real){
        return new Escape(new UUID(222,id),MOVE,SESSION,life,ACTOR,BOND,ROOM,tick,real,true);
    }
    static class Fixture implements Host {
        Frame a,b;List<Rival> list,next;Escape out,after;int read,surveys,exits,calls;boolean complete=true,isolated,unknown;
        void set(Frame f,List<Rival> r,Escape escape){a=f;b=f;list=r;next=r;out=escape;after=escape;read=surveys=exits=0;}
        public Frame current(UUID owner,int tick){eq(OWNER,owner);return read++==0?a:b;}
        public Population exactIsolationSurvey(Frame f,int tick){
            return new Population(RANGE,ROOM,FOE,AT,tick,complete,isolated,surveys++==0?list:next);
        }
        public Escape mostRecentSettledShadowOut(Frame f,int tick){return exits++==0?out:after;}
        public Commit settleOnce(Plan p){
            if(p.frame()!=b||!p.owner().equals(OWNER)||(p.mode()==Mode.SHADOW_OUT&&p.escape()!=after))throw new AssertionError();
            calls++;
            if(unknown)throw new IllegalStateException("ambiguous");
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void status(Status a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception {
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var path=Path.of(args[1]);var h=new Fixture();
        status(Status.OFF,SneaselKeenEye.candidateOnly(false,null,null,null,null,null).claw(0,0));
        try{SneaselKeenEye.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var v=SneaselKeenEye.candidateOnly(true,roots,SERVER,OWNER,h,path);
        h.set(f(1,0,OTHER,PlayerClass.ROGUE,TARGET,true),List.of(TARGET),null);status(Status.INVALID,v.claw(0,0));
        h.set(f(2,1,OWNER,PlayerClass.HUNTER,TARGET,true),List.of(TARGET),null);status(Status.INVALID,v.claw(1,1));
        h.set(f(3,2,OWNER,PlayerClass.ROGUE,r(8,0,Kind.PLAYER),true),List.of(TARGET),null);status(Status.INVALID,v.claw(2,2));
        h.set(f(4,3,OWNER,PlayerClass.ROGUE,TARGET,false),List.of(TARGET),null);status(Status.INVALID,v.claw(3,3));
        h.set(make(5,4),List.of(TARGET),null);h.complete=false;status(Status.STALE,v.claw(4,4));h.complete=true;
        h.set(make(6,5),List.of(),null);status(Status.STALE,v.claw(5,5));
        var near=r(9,3,Kind.HOSTILE_ELIGIBLE);var far=r(10,3.001,Kind.HOSTILE_ELIGIBLE);var hidden=r(11,1,Kind.HOSTILE_INELIGIBLE);
        var ally=r(12,1,Kind.ALLY);
        h.set(make(7,6),List.of(TARGET,near),e(1,0,LIFE,true));h.isolated=true;
        status(Status.BASE,v.claw(6,6));h.isolated=false;
        h.set(make(8,7),List.of(TARGET,near),e(2,1,LIFE,false));status(Status.BASE,v.claw(7,7));
        h.set(make(9,8),List.of(TARGET,near),e(3,1,new Object(),true));status(Status.BASE,v.claw(8,8));
        h.set(make(10,51),List.of(TARGET,near),e(4,1,LIFE,true));status(Status.BASE,v.claw(9,51));
        h.set(make(11,52),List.of(TARGET,near),e(5,3,LIFE,true));h.next=List.of(TARGET);
        status(Status.STALE,v.claw(10,52));eq(0,h.calls);
        h.set(make(12,53),List.of(TARGET,near),e(6,4,LIFE,true));
        eq(new Result(Status.QUALIFIED,Mode.SHADOW_OUT),v.claw(11,53));
        var same=make(13,54);h.set(same,List.of(TARGET),null);status(Status.COOLDOWN,v.claw(12,54));
        h.set(same,List.of(TARGET),null);status(Status.REPLAY,v.claw(13,54));
        h.set(make(14,233),List.of(TARGET,far,hidden,ally,TARGET),e(7,232,LIFE,true));
        h.next=List.of(hidden,far,ally,TARGET);
        eq(new Result(Status.QUALIFIED,Mode.ISOLATED),v.claw(14,233));eq(0,h.exits);
        h.set(make(15,413),List.of(TARGET),null);h.unknown=true;status(Status.UNKNOWN,v.claw(15,413));
        status(Status.OFF,v.claw(16,414));eq(3,h.calls);
        System.out.println("PASS F022 isolated/Shadow Out Keen Eye exact survey and shared cooldown");
    }
}
