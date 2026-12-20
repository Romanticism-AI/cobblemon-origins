package origins.partybond.root;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.NacliBrineDraw.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class NacliBrineDrawTest {
    static final UUID OWNER=new UUID(77,1),PET_ID=new UUID(77,2),ALLY_ID=new UUID(77,3),ITEM=new UUID(77,4),GEN=new UUID(77,5),
        OTHER=new UUID(77,6);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),ALLY=new Object(),ALLY_SESSION=new Object(),
        ALLY_LIFE=new Object(),GROUP=new Object(),CONSENT=new Object(),MEDIC=new Object(),STATUS=new Object(),UI=new Object(),STACK=new Object();
    static final V EYE=new V(0,65,0);
    static final Relic REAL=new Relic(SIFTER,ITEM,GEN,OWNER,STACK,true);
    static Frame f(int tick,Relic x,boolean willing,double range,Selection select){
        var read=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,"cobblemon:nacli",
            true,true,true,true);
        return new Frame(new Priest(read,PlayerClass.PRIEST,true,PET_ID,BOND,LIFE,REV,ROOM,GROUP,EYE,true,true,x),
            new Ally(ALLY_ID,ALLY,ALLY_SESSION,ALLY_LIFE,ROOM,GROUP,CONSENT,new V(0,65,range),true,true,willing,true,true),select);
    }
    static Debuff d(int id,int until,int priority,boolean ordinary,boolean purgable,boolean scripted){
        return new Debuff(new UUID(770,id),new Object(),ALLY,ALLY_LIFE,until,priority,ordinary,purgable,scripted);
    }
    static Selection choose(Debuff d,Object generation){return new Selection(d.id(),UI,ALLY,ALLY_LIFE,ACTOR,generation);}
    static class Fixture implements Host {
        Frame a,b;List<Debuff> first,last;int reads,checks,calls,hp=10,max=100,power=100;
        boolean unknown;
        void set(Frame f,List<Debuff> variants,List<Debuff> other){a=f;b=f;first=variants;last=other;reads=checks=0;}
        public Frame current(UUID owner,int tick,Step step){eq(OWNER,owner);return reads++==0?a:b;}
        public Health health(Frame f,int tick){return new Health(MEDIC,ACTOR,ALLY,ALLY_LIFE,tick,hp,max,power);}
        public StatusRead statuses(Frame f,int tick){return new StatusRead(STATUS,ALLY,ALLY_LIFE,tick,true,checks++==0?first:last);}
        public Commit commitDrawOnce(Plan p){
            if(p.exact()!=b||!OWNER.equals(p.owner())||p.heal()>max-hp||p.remove()!=null&&p.remove().bossOrScript())
                throw new AssertionError();
            calls++;if(unknown)throw new IllegalStateException();
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void status(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);var h=new Fixture();
        status(State.OFF,NacliBrineDraw.candidateOnly(false,null,null,null,null,null).draw(0,0,Step.AIM));
        try{NacliBrineDraw.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var x=NacliBrineDraw.candidateOnly(true,roots,SERVER,OWNER,h,cat);
        var high=d(1,3000,10,true,true,false);var low=d(2,3000,1,true,true,false);
        var boss=d(3,3000,99,true,true,true);var uns=d(4,3000,98,true,false,false);
        var transientEffect=d(5,503,2,true,true,false);
        var all=List.of(low,boss,high,low,uns);var reversed=List.of(uns,low,high,boss);
        h.set(f(0,REAL,true,10.001,null),all,reversed);status(State.STALE,x.draw(0,0,Step.AIM));
        h.set(f(1,REAL,false,10,null),all,reversed);status(State.STALE,x.draw(1,1,Step.AIM));
        var fake=new Relic(SIFTER,ITEM,GEN,OTHER,STACK,true);
        h.set(f(2,fake,true,10,choose(low,GEN)),all,reversed);status(State.WINDUP,x.draw(2,2,Step.AIM));
        h.set(f(9,fake,true,10,null),all,reversed);status(State.NOT_READY,x.draw(3,9,Step.FINISH));
        h.set(f(10,fake,true,10,null),all,reversed);eq(new Result(State.DRAWN,40,high.id(),false),x.draw(4,10,Step.FINISH));
        status(State.REPLAY,x.draw(4,10,Step.FINISH));
        h.set(f(249,REAL,true,10,choose(low,GEN)),all,reversed);status(State.NOT_READY,x.draw(5,249,Step.AIM));
        h.set(f(250,REAL,true,10,choose(low,GEN)),all,reversed);status(State.WINDUP,x.draw(6,250,Step.AIM));
        h.set(f(258,REAL,true,10,null),all,reversed);eq(new Result(State.DRAWN,40,low.id(),true),x.draw(7,258,Step.FINISH));
        h.set(f(498,REAL,true,10,choose(transientEffect,GEN)),all,reversed);status(State.WINDUP,x.draw(8,498,Step.AIM));
        h.set(f(506,REAL,true,10,null),List.of(transientEffect,boss,high),List.of(high,boss));
        eq(new Result(State.DRAWN,40,high.id(),false),x.draw(9,506,Step.FINISH));
        h.set(f(746,REAL,true,10,choose(low,GEN)),all,reversed);status(State.WINDUP,x.draw(10,746,Step.AIM));
        var next=new Relic(SIFTER,ITEM,OTHER,OWNER,STACK,true);
        h.set(f(754,next,true,10,null),all,reversed);eq(new Result(State.DRAWN,40,high.id(),false),x.draw(11,754,Step.FINISH));
        h.set(f(994,REAL,true,10,choose(boss,GEN)),all,reversed);status(State.WINDUP,x.draw(12,994,Step.AIM));
        h.set(f(1002,REAL,true,10,null),List.of(boss,uns),List.of(uns,boss));
        eq(new Result(State.DRAWN,55,null,false),x.draw(13,1002,Step.FINISH));
        h.set(f(1242,null,true,10,null),all,reversed);status(State.WINDUP,x.draw(14,1242,Step.AIM));
        h.set(f(1250,null,true,10,null),all,reversed);h.hp=100;
        eq(new Result(State.DRAWN,0,high.id(),false),x.draw(15,1250,Step.FINISH));
        h.set(f(1490,null,true,10,null),all,reversed);status(State.WINDUP,x.draw(16,1490,Step.AIM));
        h.set(f(1498,null,true,10,null),all,reversed);h.hp=98;h.unknown=true;status(State.UNKNOWN,x.draw(17,1498,Step.FINISH));
        status(State.OFF,x.draw(18,1499,Step.AIM));eq(7,h.calls);
        System.out.println("PASS F077 exact Brine Draw one ordinary cleanse, native priority and verified Sifter selection");
    }
}
