package origins.partybond.root;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.ShellderSpikeVolley.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class ShellderSpikeVolleyTest {
    static final UUID OWNER=new UUID(21,1),PET_ID=new UUID(21,2),FOE_ID=new UUID(21,3),OTHER=new UUID(21,4);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),FOE=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),
        RAY=new Object(),LOCK=new Object(),GEN=new Object();
    static final V FEET=new V(0,65,0),EYE=new V(0,66,0);
    static Hunter frame(int tick,UUID owner,PlayerClass role,Object target,boolean hostile,V feet,double range){
        var root=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,owner,PET_ID,"cobblemon:shellder",true,true,true,true);
        var t=new Target(FOE_ID,target,ROOM,new Body(new V(-.2,65,range-.2),new V(.2,67,range+.2)),new V(0,66,range),hostile,true);
        return new Hunter(root,role,true,PET_ID,BOND,REV,LIFE,ROOM,feet,EYE,true,t);
    }
    static Hunter f(int tick){return frame(tick,OWNER,PlayerClass.HUNTER,FOE,true,FEET,14);}
    static class Fixture implements Host {
        Hunter a,b;int reads;boolean clear=true,initial=true,voluntary=true,interrupted;int since=0;
        List<Pulse> pulses=new ArrayList<>();Commit result=Commit.HIT;boolean unknown;
        void set(Hunter h){a=h;b=h;reads=0;}
        public Hunter current(UUID owner,int tick,Step step){eq(OWNER,owner);return reads++==0?a:b;}
        public Trace trace(Hunter h,int tick){return new Trace(RAY,ACTOR,h.target().actor(),ROOM,EYE,h.target().impact(),tick,true,clear,initial);}
        public Brace movementBrace(Hunter h,int tick){return new Brace(LOCK,GEN,ACTOR,LIFE,since,tick,voluntary,true,interrupted);}
        public Commit emitOnce(Hunter h,Pulse p){
            if(h!=b||p.target()!=b.target()||p.externalProcs()!=(p.ordinal()==0))throw new AssertionError();
            pulses.add(p);
            if(unknown)throw new IllegalStateException("ambiguous");
            return result;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void status(Status ap,Result r){eq(ap,r.status());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var p=Path.of(args[1]);var h=new Fixture();
        status(Status.OFF,ShellderSpikeVolley.candidateOnly(false,null,null,null,null,null).update(0,0,Step.AIM));
        try{ShellderSpikeVolley.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError("pin");}
        catch(java.io.IOException expected){}
        var v=ShellderSpikeVolley.candidateOnly(true,roots,SERVER,OWNER,h,p);
        h.set(frame(0,OTHER,PlayerClass.HUNTER,FOE,true,FEET,14));status(Status.STALE,v.update(0,0,Step.AIM));
        h.set(frame(1,OWNER,PlayerClass.HUNTER,FOE,false,FEET,14));status(Status.STALE,v.update(1,1,Step.AIM));
        h.set(frame(2,OWNER,PlayerClass.HUNTER,FOE,true,FEET,14.001));status(Status.STALE,v.update(2,2,Step.AIM));
        h.set(f(9));h.initial=false;status(Status.STALE,v.update(3,9,Step.AIM));h.initial=true;
        h.set(f(10));status(Status.AIMING,v.update(4,10,Step.AIM));
        h.set(f(16));status(Status.NOT_READY,v.update(5,16,Step.IMPACT));
        h.set(f(17));eq(new Result(Status.HIT,0,true),v.update(6,17,Step.IMPACT));eq(Tier.PRIMARY,h.pulses.getLast().tier());
        status(Status.REPLAY,v.update(6,17,Step.IMPACT));
        h.set(f(20));h.clear=false;eq(new Result(Status.SKIPPED,1,true),v.update(7,20,Step.IMPACT));h.clear=true;
        h.set(f(23));eq(new Result(Status.HIT,2,true),v.update(8,23,Step.IMPACT));
        h.set(f(26));eq(new Result(Status.HIT,3,true),v.update(9,26,Step.IMPACT));eq(Tier.SKILL_LINK,h.pulses.getLast().tier());
        eq(3,h.pulses.size());
        h.set(f(116));status(Status.NOT_READY,v.update(10,116,Step.AIM));
        h.set(f(117));status(Status.AIMING,v.update(11,117,Step.AIM));
        h.set(f(124));eq(new Result(Status.HIT,0,false),v.update(12,124,Step.IMPACT)); // 160-tick passive gate
        h.set(f(131));status(Status.NOT_READY,v.update(13,131,Step.IMPACT)); // missing pulses retired, no catch-up
        h.set(f(224));status(Status.AIMING,v.update(14,224,Step.AIM));
        h.set(f(231));h.result=Commit.MISS;eq(new Result(Status.MISS,0,false),v.update(15,231,Step.IMPACT));h.result=Commit.HIT;
        h.set(frame(234,OWNER,PlayerClass.HUNTER,new Object(),true,FEET,14));status(Status.STALE,v.update(16,234,Step.IMPACT));
        h.set(f(331));status(Status.AIMING,v.update(17,331,Step.AIM));
        h.set(f(338));h.voluntary=false;eq(new Result(Status.HIT,0,false),v.update(18,338,Step.IMPACT));h.voluntary=true;
        h.set(frame(341,OWNER,PlayerClass.HUNTER,FOE,true,new V(.1,65,0),14));status(Status.STALE,v.update(19,341,Step.IMPACT));
        h.set(f(438));status(Status.AIMING,v.update(20,438,Step.AIM));
        h.set(f(445));h.since=430;eq(new Result(Status.HIT,0,false),v.update(21,445,Step.IMPACT)); // 15 ticks insufficient
        h.set(f(448));h.unknown=true;status(Status.UNKNOWN,v.update(22,448,Step.IMPACT));
        status(Status.OFF,v.update(23,451,Step.IMPACT));eq(8,h.pulses.size());
        System.out.println("PASS F021 exact Spike Volley pacing, one-target cover validation and voluntary Skill Link");
    }
}
