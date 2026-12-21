package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.ZubatSupersonic.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class ZubatSupersonicTest {
    static final UUID OWNER=new UUID(32,1),PET_ID=new UUID(32,2),FOE_ID=new UUID(32,3),OTHER=new UUID(32,4),
        ITEM=new UUID(32,5),GEN=new UUID(32,6);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),FOE=new Object(),FOE2=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),
        RAY=new Object(),STACK=new Object();
    static final V EYE=new V(0,66,0);
    static final Gear REAL=new Gear(FLETCH,ITEM,GEN,OWNER,STACK,true);
    static Hunter f(int tick,Gear g,Object target,UUID id,double d,boolean pve){
        return new Hunter(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,"cobblemon:zubat",
            true,true,true,true),PlayerClass.HUNTER,Affinity.POISON,PET_ID,BOND,LIFE,REV,ROOM,EYE,true,g,
            new Target(id,target,ROOM,new V(0,66,d),true,pve));
    }
    static class Fixture implements Host {
        Hunter a,b;int reads,calls;boolean quiet,uncertain;Commit result=Commit.HIT;Plan last;
        void set(Hunter h){a=h;b=h;reads=0;}
        public Hunter current(UUID owner,int tick,Phase p){eq(OWNER,owner);return reads++==0?a:b;}
        public Ray realRay(Hunter h,int tick){
            return new Ray(RAY,ACTOR,h.target().entity(),ROOM,EYE,h.target().at(),tick,true,!quiet,true);
        }
        public Commit resolveOnce(Plan p){
            if(p.frame()!=b||!OWNER.equals(p.owner()))throw new AssertionError();
            calls++;last=p;
            if(uncertain)throw new IllegalStateException();
            return result;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void status(Status a,Result b){eq(a,b.status());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var path=Path.of(args[1]);var h=new Fixture();
        status(Status.OFF,ZubatSupersonic.candidateOnly(false,null,null,null,null,null).tick(0,0,Phase.RETURN));
        try{ZubatSupersonic.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var z=ZubatSupersonic.candidateOnly(true,roots,SERVER,OWNER,h,path);
        h.set(f(0,null,FOE,FOE_ID,13.001,true));status(Status.STALE,z.tick(0,0,Phase.SEND_AIM));
        h.set(f(1,null,FOE,FOE_ID,13,false));status(Status.STALE,z.tick(1,1,Phase.SEND_AIM));
        h.set(f(2,null,FOE,FOE_ID,13,true));status(Status.WINDUP,z.tick(2,2,Phase.SEND_AIM));
        h.set(f(6,null,FOE,FOE_ID,13,true));eq(new Result(Status.SENT,19,null,false),z.tick(3,6,Phase.SEND));
        h.set(f(18,null,FOE,FOE_ID,13,true));status(Status.EMPTY,z.tick(4,18,Phase.RETURN));
        h.set(f(19,null,FOE,FOE_ID,13,true));h.quiet=true;status(Status.STALE,z.tick(5,19,Phase.RETURN));h.quiet=false;
        h.set(f(19,null,FOE,FOE_ID,13,true));status(Status.EMPTY,z.tick(6,19,Phase.RETURN));eq(1,h.calls);
        h.set(f(145,null,FOE,FOE_ID,10,true));status(Status.NOT_READY,z.tick(7,145,Phase.SEND_AIM));
        h.set(f(146,REAL,FOE,FOE_ID,11.001,true));status(Status.STALE,z.tick(8,146,Phase.SEND_AIM));
        var forged=new Gear(FLETCH,ITEM,GEN,OTHER,STACK,true);
        h.set(f(147,forged,FOE,FOE_ID,11,true));status(Status.STALE,z.tick(9,147,Phase.SEND_AIM));
        h.set(f(148,REAL,FOE,FOE_ID,11,true));status(Status.WINDUP,z.tick(10,148,Phase.SEND_AIM));
        h.set(f(152,REAL,FOE,FOE_ID,11,true));eq(new Result(Status.SENT,157,null,false),z.tick(11,152,Phase.SEND));
        h.set(f(157,null,FOE,FOE_ID,13,true));eq(new Result(Status.ECHO,-1,new Echo(10,FOE_ID,237),false),z.tick(12,157,Phase.RETURN));
        status(Status.REPLAY,z.tick(12,157,Phase.RETURN));
        h.set(f(158,null,FOE2,OTHER,15,true));status(Status.WINDUP,z.tick(13,158,Phase.LOCK_AIM));
        h.set(f(166,null,FOE2,OTHER,15,true));eq(new Result(Status.LOCKED,-1,null,false),z.tick(14,166,Phase.LOCK));
        eq(false,h.last.consumeEcho());
        // Independent short fixture exercises positive exact matching and no reuse after miss/consumption.
        var q=ZubatSupersonic.candidateOnly(true,roots,SERVER,OWNER,h,path);
        h.set(f(0,REAL,FOE,FOE_ID,11,true));status(Status.WINDUP,q.tick(0,0,Phase.SEND_AIM));
        h.set(f(4,REAL,FOE,FOE_ID,11,true));status(Status.SENT,q.tick(1,4,Phase.SEND));
        h.set(f(9,null,FOE,FOE_ID,13,true));status(Status.ECHO,q.tick(2,9,Phase.RETURN));
        h.set(f(10,null,FOE,FOE_ID,15,true));status(Status.WINDUP,q.tick(3,10,Phase.LOCK_AIM));
        h.set(f(18,null,FOE,FOE_ID,15,true));eq(new Result(Status.LOCKED,-1,null,true),q.tick(4,18,Phase.LOCK));
        eq(true,h.last.consumeEcho());
        h.set(f(19,null,FOE,FOE_ID,15,true));status(Status.NOT_READY,q.tick(5,19,Phase.LOCK_AIM));
        h.set(f(144,null,FOE,FOE_ID,13,true));status(Status.WINDUP,q.tick(6,144,Phase.SEND_AIM));
        h.set(f(148,null,FOE,FOE_ID,13,true));h.uncertain=true;status(Status.UNKNOWN,q.tick(7,148,Phase.SEND));
        status(Status.OFF,q.tick(8,149,Phase.RETURN));
        // A dead or disappeared outward target cancels only its return, not an independently aimed Lock on another target.
        h.uncertain=false;var parallel=ZubatSupersonic.candidateOnly(true,roots,SERVER,OWNER,h,path);
        h.set(f(0,null,FOE,FOE_ID,10,true));status(Status.WINDUP,parallel.tick(0,0,Phase.SEND_AIM));
        h.set(f(4,null,FOE,FOE_ID,10,true));status(Status.SENT,parallel.tick(1,4,Phase.SEND));
        h.set(f(9,null,FOE2,OTHER,10,true));status(Status.WINDUP,parallel.tick(2,9,Phase.LOCK_AIM));
        h.set(null);status(Status.STALE,parallel.tick(3,17,Phase.RETURN));
        h.set(f(17,null,FOE2,OTHER,10,true));eq(new Result(Status.LOCKED,-1,null,false),parallel.tick(4,17,Phase.LOCK));
        System.out.println("PASS F032 visible same-target echo timing, Fletch limits, and Echo Lock single consumption");
    }
}
