package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.SnoruntSnowHollow.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class SnoruntSnowHollowTest {
    static final UUID OWNER=new UUID(24,1),PET_ID=new UUID(24,2),FOE_ID=new UUID(24,3);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),FOE=new Object(),ROOM=new Object(),LIFE_OBJ=new Object(),REV=new Object(),BOND=new Object(),
        GEO=new Object(),ALT=new Object();
    static final V FEET=new V(0,65,0), EYE=new V(0,66,0), CENTER=FEET;
    static Mage mage(int tick,V feet,PlayerClass role,Object life){
        var r=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:snorunt",true,true,true,true);
        return new Mage(r,role,true,PET_ID,BOND,REV,life,ROOM,feet,new V(feet.x(),feet.y()+1,feet.z()),true,true);
    }
    static Impact hit(int id,int tick,Damage type,Object victim){
        return new Impact(new UUID(240,id),new Object(),FOE,FOE_ID,victim,ROOM,tick,type,true,999);
    }
    static class Fixture implements Host {
        Frame a,b;int reads,applied;boolean changed,loaded=true,unknown;Plan out;
        void set(int tick,V feet,V point,Impact hit){a=new Frame(mage(tick,feet,PlayerClass.MAGE,LIFE_OBJ),point,hit);b=a;reads=0;}
        public Frame current(UUID owner,int tick,Step step){eq(OWNER,owner);return reads++==0?a:b;}
        public Geometry shelterGeometry(Mage m,V c,int tick){
            return new Geometry(changed&&reads>1?ALT:GEO,WORLD,ROOM,c,tick,loaded,true,true);
        }
        public Commit exactReductionOnce(Plan p){
            if(p.frame()!=b||p.hit()!=b.hit()||p.remaining()+p.prevented()!=999||p.prevented()!=99||p.hit().victim()!=ACTOR)
                throw new AssertionError();
            applied++;out=p;
            if(unknown)throw new IllegalStateException("ambiguous");
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void status(Status a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var p=Path.of(args[1]);var h=new Fixture();
        status(Status.OFF,SnoruntSnowHollow.candidateOnly(false,null,null,null,null,null).update(0,0,Step.AIM));
        try{SnoruntSnowHollow.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError("pin");}
        catch(java.io.IOException expected){}
        var x=SnoruntSnowHollow.candidateOnly(true,roots,SERVER,OWNER,h,p);
        h.set(0,FEET,CENTER,null);h.a=new Frame(mage(0,FEET,PlayerClass.MAGE,new Object()),CENTER,null);
        status(Status.STALE,x.update(0,0,Step.AIM));
        h.set(1,FEET,new V(9.001,66,0),null);status(Status.INVALID,x.update(1,1,Step.AIM));
        h.set(2,FEET,CENTER,null);h.loaded=false;status(Status.STALE,x.update(2,2,Step.AIM));h.loaded=true;
        h.set(3,FEET,CENTER,null);status(Status.AIMING,x.update(3,3,Step.AIM));
        h.set(10,FEET,null,null);status(Status.NOT_READY,x.update(4,10,Step.FINISH));
        h.set(11,FEET,null,null);eq(new Result(Status.PLACED,new Shelter(5,CENTER,151),0),x.update(5,11,Step.FINISH));
        h.set(12,FEET,null,hit(1,12,Damage.PVP,ACTOR));status(Status.NO_EFFECT,x.update(6,12,Step.HIT));
        h.set(13,FEET,null,hit(2,13,Damage.SCRIPTED,ACTOR));status(Status.NO_EFFECT,x.update(7,13,Step.HIT));
        h.set(14,FEET,null,hit(3,14,Damage.ICE_DIRECT_PVE,new Object()));status(Status.NO_EFFECT,x.update(8,14,Step.HIT));
        h.set(15,new V(2.501,65,0),null,hit(4,15,Damage.ICE_DIRECT_PVE,ACTOR));status(Status.NO_EFFECT,x.update(9,15,Step.HIT));
        var e=hit(5,16,Damage.ICE_DIRECT_PVE,ACTOR);
        h.set(16,new V(2.5,65,0),null,e);
        eq(new Result(Status.MITIGATED,new Shelter(5,CENTER,151),99),x.update(10,16,Step.HIT));
        h.set(16,FEET,null,e);status(Status.REPLAY,x.update(11,16,Step.HIT));
        h.set(95,FEET,null,hit(6,95,Damage.ICE_DIRECT_PVE,ACTOR));status(Status.NO_EFFECT,x.update(12,95,Step.HIT));
        h.set(96,FEET,null,hit(7,96,Damage.ICE_DIRECT_PVE,ACTOR));status(Status.MITIGATED,x.update(13,96,Step.HIT));eq(2,h.applied);
        h.set(151,FEET,null,hit(8,151,Damage.ICE_DIRECT_PVE,ACTOR));status(Status.NO_EFFECT,x.update(14,151,Step.HIT));
        h.set(250,FEET,CENTER,null);status(Status.NOT_READY,x.update(15,250,Step.AIM));
        h.set(251,FEET,CENTER,null);status(Status.AIMING,x.update(16,251,Step.AIM));
        h.set(259,FEET,null,null);status(Status.PLACED,x.update(17,259,Step.FINISH));
        h.set(260,FEET,null,hit(9,260,Damage.ICE_DIRECT_PVE,ACTOR));
        h.changed=true;status(Status.STALE,x.update(18,260,Step.HIT));h.changed=false;
        h.set(261,FEET,null,hit(10,261,Damage.ICE_DIRECT_PVE,ACTOR));status(Status.NO_EFFECT,x.update(19,261,Step.HIT));
        h.set(499,FEET,CENTER,null);status(Status.AIMING,x.update(20,499,Step.AIM));
        h.set(507,FEET,null,null);status(Status.PLACED,x.update(21,507,Step.FINISH));
        h.set(508,FEET,null,hit(11,508,Damage.ICE_DIRECT_PVE,ACTOR));h.unknown=true;
        status(Status.UNKNOWN,x.update(22,508,Step.HIT));status(Status.OFF,x.update(23,509,Step.HIT));eq(3,h.applied);
        System.out.println("PASS F024 exact Snow Hollow personal Ice mitigation, spacing and lifecycle");
    }
}
