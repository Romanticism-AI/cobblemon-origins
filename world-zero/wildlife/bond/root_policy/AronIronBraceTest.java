package origins.partybond.root;

import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.AronIronBrace.*;

public final class AronIronBraceTest {
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),
        PARTY=new Object(),PET=new Object(),PROFILE=new Object(),ROLE=new Object(),BOND=new Object(),ROOM=new Object(),STACK=new Object();
    static final UUID OWNER=new UUID(33,1),PET_ID=new UUID(33,2),ITEM=new UUID(33,3),GEN=new UUID(33,4),ALT=new UUID(33,5);
    static final Chest REAL=new Chest(OREGUARD,ITEM,GEN,OWNER,2,STACK);
    static final class Host implements PrivateHost {
        Chest chest,swap; boolean change,guardian=true,gear=true,unknown; Object room=ROOM,session=SESSION;
        Hit hit; int reads,calls; long serial=-1; Frame last;
        public Frame current(UUID id,int tick,Step step){
            eq(OWNER,id);
            var root=new Read(SERVER,WORLD,ACTOR,session,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
                "cobblemon:aron",true,true,true,true);
            return last=new Frame(root,new Guardian(session,PROFILE,ROLE,OWNER),Affinity.STEEL,true,PET_ID,BOND,room,
                true,change&&reads++%2==1?swap:chest,gear,hit);
        }
        public boolean reservedGuardian(Guardian g){return guardian&&g.roleGrant()==ROLE;}
        public Commit applyOnce(Frame exact,Plan p){
            if(exact!=last||p.hit()!=hit||!OWNER.equals(p.owner())||p.remaining()<=0)
                throw new AssertionError("wrong write");
            calls++;
            if(unknown)throw new IllegalStateException("ambiguous");
            return Commit.APPLIED;
        }
        Result go(AronIronBrace a,int tick,Step step,Hit h){hit=h;return a.observe(++serial,tick,step);}
    }
    static Hit h(int i,int tick,boolean direct,boolean hostile,boolean unavoidable,boolean settled,int loss){
        return new Hit(new UUID(333,i),new Object(),ACTOR,ROOM,tick,1000,hostile,direct,unavoidable,settled,loss);
    }
    static Hit received(Hit h,int dealt){
        return new Hit(h.id(),h.nativeAction(),h.victim(),h.room(),h.tick(),h.units(),h.hostile(),
            h.direct(),h.unavoidable(),true,dealt);
    }
    static void eq(Object want,Object got){if(!want.equals(got))throw new AssertionError(want+" != "+got);}
    static void state(State expected,Result got){eq(expected,got.state());}
    static void plated(Result r,int plates){eq(plates,r.plates());}
    static void armed(Result got,int percent,int until,int plates){
        state(State.ARMED,got);eq(percent,got.percent());eq(until,got.until());plated(got,plates);
    }
    static AronIronBrace setup(RootBondPolicy roots,Host h,Path p)throws Exception{
        return AronIronBrace.candidateOnly(true,roots,SERVER,OWNER,h,p);
    }
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var catalog=Path.of(args[1]);var host=new Host();
        state(State.OFF,AronIronBrace.candidateOnly(false,null,null,null,null,null).observe(0,0,Step.START));
        try{setup(roots,host,Path.of(args[0]));throw new AssertionError("bad catalog");}
        catch(java.io.IOException expected){}
        var a=setup(roots,host,catalog);
        host.guardian=false;state(State.STALE,host.go(a,0,Step.START,null));
        host.guardian=true;host.chest=REAL;
        state(State.WINDUP,host.go(a,1,Step.START,null));
        state(State.NOT_READY,host.go(a,3,Step.FINISH,null));
        armed(host.go(a,4,Step.FINISH,null),20,54,0);
        var strike=h(1,5,true,true,false,false,0);
        var damage=host.go(a,5,Step.DAMAGE_PLAN,strike);
        state(State.APPLIED,damage);eq(200,damage.plan().reduction());eq(800,damage.plan().remaining());
        state(State.REPLAY,host.go(a,5,Step.DAMAGE_PLAN,strike));
        plated(host.go(a,5,Step.RECEIVED,received(strike,800)),0);
        state(State.REPLAY,host.go(a,5,Step.RECEIVED,received(strike,800)));
        plated(host.go(a,6,Step.RECEIVED,h(2,6,true,false,false,true,200)),0);
        plated(host.go(a,7,Step.RECEIVED,h(3,7,false,true,false,true,200)),0);
        plated(host.go(a,8,Step.RECEIVED,h(4,8,true,true,false,true,0)),0);
        plated(host.go(a,9,Step.RECEIVED,h(5,9,true,true,false,true,300)),1);
        plated(host.go(a,10,Step.RECEIVED,h(6,10,true,true,false,true,300)),1);
        plated(host.go(a,11,Step.RECEIVED,h(7,11,true,true,false,true,300)),1);
        var unavoidable=h(8,12,true,true,true,false,0);
        state(State.NO_EFFECT,host.go(a,12,Step.DAMAGE_PLAN,unavoidable));eq(1,host.calls);
        state(State.NO_EFFECT,host.go(a,54,Step.DAMAGE_PLAN,h(9,54,true,true,false,false,0)));
        plated(host.go(a,89,Step.RECEIVED,h(10,89,true,true,false,true,300)),1);
        plated(host.go(a,90,Step.RECEIVED,h(11,90,true,true,false,true,300)),2);
        plated(host.go(a,209,Step.RECEIVED,h(12,209,true,true,false,true,0)),1);
        state(State.NOT_READY,host.go(a,243,Step.START,null));
        state(State.WINDUP,host.go(a,244,Step.START,null));
        armed(host.go(a,247,Step.FINISH,null),25,317,0);
        var riveted=host.go(a,248,Step.DAMAGE_PLAN,h(13,248,true,true,false,false,0));
        eq(250,riveted.plan().reduction());eq(750,riveted.plan().remaining());
        host.chest=new Chest(OREGUARD,ITEM,ALT,OWNER,2,STACK);
        state(State.NO_EFFECT,host.go(a,249,Step.DAMAGE_PLAN,h(14,249,true,true,false,false,0)));
        eq(2,host.calls);
        host.chest=null;
        plated(host.go(a,450,Step.RECEIVED,h(15,450,true,true,false,true,400)),0);
        plated(host.go(a,451,Step.RECEIVED,h(16,451,true,true,false,true,400)),1);
        state(State.WINDUP,host.go(a,487,Step.START,null));
        armed(host.go(a,490,Step.FINISH,null),32,540,0);
        var base=host.go(a,491,Step.DAMAGE_PLAN,h(17,491,true,true,false,false,0));
        eq(320,base.plan().reduction());eq(680,base.plan().remaining());
        host.unknown=true;
        state(State.UNKNOWN,host.go(a,492,Step.DAMAGE_PLAN,h(18,492,true,true,false,false,0)));
        state(State.OFF,host.go(a,493,Step.DAMAGE_PLAN,h(19,493,true,true,false,false,0)));
        eq(4,host.calls);
        var fresh=new Host();var b=setup(roots,fresh,catalog);fresh.chest=REAL;
        fresh.change=true;fresh.swap=new Chest(OREGUARD,ITEM,ALT,OWNER,2,STACK);
        state(State.STALE,fresh.go(b,0,Step.START,null));
        fresh.change=false;fresh.gear=false;state(State.STALE,fresh.go(b,1,Step.START,null));
        fresh.gear=true;fresh.chest=new Chest(OREGUARD,ITEM,GEN,ALT,2,STACK);
        state(State.STALE,fresh.go(b,2,Step.START,null));
        fresh.chest=REAL;state(State.WINDUP,fresh.go(b,3,Step.START,null));
        fresh.chest=new Chest(OREGUARD,ITEM,ALT,OWNER,2,STACK);
        state(State.STALE,fresh.go(b,6,Step.FINISH,null));
        fresh.chest=null;
        plated(fresh.go(b,7,Step.RECEIVED,h(20,7,true,true,false,true,200)),0);
        plated(fresh.go(b,8,Step.RECEIVED,h(21,8,true,true,false,true,200)),1);
        fresh.session=new Object();
        state(State.WINDUP,fresh.go(b,9,Step.START,null));
        armed(fresh.go(b,12,Step.FINISH,null),20,62,0);
        System.out.println("PASS F033 exact reserved Ore Plating and Iron Brace/Riveted settlement");
    }
}
