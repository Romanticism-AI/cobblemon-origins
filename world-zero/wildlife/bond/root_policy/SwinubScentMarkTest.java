package origins.partybond.root;

import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.SwinubScentMark.*;

public final class SwinubScentMarkTest {
    static final Object SERVER=new Object(),WORLD=new Object(),PLAYER=new Object(),SESSION=new Object(),
        PARTY=new Object(),PET=new Object(),REV=new Object(),BOND=new Object(),ROOM=new Object(),FOE=new Object(),STACK=new Object();
    static final UUID ACCOUNT=new UUID(28,1),POKEMON=new UUID(28,2),TARGET=new UUID(28,3),
        INSTANCE=new UUID(28,4),GENERATION=new UUID(28,5),OTHER=new UUID(28,6);
    static final Feet REAL=new Feet(GREAVES,INSTANCE,GENERATION,ACCOUNT,STACK,1);
    static Frame f(int tick,double distance,Feet gear,boolean gearAuthority,boolean ray){
        return frame(tick,distance,gear,gearAuthority,ray,PlayerClass.HUNTER,Affinity.ICE,ACCOUNT,SESSION,REV,true,true);
    }
    static Frame frame(int tick,double distance,Feet gear,boolean gearAuthority,boolean ray,PlayerClass role,
        Affinity affinity,UUID owner,Object session,Object revision,boolean allowed,boolean known){
        var root=new Read(SERVER,WORLD,PLAYER,session,PARTY,PET,tick,ACCOUNT,ACCOUNT,owner,POKEMON,
            "cobblemon:swinub",true,true,true,true);
        return new Frame(root,role,affinity,POKEMON,BOND,revision,allowed,ROOM,FOE,TARGET,
            new V(0,65,0),new V(0,65,distance),new Body(new V(-.2,64,distance-.2),new V(.2,66,distance+.2)),
            true,true,ray,known,gear,gearAuthority);
    }
    static final class Reader implements Authority {
        Frame a,b;int reads;
        void set(Frame x){pair(x,x);}
        void pair(Frame x,Frame y){a=x;b=y;reads=0;}
        public Frame current(UUID id,int tick){if(!ACCOUNT.equals(id))throw new AssertionError();return reads++==0?a:b;}
    }
    static void eq(Object expected,Object got){if(!expected.equals(got))throw new AssertionError(expected+" != "+got);}
    static void outcome(Outcome expected,Result got){eq(expected,got.outcome());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));
        var catalog=Path.of(args[1]);var r=new Reader();
        try{SwinubScentMark.candidateOnly(true,roots,SERVER,ACCOUNT,r,9,Path.of(args[0]));
            throw new AssertionError("wrong catalog");}catch(java.io.IOException expected){}
        outcome(Outcome.OFF,SwinubScentMark.candidateOnly(false,null,null,null,null,0,null).cast(0,0));
        var m=SwinubScentMark.candidateOnly(true,roots,SERVER,ACCOUNT,r,9,catalog);
        r.set(f(0,12,null,false,true));
        eq(new Result(Outcome.MARKED,Shape.BASE,120),m.cast(0,0));eq(2,r.reads);
        r.set(f(1,12,null,false,true));outcome(Outcome.COOLDOWN,m.cast(1,1));
        r.set(f(119,12,null,false,true));outcome(Outcome.VISIBLE,m.visibleMark(2,119));
        r.set(f(120,12,null,false,true));outcome(Outcome.NO_MARK,m.visibleMark(3,120));
        r.set(f(121,12.001,null,false,true));outcome(Outcome.REFUSED,m.cast(4,121));
        r.set(f(122,10.001,REAL,true,true));outcome(Outcome.REFUSED,m.cast(5,122));
        r.set(f(123,10,REAL,true,false));outcome(Outcome.REFUSED,m.cast(6,123));
        r.set(f(124,10,REAL,false,true));outcome(Outcome.REFUSED,m.cast(7,124));
        var foreign=new Feet(GREAVES,INSTANCE,GENERATION,OTHER,STACK,1);
        r.set(f(125,10,foreign,true,true));outcome(Outcome.REFUSED,m.cast(8,125));
        var next=new Feet(GREAVES,INSTANCE,OTHER,ACCOUNT,STACK,1);
        var forged=new Feet(GREAVES,INSTANCE,GENERATION,ACCOUNT,new Object(),1);
        r.pair(f(126,10,REAL,true,true),f(126,10,forged,true,true));outcome(Outcome.REFUSED,m.cast(9,126));
        r.set(f(127,10,REAL,true,true));eq(new Result(Outcome.MARKED,Shape.SHORT_SCENT,287),m.cast(10,127));
        r.set(f(128,10,next,true,true));outcome(Outcome.NO_MARK,m.visibleMark(11,128));
        r.set(f(129,10,REAL,true,true));outcome(Outcome.NO_MARK,m.visibleMark(12,129));
        r.set(f(136,10,REAL,true,true));outcome(Outcome.MARKED,m.cast(13,136));
        r.set(f(295,10,REAL,true,true));outcome(Outcome.VISIBLE,m.visibleMark(14,295));
        r.set(f(296,10,REAL,true,true));outcome(Outcome.NO_MARK,m.visibleMark(15,296));
        r.set(f(297,10,REAL,true,true));outcome(Outcome.MARKED,m.cast(16,297));
        r.set(frame(298,10,REAL,true,true,PlayerClass.HUNTER,Affinity.GROUND,ACCOUNT,SESSION,REV,true,true));
        outcome(Outcome.NO_MARK,m.visibleMark(17,298));
        r.set(frame(299,10,REAL,true,true,PlayerClass.HUNTER,Affinity.ICE,ACCOUNT,SESSION,REV,false,true));
        outcome(Outcome.REFUSED,m.cast(18,299));
        r.set(frame(300,10,null,false,true,PlayerClass.HUNTER,Affinity.ICE,ACCOUNT,SESSION,REV,true,false));
        outcome(Outcome.REFUSED,m.cast(19,300));
        r.set(frame(301,10,REAL,true,true,PlayerClass.HUNTER,Affinity.ICE,OTHER,SESSION,REV,true,true));
        outcome(Outcome.REFUSED,m.cast(20,301));
        r.set(frame(302,10,REAL,true,true,PlayerClass.PRIEST,Affinity.ICE,ACCOUNT,SESSION,REV,true,true));
        outcome(Outcome.REFUSED,m.cast(21,302));
        r.set(f(306,10,REAL,true,true));outcome(Outcome.MARKED,m.cast(22,306));
        r.set(frame(307,10,REAL,true,true,PlayerClass.HUNTER,Affinity.ICE,ACCOUNT,SESSION,new Object(),true,true));
        outcome(Outcome.NO_MARK,m.visibleMark(23,307));
        outcome(Outcome.INVALID,m.cast(24,306));outcome(Outcome.REPLAY,m.cast(23,307));
        r.set(f(315,10,REAL,true,true));outcome(Outcome.MARKED,m.cast(24,315));
        r.set(f(316,10,REAL,true,false));outcome(Outcome.REFUSED,m.visibleMark(25,316));
        r.set(f(317,10,REAL,true,true));outcome(Outcome.NO_MARK,m.visibleMark(26,317));
        m.revoke();outcome(Outcome.OFF,m.cast(27,318));
        var zero=SwinubScentMark.candidateOnly(true,roots,SERVER,ACCOUNT,r,0,catalog);
        r.set(f(1,10,REAL,true,true));
        eq(new Result(Outcome.MARKED,Shape.SHORT_SCENT,161),zero.cast(0,1));
        int reads=r.reads;
        outcome(Outcome.REPLAY,zero.cast(1,1));eq(reads,r.reads);
        eq(new Result(Outcome.VISIBLE,Shape.SHORT_SCENT,161),zero.visibleMark(2,1));
        outcome(Outcome.REPLAY,zero.cast(1,2));
        r.set(f(2,10,REAL,true,true));outcome(Outcome.MARKED,zero.cast(3,2));
        System.out.println("PASS F028 base and Short Scent exact range/lifetime, revalidated equipment and visibility");
    }
}
