package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.IgglybuffSing.*;

public final class IgglybuffSingTest {
    private static final Object SERVER=new Object(), WORLD=new Object(), ACTOR=new Object(), SESSION=new Object(),
        PARTY=new Object(), PUFF=new Object(), ROOM=new Object(), BOND=new Object();
    private static final UUID OWNER=new UUID(2,1), MON=new UUID(2,2), OTHER=new UUID(2,3);
    private static final V CENTER=new V(0,66,0);
    private static final Rules RULES=new Rules(5,2,25,80);
    private static Actor actor(int tick,Object input,PlayerClass role,Affinity type,UUID monOwner,
                               String species,Object bond,Object session,V center){
        var read=new Read(SERVER,WORLD,ACTOR,session,PARTY,PUFF,tick,OWNER,OWNER,monOwner,MON,species,true,true,true,true);
        return new Actor(read,role,type,MON,bond,ROOM,center,input);
    }
    private static Actor actor(int tick){
        return actor(tick,new Object(),PlayerClass.PRIEST,Affinity.FAIRY,OWNER,"cobblemon:igglybuff",BOND,SESSION,CENTER);
    }
    private static Target target(Object ref,UUID uuid,Object room,Kind kind,double x,double y,double z,
                                 boolean sleep,boolean load,boolean visible){
        var p=new V(x,y,z);
        var body=new Body(new V(x-.25,y-.5,z-.25),new V(x+.25,y+.5,z+.25));
        return new Target(ref,uuid,room,kind,body,p,sleep,load,visible);
    }
    private static Target normal(int n,double x,double z){
        return target(new Object(),new UUID(3,n),ROOM,Kind.CONTROLLED_HOSTILE,x,66,z,true,true,true);
    }
    private static final class Receiver implements Host {
        Snapshot first,after;Pulse pulse;int calls,reads;boolean refuse,uncertain;
        Receiver(Actor a,List<Target> t){this(new Snapshot(a,t,true));}
        Receiver(Snapshot s){this(s,s);}
        Receiver(Snapshot a,Snapshot b){first=a;after=b;}
        public Snapshot current(){return reads++==0?first:after;}
        public boolean commitSleep(Pulse proposed){
            calls++;
            if(refuse)return false;
            pulse=proposed;
            if(uncertain)throw new IllegalStateException("ambiguous native status operation");
            return true;
        }
    }
    private static void is(Outcome expect,Outcome got){if(expect!=got)throw new AssertionError(expect+" != "+got);}
    private static void need(boolean ok,String what){if(!ok)throw new AssertionError(what);}

    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var design=Path.of(args[1]);
        try{IgglybuffSing.candidateOnly(true,roots,SERVER,OWNER,RULES,Path.of(args[0]));
            throw new AssertionError("wrong Stage II pin accepted");}catch(IOException ok){}
        var sing=IgglybuffSing.candidateOnly(true,roots,SERVER,OWNER,RULES,design);
        var off=IgglybuffSing.candidateOnly(false,null,null,null,null,null);
        var first=actor(10);
        var exact=normal(1,3,4); // exact horizontal radius boundary
        var probe=new Receiver(first,List.of(exact));
        is(Outcome.OFF,off.cast(1,10,probe));
        var otherThread=new AtomicReference<Outcome>();
        Thread.ofPlatform().start(()->otherThread.set(sing.cast(1,10,probe))).join();
        is(Outcome.OFF,otherThread.get());need(probe.reads==0,"OFF/off-thread touched native host");

        long id=1;
        for(var bad:new Actor[]{
            actor(10,new Object(),PlayerClass.HUNTER,Affinity.FAIRY,OWNER,"cobblemon:igglybuff",BOND,SESSION,CENTER),
            actor(10,new Object(),PlayerClass.PRIEST,Affinity.OTHER,OWNER,"cobblemon:igglybuff",BOND,SESSION,CENTER),
            actor(10,new Object(),PlayerClass.PRIEST,Affinity.NORMAL,OTHER,"cobblemon:igglybuff",BOND,SESSION,CENTER),
            actor(10,new Object(),PlayerClass.PRIEST,Affinity.NORMAL,OWNER,"cobblemon:jigglypuff",BOND,SESSION,CENTER),
            actor(10,new Object(),PlayerClass.PRIEST,Affinity.NORMAL,OWNER,"cobblemon:igglybuff",null,SESSION,CENTER)
        })is(Outcome.INELIGIBLE,sing.cast(id++,10,new Receiver(bad,List.of(exact))));
        is(Outcome.INVALID,sing.cast(id++,10,new Receiver(new Snapshot(first,List.of(exact),false))));
        var collision=target(new Object(),exact.id(),ROOM,Kind.CONTROLLED_HOSTILE,3,66,4,true,true,true);
        is(Outcome.INVALID,sing.cast(id++,10,new Receiver(first,List.of(exact,collision))));
        var alias=target(exact.nativeTarget(),new UUID(3,41),ROOM,Kind.CONTROLLED_HOSTILE,3,66,4,true,true,true);
        is(Outcome.INVALID,sing.cast(id++,10,new Receiver(first,List.of(exact,alias))));
        var mover=target(exact.nativeTarget(),exact.id(),ROOM,Kind.CONTROLLED_HOSTILE,3,66,4.01,true,true,true);
        is(Outcome.STALE,sing.cast(id++,10,new Receiver(new Snapshot(first,List.of(exact),true),new Snapshot(first,List.of(mover),true))));
        var left=actor(10,first.input(),PlayerClass.PRIEST,Affinity.FAIRY,OWNER,"cobblemon:igglybuff",BOND,new Object(),CENTER);
        is(Outcome.STALE,sing.cast(id++,10,new Receiver(new Snapshot(first,List.of(exact),true),new Snapshot(left,List.of(exact),true))));
        var empty=actor(10);
        is(Outcome.EMPTY,sing.cast(id++,10,new Receiver(empty,List.of())));
        is(Outcome.REPLAY,sing.cast(id++,10,new Receiver(empty,List.of(exact))));
        var many=new ArrayList<Target>();many.add(exact);many.add(exact);
        for(int n=2;n<=48;n++)many.add(normal(n,2,-2));
        // Geometry, immunity, actor and target kind are independent gates.
        many.add(normal(51,3,4.01));
        many.add(target(new Object(),new UUID(5,1),ROOM,Kind.CONTROLLED_HOSTILE,0,68.01,2,true,true,true));
        many.add(target(new Object(),new UUID(5,2),ROOM,Kind.CONTROLLED_HOSTILE,0,66,2,true,true,false));
        many.add(target(new Object(),new UUID(5,3),ROOM,Kind.CONTROLLED_HOSTILE,0,66,2,true,false,true));
        many.add(target(new Object(),new UUID(5,4),ROOM,Kind.CONTROLLED_HOSTILE,0,66,2,false,true,true));
        many.add(target(new Object(),new UUID(5,5),new Object(),Kind.CONTROLLED_HOSTILE,0,66,2,true,true,true));
        for(var kind:new Kind[]{Kind.PLAYER,Kind.ALLY,Kind.OTHER_HOSTILE})
            many.add(target(new Object(),new UUID(5,10+kind.ordinal()),ROOM,kind,0,66,2,true,true,true));
        many.add(target(ACTOR,OWNER,ROOM,Kind.CONTROLLED_HOSTILE,0,66,2,true,true,true));
        var secondOrder=new ArrayList<>(many);Collections.reverse(secondOrder);
        var sink=new Receiver(new Snapshot(first,many,true),new Snapshot(first,secondOrder,true));
        is(Outcome.SUNG,sing.cast(id++,10,sink));
        need(sink.calls==1&&sink.pulse.uniqueTargets().size()==48&&sink.pulse.sleepTicks()==25,
            "radial cohort was capped, duplicated, or lost exact duration");
        need(sink.pulse.uniqueTargets().getFirst().id().equals(exact.id()),"stable UUID order missing");
        is(Outcome.REPLAY,sing.cast(id++,10,sink));
        var early=new Receiver(actor(89),List.of(exact));is(Outcome.COOLDOWN,sing.cast(id++,89,early));
        need(early.calls==0,"early pulse hit sink");
        var refused=new Receiver(actor(90),List.of(exact));refused.refuse=true;
        is(Outcome.REFUSED,sing.cast(id++,90,refused));
        is(Outcome.SUNG,sing.cast(id++,90,new Receiver(actor(90),List.of(exact))));
        var ambiguous=new Receiver(actor(170),List.of(exact));ambiguous.uncertain=true;
        is(Outcome.OFF,sing.cast(id++,170,ambiguous));
        is(Outcome.OFF,sing.cast(id,170,ambiguous));need(ambiguous.calls==1,"ambiguous sink invoked twice");
        System.out.println("F002 Sing: all 48 unique visible radial hosts, immunity and active Bond, timing and lifecycle refusals PASS");
    }
}
