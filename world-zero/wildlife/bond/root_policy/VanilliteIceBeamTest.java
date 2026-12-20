package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.VanilliteIceBeam.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class VanilliteIceBeamTest {
    static final UUID OWNER=new UUID(30,1),PET_ID=new UUID(30,2),FOE_ID=new UUID(30,3),ITEM=new UUID(30,4),
        GEN=new UUID(30,5),OTHER=new UUID(30,6);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),FOE=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),RAY=new Object(),STACK=new Object();
    static final V EYE=new V(0,66,0);
    static final Item REAL=new Item(NOZZLE,ITEM,GEN,OWNER,STACK,true);
    static Witness f(int event,int tick,Object action,Item gear,boolean beam,double range,boolean manual){
        var r=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:vanillite",true,true,true,true);
        return new Witness(new Mage(r,PlayerClass.MAGE,true,PET_ID,BOND,REV,LIFE,ROOM,EYE,true,gear),
            new Shoot(new UUID(300,event),action,ACTOR,FOE,FOE_ID,ROOM,tick,new V(0,66,range),
                true,manual,true,true,beam,beam,!beam));
    }
    static class Fixture implements Host {
        Witness a,b;int reads,calls;boolean block,uncertain;Commit result=Commit.HIT;Plan last;
        void set(Witness w){a=w;b=w;reads=0;}
        public Witness current(UUID owner,int tick,Step step){eq(OWNER,owner);return reads++==0?a:b;}
        public Ray directRay(Witness w,int tick,Step s){
            return new Ray(RAY,w.shot().action(),FOE,ROOM,w.shot().contact(),tick,true,!block,true);
        }
        public Commit beamOnce(Plan p){
            if(p.exact()!=b||!OWNER.equals(p.owner()))throw new AssertionError();
            calls++;last=p;
            if(uncertain)throw new IllegalStateException();
            return result;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void status(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);var h=new Fixture();
        status(State.OFF,VanilliteIceBeam.candidateOnly(false,null,null,null,null,null).update(0,0,Step.AIM));
        try{VanilliteIceBeam.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var w=VanilliteIceBeam.candidateOnly(true,roots,SERVER,OWNER,h,cat);Object a=new Object();
        h.set(f(1,0,new Object(),null,false,6,false));status(State.STALE,w.update(0,0,Step.ACQUIRE));
        var first=f(2,1,new Object(),null,false,6,true);h.set(first);
        eq(new Result(State.ACQUIRED,1,null,false),w.update(1,1,Step.ACQUIRE));
        h.set(first);status(State.REPLAY,w.update(2,1,Step.ACQUIRE));
        h.set(f(3,40,new Object(),null,false,6,true));status(State.NO_GAIN,w.update(3,40,Step.ACQUIRE));
        h.set(f(4,41,new Object(),null,false,6,true));eq(new Result(State.ACQUIRED,2,null,false),w.update(4,41,Step.ACQUIRE));
        h.set(f(5,42,a,null,true,15,true));eq(new Result(State.AIMING,2,Variant.BASE,false),w.update(5,42,Step.AIM));
        h.set(f(5,48,a,null,true,15,true));status(State.NOT_READY,w.update(6,48,Step.FIRE));
        h.set(f(5,51,a,null,true,15,true));h.result=Commit.MISS;
        eq(new Result(State.MISS,2,Variant.BASE,false),w.update(7,51,Step.FIRE));
        eq(true,h.last.spendsTwoCasings());
        h.set(f(6,121,new Object(),null,false,6,true));eq(new Result(State.ACQUIRED,2,null,false),w.update(8,121,Step.ACQUIRE));
        h.set(f(7,200,new Object(),null,false,6,true));eq(new Result(State.ACQUIRED,2,null,false),w.update(9,200,Step.ACQUIRE));
        h.set(f(8,240,new Object(),null,false,6,true));eq(new Result(State.NO_GAIN,2,null,false),w.update(10,240,Step.ACQUIRE));
        h.set(f(9,241,a,REAL,true,12.001,true));status(State.STALE,w.update(11,241,Step.AIM));
        var fake=new Item(NOZZLE,ITEM,GEN,OTHER,STACK,true);
        h.set(f(10,242,a,fake,true,12,true));status(State.STALE,w.update(12,242,Step.AIM));
        h.set(f(11,243,a,REAL,true,12,true));eq(new Result(State.AIMING,1,Variant.NOZZLE,false),w.update(13,243,Step.AIM));
        var reequipped=new Item(NOZZLE,ITEM,OTHER,OWNER,STACK,true);
        h.set(f(11,249,a,reequipped,true,12,true));status(State.STALE,w.update(14,249,Step.FIRE));eq(1,h.calls);
        h.set(f(12,250,new Object(),REAL,false,6,true));eq(new Result(State.ACQUIRED,2,null,false),w.update(15,250,Step.ACQUIRE));
        h.set(f(13,251,a,REAL,true,12,true));eq(new Result(State.AIMING,2,Variant.NOZZLE,false),w.update(16,251,Step.AIM));
        h.set(f(13,257,a,REAL,true,12,true));h.result=Commit.HIT;
        eq(new Result(State.FIRED,0,Variant.NOZZLE,true),w.update(17,257,Step.FIRE));eq(2,h.calls);
        h.set(f(13,258,a,REAL,true,12,true));status(State.NOT_READY,w.update(18,258,Step.FIRE));
        h.set(f(14,437,a,null,true,15,true));status(State.AIMING,w.update(19,437,Step.AIM));
        h.set(f(14,446,a,null,true,15,true));h.uncertain=true;status(State.UNKNOWN,w.update(20,446,Step.FIRE));
        status(State.OFF,w.update(21,447,Step.AIM));
        System.out.println("PASS F030 exact Ice Beam/Nozzle cast range, independent Casing expiry and hit-only spend");
    }
}
