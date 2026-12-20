package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.BudewDewpatch.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class BudewDewpatchTest {
    static final UUID OWNER=new UUID(35,1),PET_ID=new UUID(35,2),ALLY_ID=new UUID(35,3),INSTANCE=new UUID(35,4),
        GEN=new UUID(35,5),OTHER=new UUID(35,6);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),ALLY=new Object(),
        ALLY_SESSION=new Object(),ALLY_LIFE=new Object(),CONSENT=new Object(),TRAIN=new Object(),WALK=new Object(),
        MEDIC=new Object(),ANCHOR=new Object(),STACK=new Object();
    static final V EYE=new V(0,66,0),POINT=new V(0,65,0);
    static final Gear REAL=new Gear(BROOCH,INSTANCE,GEN,OWNER,STACK,true);
    static Frame f(int tick,Gear g,boolean solo,boolean willing,double x){
        var r=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,"cobblemon:budew",true,true,true,true);
        var priest=new Priest(r,PlayerClass.PRIEST,Affinity.GRASS,PET_ID,BOND,REV,LIFE,ROOM,solo?null:TRAIN,true,solo,EYE,true,true,g);
        return new Frame(priest,POINT,new Ally(solo?OWNER:ALLY_ID,solo?ACTOR:ALLY,solo?SESSION:ALLY_SESSION,
            solo?LIFE:ALLY_LIFE,solo?null:TRAIN,ROOM,CONSENT,new V(x,65,0),true,true,willing));
    }
    static class Fixture implements Host {
        Frame a,b;int reads,calls,hp=10,max=100,dmgAge=11;double walking=1;boolean pushed,hostile=true,uncertain;
        void set(Frame f){a=f;b=f;reads=0;}
        public Frame current(UUID owner,int tick,Phase p){eq(OWNER,owner);return reads++==0?a:b;}
        public Site site(Priest p,V at,int tick){return new Site(ANCHOR,WORLD,ROOM,at,tick,true,true,true);}
        public Walk actualMovement(Frame f,Patch p,int tick){
            return new Walk(new UUID(355,tick),WALK,f.ally().player(),f.ally().life(),ROOM,p.cast(),tick-1,tick,walking,true,false,pushed,false);
        }
        public Health actualHealthAndDamage(Frame f,int tick){
            return new Health(MEDIC,f.ally().player(),f.ally().life(),ROOM,tick,hp,max,100,new UUID(356,tick),tick-dmgAge,hostile);
        }
        public Commit healOnce(Frame frame,Plan p){
            if(frame!=b||p.recipient()!=b.ally()||p.heal()>max-hp)throw new AssertionError();
            calls++;if(uncertain)throw new IllegalStateException();
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);var h=new Fixture();
        state(State.OFF,BudewDewpatch.candidateOnly(false,null,null,null,null,null).dispatch(0,0,Phase.STEP));
        try{BudewDewpatch.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var d=BudewDewpatch.candidateOnly(true,roots,SERVER,OWNER,h,cat);
        h.set(f(0,null,false,true,2.5));state(State.WINDUP,d.dispatch(0,0,Phase.AIM));
        h.set(f(7,null,false,true,2.5));eq(new Result(State.LAID,new Patch(1,POINT,Mode.BASE,27,147),0),d.dispatch(1,7,Phase.LAY));
        h.set(f(26,null,false,true,2.5));state(State.NO_EFFECT,d.dispatch(2,26,Phase.STEP));
        h.set(f(27,null,false,true,2.5));state(State.NO_EFFECT,d.dispatch(3,27,Phase.STEP)); // no whole post-arm walk yet
        h.set(f(28,null,false,true,2.5));h.walking=.999;state(State.NO_EFFECT,d.dispatch(4,28,Phase.STEP));
        h.walking=1;h.pushed=true;
        h.set(f(29,null,false,true,2.5));state(State.NO_EFFECT,d.dispatch(5,29,Phase.STEP));h.pushed=false;
        h.hostile=false;h.set(f(30,null,false,true,2.5));state(State.NO_EFFECT,d.dispatch(6,30,Phase.STEP));h.hostile=true;
        h.set(f(31,null,false,true,2.501));state(State.NO_EFFECT,d.dispatch(7,31,Phase.STEP));
        h.set(f(32,null,false,false,2.5));state(State.NO_EFFECT,d.dispatch(8,32,Phase.STEP));
        h.set(f(33,null,false,true,2.5));eq(new Result(State.HEALED,new Patch(1,POINT,Mode.BASE,27,147),80),d.dispatch(9,33,Phase.STEP));
        h.set(f(34,null,false,true,2.5));state(State.NO_EFFECT,d.dispatch(10,34,Phase.STEP));eq(1,h.calls);
        h.set(f(147,null,false,true,2.5));state(State.NO_EFFECT,d.dispatch(11,147,Phase.STEP));
        h.set(f(206,REAL,true,false,0));state(State.NOT_READY,d.dispatch(12,206,Phase.AIM));
        h.set(f(207,REAL,true,false,0));state(State.WINDUP,d.dispatch(13,207,Phase.AIM));
        h.set(f(214,new Gear(BROOCH,INSTANCE,OTHER,OWNER,STACK,true),true,false,0));state(State.STALE,d.dispatch(14,214,Phase.LAY));
        h.set(f(215,new Gear(BROOCH,INSTANCE,GEN,OTHER,STACK,true),true,false,0));state(State.STALE,d.dispatch(15,215,Phase.AIM));
        h.set(f(216,REAL,true,false,0));state(State.WINDUP,d.dispatch(16,216,Phase.AIM));
        h.set(f(223,REAL,true,false,0));eq(new Result(State.LAID,new Patch(17,POINT,Mode.TILTED,238,343),0),d.dispatch(17,223,Phase.LAY));
        h.set(f(239,REAL,true,false,0));h.dmgAge=141;state(State.NO_EFFECT,d.dispatch(18,239,Phase.STEP));
        h.set(f(240,REAL,true,false,0));h.dmgAge=140;
        eq(new Result(State.HEALED,new Patch(17,POINT,Mode.TILTED,238,343),55),d.dispatch(19,240,Phase.STEP));
        eq(2,h.calls);
        h.set(f(423,null,false,true,2.5));state(State.WINDUP,d.dispatch(20,423,Phase.AIM));
        h.set(f(430,null,false,true,2.5));state(State.LAID,d.dispatch(21,430,Phase.LAY));
        h.set(f(451,null,false,true,2.5));h.hp=100;state(State.NO_EFFECT,d.dispatch(22,451,Phase.STEP));
        h.set(f(452,null,false,true,2.5));h.hp=97;h.uncertain=true;
        state(State.UNKNOWN,d.dispatch(23,452,Phase.STEP));state(State.OFF,d.dispatch(24,453,Phase.STEP));eq(3,h.calls);
        System.out.println("PASS F035 exact Dewpatch arming, own motion and single real hostile ally heal");
    }
}
