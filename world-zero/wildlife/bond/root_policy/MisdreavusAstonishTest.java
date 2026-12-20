package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.MisdreavusAstonish.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;

public final class MisdreavusAstonishTest {
    static final UUID OWNER=new UUID(15,1),PET_ID=new UUID(15,2),FOE_ID=new UUID(15,3),OTHER=new UUID(15,4);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),FOE=new Object(),ROOM=new Object(),RAY=new Object();
    static final V CENTER=new V(0,65,0),CONTACT=new V(0,66,0);
    static final Body BOX=new Body(new V(-.35,65,-.35),new V(.35,67,.35));
    static Frame f(int id,int tick,PlayerClass cls,TargetKind kind,V feet,UUID owner,double fx,double fz){
        var r=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,owner,PET_ID,"cobblemon:misdreavus",
            true,true,true,true);
        var h=new Hit(new UUID(150,id),new Object(),Source.ASTONISH,ACTOR,FOE,FOE_ID,ROOM,tick,true);
        return new Frame(r,cls,true,PET_ID,BOND,LIFE,REV,ROOM,feet,new V(feet.x(),feet.y()+1,feet.z()),CENTER,BOX,fx,fz,kind,true,h);
    }
    static Frame normal(int id,int tick,V p){return f(id,tick,PlayerClass.ROGUE,TargetKind.CONTROLLED_HOSTILE,p,OWNER,0,1);}
    static class Fixture implements Host {
        Frame a,b;Contact x,y;int read,traces,calls;boolean unknown,refuse;
        void set(Frame frame,boolean sight,boolean first){
            a=frame;b=frame;x=new Contact(RAY,a.hit().nativeAction(),ACTOR,FOE,FOE_ID,ROOM,a.hit().tick(),CONTACT,true,sight,first);
            y=x;read=0;traces=0;
        }
        public Frame current(UUID owner,int tick){eq(OWNER,owner);return read++==0?a:b;}
        public Contact trace(Frame f,int tick){return traces++==0?x:y;}
        public Commit settleAstonishOnce(Frame f,Plan p){
            if(f!=b||p.hit()!=b.hit()||p.contact()!=y||!OWNER.equals(p.owner()))throw new AssertionError();
            calls++;
            if(unknown)throw new IllegalStateException("ambiguous");
            return refuse?Commit.REFUSED:Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var p=Path.of(args[1]);var h=new Fixture();
        state(State.OFF,MisdreavusAstonish.candidateOnly(false,null,null,null,null,null).strike(0,0));
        try{MisdreavusAstonish.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError("bad pin");}
        catch(java.io.IOException expected){}
        var a=MisdreavusAstonish.candidateOnly(true,roots,SERVER,OWNER,h,p);
        var rear=new V(0,65,-3);var front=new V(0,65,3);
        h.set(f(1,0,PlayerClass.ROGUE,TargetKind.PLAYER,rear,OWNER,0,1),true,true);state(State.INVALID,a.strike(0,0));
        h.set(f(2,1,PlayerClass.MAGE,TargetKind.CONTROLLED_HOSTILE,rear,OWNER,0,1),true,true);state(State.INVALID,a.strike(1,1));
        h.set(f(3,2,PlayerClass.ROGUE,TargetKind.CONTROLLED_HOSTILE,rear,OTHER,0,1),true,true);state(State.INVALID,a.strike(2,2));
        h.set(normal(4,3,rear),false,true);state(State.STALE,a.strike(3,3));
        h.set(normal(5,4,rear),true,false);state(State.STALE,a.strike(4,4));
        h.set(normal(6,5,new V(0,65,-3.001)),true,true);state(State.STALE,a.strike(5,5));
        h.set(normal(7,6,rear),true,true);h.b=f(7,6,PlayerClass.ROGUE,TargetKind.CONTROLLED_HOSTILE,rear,OWNER,1,0);
        state(State.STALE,a.strike(6,6));eq(0,h.calls);
        var h8=normal(8,7,rear);h.set(h8,true,true);
        eq(new Result(State.SETTLED,Tier.REAR),a.strike(7,7));
        h.set(h8,true,true);state(State.REPLAY,a.strike(8,7));
        h.set(normal(9,106,front),true,true);state(State.COOLDOWN,a.strike(9,106));
        h.set(normal(10,107,front),true,true);eq(new Result(State.SETTLED,Tier.NORMAL),a.strike(10,107));
        h.set(normal(11,207,new V(Math.sqrt(3),65,-1.0001)),true,true);
        eq(new Result(State.SETTLED,Tier.REAR),a.strike(11,207));
        h.set(normal(12,307,new V(Math.sqrt(3),65,-.9999)),true,true);
        eq(new Result(State.SETTLED,Tier.NORMAL),a.strike(12,307));
        h.set(normal(13,407,new V(0,65,0)),true,true);
        eq(new Result(State.SETTLED,Tier.NORMAL),a.strike(13,407));
        h.set(normal(14,507,rear),true,true);h.unknown=true;state(State.UNKNOWN,a.strike(14,507));
        state(State.OFF,a.strike(15,508));eq(6,h.calls);
        System.out.println("PASS F015 Astonish exact rear arc, first contact/LOS, timing and replay");
    }
}
