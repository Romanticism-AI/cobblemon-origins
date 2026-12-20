package origins.partybond.root;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.RuffletSkywardChallenge.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;

public final class RuffletSkywardChallengeTest {
    static final UUID OWNER=new UUID(19,1),PET_ID=new UUID(19,2),OTHER=new UUID(19,3);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),ROOM=new Object(),GEOM=new Object(),CHANGED=new Object();
    static final V FEET=new V(0,65,0),EYE=new V(0,66,0);
    static Rival t(int id,Kind type,double x,double z,boolean seen,boolean controlled){
        return new Rival(new UUID(190,id),new Object(),ROOM,type,new V(x,65,z),
            new Body(new V(x-.3,65,z-.3),new V(x+.3,67,z+.3)),new V(x,66,z),true,controlled,true,seen);
    }
    static Fighter f(int tick,UUID owner,PlayerClass role,boolean grounded,double fx,double fz){
        var r=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,owner,PET_ID,"cobblemon:rufflet",true,true,true,true);
        return new Fighter(r,role,Affinity.FLYING,PET_ID,BOND,LIFE,REV,ROOM,FEET,EYE,fx,fz,grounded,true);
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(Status s,Result r){eq(s,r.status());}
    static final class HostFake implements Host {
        Wave a,b;int reads,calls,checks;boolean changed,unknown;UUID unsafe;Plan received;
        void set(int tick,List<Rival> list,List<Rival> r){
            var f=f(tick,OWNER,PlayerClass.WARRIOR,true,0,1);
            a=new Wave(f,true,list);b=new Wave(f,true,r);reads=0;
        }
        public Wave read(UUID own,int tick,Phase p){eq(OWNER,own);return reads++==0?a:b;}
        public Push inspectSafePush(Fighter f,Rival t,V end,int tick){
            if(t.kind()!=Kind.NORMAL||Math.abs(Math.sqrt(t.feet().distance2(end))-.8)>1e-8)throw new AssertionError();
            checks++;
            return new Push(changed&&reads==2?CHANGED:GEOM,t.actor(),t.feet(),end,true,true,!t.id().equals(unsafe),true);
        }
        public Commit settleChallengeOnce(Wave expected,Plan p){
            if(expected!=b||!OWNER.equals(p.owner()))throw new AssertionError();
            for(var hit:p.targets())if(hit.target().kind()==Kind.PLAYER||hit.target().kind()==Kind.ALLY
                ||(hit.target().kind()!=Kind.NORMAL&&hit.allowedPush()!=null))throw new AssertionError();
            calls++;received=p;
            if(unknown)throw new IllegalStateException("ambiguous");
            return Commit.APPLIED;
        }
    }
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);var h=new HostFake();
        state(Status.OFF,RuffletSkywardChallenge.candidateOnly(false,null,null,null,null,null).cast(0,0,Phase.START));
        try{RuffletSkywardChallenge.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError("pin");}
        catch(java.io.IOException expected){}
        var d=RuffletSkywardChallenge.candidateOnly(true,roots,SERVER,OWNER,h,cat);var all=new ArrayList<Rival>();
        for(int i=1;i<=42;i++)all.add(t(i,Kind.NORMAL,0,3.5,true,true));
        var outside=t(90,Kind.NORMAL,0,3.501,true,true);var behind=t(91,Kind.NORMAL,0,-1,true,true);
        var inside=t(92,Kind.NORMAL,Math.sin(Math.toRadians(51.99))*3,Math.cos(Math.toRadians(51.99))*3,true,true);
        var outsideCone=t(93,Kind.NORMAL,Math.sin(Math.toRadians(52.01))*3,Math.cos(Math.toRadians(52.01))*3,true,true);
        var elite=t(94,Kind.ELITE,.4,2,true,true);var boss=t(95,Kind.BOSS,-.4,2,true,true);
        var unsafe=t(96,Kind.NORMAL,.3,2,true,true);h.unsafe=unsafe.id();
        var pvp=t(97,Kind.PLAYER,0,2,true,true);var ally=t(98,Kind.ALLY,0,2,true,true);
        var wall=t(99,Kind.NORMAL,0,2,false,true);var foreign=t(100,Kind.NORMAL,0,2,true,false);
        all.addAll(List.of(all.get(0),outside,behind,inside,outsideCone,elite,boss,unsafe,pvp,ally,wall,foreign));
        var reversed=new ArrayList<>(all);Collections.reverse(reversed);
        h.set(0,all,reversed);h.a=new Wave(f(0,OTHER,PlayerClass.WARRIOR,true,0,1),true,all);
        state(Status.STALE,d.cast(0,0,Phase.START));
        h.set(1,all,reversed);h.a=new Wave(f(1,OWNER,PlayerClass.WARRIOR,false,0,1),true,all);
        state(Status.STALE,d.cast(1,1,Phase.START));
        h.set(2,all,reversed);state(Status.WINDUP,d.cast(2,2,Phase.START));
        h.set(10,all,reversed);state(Status.NOT_READY,d.cast(3,10,Phase.FINISH));
        h.set(11,all,reversed);h.changed=true;state(Status.STALE,d.cast(4,11,Phase.FINISH));h.changed=false;eq(0,h.calls);
        h.set(12,all,reversed);state(Status.WINDUP,d.cast(5,12,Phase.START));
        h.set(21,all,reversed);eq(new Result(Status.SETTLED,46,43),d.cast(6,21,Phase.FINISH));
        eq(1,h.calls);
        for(var r:h.received.targets())if(r.target().id().equals(unsafe.id())&&r.allowedPush()!=null)throw new AssertionError();
        state(Status.REPLAY,d.cast(6,21,Phase.FINISH));
        h.set(340,all,reversed);state(Status.NOT_READY,d.cast(7,340,Phase.START));
        h.set(341,all,reversed);state(Status.WINDUP,d.cast(8,341,Phase.START));
        h.set(350,all,reversed);h.a=new Wave(f(350,OWNER,PlayerClass.WARRIOR,true,1,0),true,all);h.b=h.a;
        state(Status.STALE,d.cast(9,350,Phase.FINISH));eq(1,h.calls);
        h.set(351,all,reversed);state(Status.WINDUP,d.cast(10,351,Phase.START));
        h.set(360,List.of(pvp,ally),List.of(pvp,ally));state(Status.EMPTY,d.cast(11,360,Phase.FINISH));
        h.set(361,all,reversed);state(Status.WINDUP,d.cast(12,361,Phase.START));
        h.set(370,all,reversed);h.unknown=true;state(Status.UNKNOWN,d.cast(13,370,Phase.FINISH));
        state(Status.OFF,d.cast(14,371,Phase.START));eq(2,h.calls);
        System.out.println("PASS F019 exact Skyward Challenge cone, normal-only safe shove, PvE and timing");
    }
}
