package origins.partybond.root;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.MagnemitePolarTrace.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class MagnemitePolarTraceTest {
    static final UUID OWNER=new UUID(47,1),PET_ID=new UUID(47,2),FOE_ID=new UUID(47,3);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE_OBJ=new Object(),REV=new Object(),BOND=new Object(),FOE=new Object(),
        GEO=new Object(),TRACE=new Object();
    static final V EYE=new V(0,65,0),P1=new V(0,65,2),P2=new V(0,65,8),P3=new V(0,65,10),TARGET=new V(0,65,11);
    static Mage m(int tick,PlayerClass role,Object bond){
        return new Mage(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:magnemite",true,true,true,true),role,Affinity.ELECTRIC,PET_ID,bond,LIFE_OBJ,REV,ROOM,EYE,true);
    }
    static Spell hit(int id,int tick,boolean pve){
        return new Spell(new UUID(470,id),new Object(),ACTOR,FOE,FOE_ID,ROOM,tick,TARGET,true,true,pve);
    }
    static class Fixture implements Host {
        Frame a,b;int reads,traces,calls;boolean blocked,uncertain,dodge,shifted;
        void set(int tick,V point,Spell s){a=new Frame(m(tick,PlayerClass.MAGE,BOND),point,s);b=a;reads=traces=0;}
        public Frame current(UUID owner,int tick,Phase p){eq(OWNER,owner);return reads++==0?a:b;}
        public Place point(Mage p,V at,int tick){return new Place(GEO,WORLD,ROOM,at,tick,true,true,true);}
        public PathSample trace(Frame f,int tick){
            List<V> line=dodge||(shifted&&traces++!=0)?List.of(EYE,new V(1,65,4),TARGET):List.of(EYE,TARGET);
            return new PathSample(TRACE,WORLD,ROOM,f.direct().action(),tick,line,!blocked,true);
        }
        public Commit settleMagnetPullOnce(Plan p){
            if(p.exact()!=b||!OWNER.equals(p.owner())||p.poles().size()!=2)throw new AssertionError();
            calls++;if(uncertain)throw new IllegalStateException();
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);var h=new Fixture();
        state(State.OFF,MagnemitePolarTrace.candidateOnly(false,null,null,null,null,null).update(0,0,Phase.AIM));
        try{MagnemitePolarTrace.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var m=MagnemitePolarTrace.candidateOnly(true,roots,SERVER,OWNER,h,cat);
        h.set(0,P1,null);h.a=new Frame(m(0,PlayerClass.HUNTER,BOND),P1,null);
        state(State.STALE,m.update(0,0,Phase.AIM));
        h.set(1,new V(0,65,11.001),null);state(State.INVALID,m.update(1,1,Phase.AIM));
        h.set(2,P1,null);state(State.WINDUP,m.update(2,2,Phase.AIM));
        h.set(6,null,null);state(State.NOT_READY,m.update(3,6,Phase.PIN));
        h.set(7,null,null);eq(new Result(State.PLACED,List.of(new Pole(2,P1,247))),m.update(4,7,Phase.PIN));
        h.set(8,null,hit(1,8,true));state(State.BASE,m.update(5,8,Phase.TRACE));
        h.set(86,P2,null);state(State.NOT_READY,m.update(6,86,Phase.AIM));
        h.set(87,new V(0,65,3.99),null);state(State.INVALID,m.update(7,87,Phase.AIM));
        h.set(88,P2,null);state(State.WINDUP,m.update(8,88,Phase.AIM));
        h.set(93,null,null);eq(new Result(State.PLACED,List.of(new Pole(2,P1,247),new Pole(8,P2,333))),m.update(9,93,Phase.PIN));
        h.set(94,null,hit(2,94,false));state(State.INVALID,m.update(10,94,Phase.TRACE));
        h.set(95,null,hit(3,95,true));h.dodge=true;state(State.BASE,m.update(11,95,Phase.TRACE));h.dodge=false;
        h.set(96,null,hit(4,96,true));h.blocked=true;state(State.STALE,m.update(12,96,Phase.TRACE));h.blocked=false;
        h.set(97,null,hit(5,97,true));h.shifted=true;state(State.STALE,m.update(13,97,Phase.TRACE));h.shifted=false;
        var z=hit(6,98,true);h.set(98,null,z);state(State.QUALIFIED,m.update(14,98,Phase.TRACE));
        h.set(98,null,z);state(State.REPLAY,m.update(15,98,Phase.TRACE));eq(1,h.calls);
        h.set(173,P3,null);state(State.WINDUP,m.update(16,173,Phase.AIM));
        h.set(178,null,null);eq(new Result(State.PLACED,List.of(new Pole(8,P2,333),new Pole(16,P3,418))),m.update(17,178,Phase.PIN));
        h.set(237,null,hit(7,237,true));state(State.BASE,m.update(18,237,Phase.TRACE));
        h.set(238,null,hit(8,238,true));state(State.QUALIFIED,m.update(19,238,Phase.TRACE));eq(2,h.calls);
        h.set(333,null,hit(9,333,true));eq(new Result(State.BASE,List.of(new Pole(16,P3,418))),m.update(20,333,Phase.TRACE));
        h.set(334,null,hit(10,334,true));h.a=new Frame(m(334,PlayerClass.MAGE,new Object()),null,h.a.direct());h.b=h.a;
        eq(new Result(State.BASE,List.of()),m.update(21,334,Phase.TRACE));
        System.out.println("PASS F047 exact polar spacing, single live two-pole ray and no obstacle/replay bypass");
    }
}
