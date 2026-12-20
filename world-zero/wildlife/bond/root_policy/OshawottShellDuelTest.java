package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.OshawottShellDuel.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.PidgeyKeenEye.Body;

public final class OshawottShellDuelTest {
    static final UUID OWNER=new UUID(16,1),PET_ID=new UUID(16,2),FOE_ID=new UUID(16,3),OTHER=new UUID(16,4);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),FOE=new Object(),ROOM=new Object(),LIFE=new Object(),PROFILE=new Object(),BOND=new Object(),TRACE=new Object();
    static final V FEET=new V(0,65,0),EYE=new V(0,66,0),FRONT=new V(0,65,3);
    static Event hit(int id,int tick,boolean incoming,boolean direct,boolean scripted,boolean periodic){
        return new Event(new UUID(160,id),new Object(),incoming?FOE:ACTOR,incoming?ACTOR:FOE,FOE_ID,FOE,ROOM,tick,true,
            direct,scripted,periodic,incoming?1000:0);
    }
    static Duel duel(int tick,Event h,V where,UUID owner,PlayerClass role,Object life){
        var r=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,owner,PET_ID,"cobblemon:oshawott",
            true,true,true,true);
        var b=new Body(new V(where.x()-.2,where.y(),where.z()-.2),new V(where.x()+.2,where.y()+2,where.z()+.2));
        return new Duel(r,role,true,PET_ID,BOND,life,ROOM,PROFILE,FEET,EYE,0,1,where,b,h);
    }
    static final class Authority implements Host {
        Duel a,b;Contact first,second;int reads,traces,parries,ripostes;Parry last;boolean unknown;
        void set(int tick,Event h,V p){
            a=duel(tick,h,p,OWNER,PlayerClass.WARRIOR,LIFE);b=a;
            first=h==null?null:new Contact(TRACE,h.action(),FOE,ROOM,tick,new V(p.x(),66,p.z()),true,true,true);
            second=first;reads=0;traces=0;
        }
        public Duel current(UUID owner,int tick,Phase phase){eq(OWNER,owner);return reads++==0?a:b;}
        public Contact trace(Duel d,int tick,Phase p){return traces++==0?first:second;}
        public Commit parryOnce(Duel d,Parry p){
            if(d!=b||p.event()!=b.event()||p.sight()!=second||!OWNER.equals(p.owner()))throw new AssertionError();
            parries++;last=p;
            if(unknown)throw new IllegalStateException("ambiguous");
            return Commit.APPLIED;
        }
        public Commit classifyRiposteOnce(Duel d,Riposte p){
            if(d!=b||p.event()!=b.event()||p.sight()!=second)throw new AssertionError();
            ripostes++;
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var catalog=Path.of(args[1]);var h=new Authority();
        state(State.OFF,OshawottShellDuel.candidateOnly(false,null,null,null,null,null).dispatch(0,0,Phase.ARM));
        try{OshawottShellDuel.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError("pin");}
        catch(java.io.IOException expected){}
        var d=OshawottShellDuel.candidateOnly(true,roots,SERVER,OWNER,h,catalog);
        h.set(0,null,FRONT);h.a=duel(0,null,FRONT,OTHER,PlayerClass.WARRIOR,LIFE);
        state(State.INVALID,d.dispatch(0,0,Phase.ARM));
        h.set(1,null,FRONT);h.a=duel(1,null,FRONT,OWNER,PlayerClass.PRIEST,LIFE);
        state(State.INVALID,d.dispatch(1,1,Phase.ARM));
        h.set(2,null,FRONT);eq(new Result(State.ARMED,18,-1,null),d.dispatch(2,2,Phase.ARM));
        h.set(3,hit(1,3,true,false,false,false),FRONT);state(State.NO_EFFECT,d.dispatch(3,3,Phase.PARRY));
        h.set(4,hit(2,4,true,true,true,false),FRONT);state(State.NO_EFFECT,d.dispatch(4,4,Phase.PARRY));
        h.set(5,hit(3,5,true,true,false,true),FRONT);state(State.NO_EFFECT,d.dispatch(5,5,Phase.PARRY));
        h.set(6,hit(4,6,true,true,false,false),new V(0,65,-2));state(State.NO_EFFECT,d.dispatch(6,6,Phase.PARRY));
        var e=hit(5,7,true,true,false,false);h.set(7,e,FRONT);
        h.second=new Contact(TRACE,e.action(),FOE,ROOM,7,new V(0,66,3),true,false,true);
        state(State.STALE,d.dispatch(7,7,Phase.PARRY));eq(0,h.parries);
        e=hit(6,17,true,true,false,false);h.set(17,e,FRONT);
        eq(new Result(State.PARRIED,-1,57,null),d.dispatch(8,17,Phase.PARRY));eq(400,h.last.reduction());eq(600,h.last.remainder());
        h.set(17,e,FRONT);state(State.REPLAY,d.dispatch(9,17,Phase.PARRY));
        h.set(18,hit(7,18,true,true,false,false),FRONT);state(State.NO_GUARD,d.dispatch(10,18,Phase.PARRY));
        h.set(19,hit(8,19,false,true,false,false),new V(2,65,2));state(State.NO_EFFECT,d.dispatch(11,19,Phase.RIPOSTE));
        h.set(20,hit(9,20,false,true,false,false),new V(0,65,3.001));state(State.STALE,d.dispatch(12,20,Phase.RIPOSTE));
        h.set(21,hit(10,21,false,true,false,false),FRONT);
        eq(new Result(State.RIPOSTE,-1,-1,Tier.EMPOWERED),d.dispatch(13,21,Phase.RIPOSTE));
        h.set(160,hit(11,160,false,true,false,false),FRONT);state(State.NOT_READY,d.dispatch(14,160,Phase.RIPOSTE));
        h.set(161,hit(12,161,false,true,false,false),FRONT);
        eq(new Result(State.RIPOSTE,-1,-1,Tier.BASIC),d.dispatch(15,161,Phase.RIPOSTE));
        h.set(281,null,FRONT);state(State.NOT_READY,d.dispatch(16,281,Phase.ARM));
        h.set(282,null,FRONT);state(State.ARMED,d.dispatch(17,282,Phase.ARM));
        h.set(298,hit(13,298,true,true,false,false),FRONT);state(State.NO_GUARD,d.dispatch(18,298,Phase.PARRY));
        h.set(562,null,FRONT);state(State.ARMED,d.dispatch(19,562,Phase.ARM));
        h.set(563,hit(14,563,true,true,false,false),FRONT);state(State.PARRIED,d.dispatch(20,563,Phase.PARRY));
        h.set(603,hit(15,603,false,true,false,false),FRONT);
        eq(new Result(State.RIPOSTE,-1,-1,Tier.BASIC),d.dispatch(21,603,Phase.RIPOSTE));
        h.set(842,null,FRONT);state(State.ARMED,d.dispatch(22,842,Phase.ARM));
        e=hit(16,843,true,true,false,false);h.set(843,e,FRONT);h.b=duel(843,e,FRONT,OWNER,PlayerClass.WARRIOR,new Object());
        state(State.STALE,d.dispatch(23,843,Phase.PARRY));eq(2,h.parries);
        eq(3,h.ripostes);
        h.set(1122,null,FRONT);state(State.ARMED,d.dispatch(24,1122,Phase.ARM));
        h.set(1123,hit(17,1123,true,true,false,false),FRONT);h.unknown=true;
        state(State.UNKNOWN,d.dispatch(25,1123,Phase.PARRY));state(State.OFF,d.dispatch(26,1124,Phase.PARRY));
        eq(3,h.parries);
        System.out.println("PASS F016 reviewed guard and riposte timing, front arc, owner and one-shot settlement");
    }
}
