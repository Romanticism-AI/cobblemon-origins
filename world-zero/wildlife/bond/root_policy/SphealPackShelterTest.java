package origins.partybond.root;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.SphealPackShelter.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class SphealPackShelterTest {
    static final UUID OWNER=new UUID(25,1),PET_ID=new UUID(25,2),ROLL_ID=new UUID(25,3);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),POKEPARTY=new Object(),
        PET=new Object(),FOE=new Object(),ROOM=new Object(),LIFE_OBJ=new Object(),REV=new Object(),BOND=new Object(),
        ROLE=new Object(),PARTY=new Object(),GEO=new Object(),SWEPT=new Object();
    static final V FEET=new V(0,65,0),LAND=new V(4,65,0);
    static Caster mage(int tick,boolean valid){
        return new Caster(new Read(SERVER,WORLD,ACTOR,SESSION,POKEPARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:spheal",true,true,true,true),new Guardian(OWNER,SESSION,REV,valid?ROLE:new Object()),
            Affinity.ICE,PET_ID,BOND,LIFE_OBJ,ROOM,PARTY,FEET,true);
    }
    static Ally ally(int i,double x,boolean consent){
        return new Ally(new UUID(250,i),new Object(),new Object(),new Object(),PARTY,ROOM,new Object(),new V(x,65,0),true,true,consent);
    }
    static Impact hit(int i,int tick,Ally a,boolean ordinary,int strongest){
        return new Impact(new UUID(251,i),new Object(),FOE,a.actor(),ROOM,tick,1000,strongest,ordinary,true);
    }
    static final Roll ROLL=new Roll(ROLL_ID,SWEPT,ACTOR,SESSION,BOND,ROOM,LAND,0,true,true);
    static class Fixture implements Host {
        View a,b;int reads,calls;boolean unknown;Plan last;
        void set(int tick,Roll r,List<Ally> list,Ally a,Impact h){
            this.a=new View(mage(tick,true),r,true,list,a,h);this.b=this.a;reads=0;
        }
        public View current(UUID owner,int tick,Phase phase){eq(OWNER,owner);return reads++==0?a:b;}
        public boolean provisionalGuardian(Guardian g){return g.reservedGrant()==ROLE;}
        public Center center(Caster c,V at,int tick){return new Center(GEO,WORLD,ROOM,at,tick,true,true,true);}
        public Commit reduceStrongestOnce(View v,Plan p){
            if(v!=b||p.impact()!=b.impact()||p.target()!=b.recipient()||p.remaining()!=940||p.reduction()!=60)
                throw new AssertionError("wrong effect");
            calls++;last=p;if(unknown)throw new IllegalStateException();
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void status(Status a,Result b){eq(a,b.status());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var p=Path.of(args[1]);var h=new Fixture();
        status(Status.OFF,SphealPackShelter.candidateOnly(false,null,null,null,null,null).cast(0,0,Phase.AIM));
        try{SphealPackShelter.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var v=SphealPackShelter.candidateOnly(true,roots,SERVER,OWNER,h,p);
        var group=new ArrayList<Ally>();for(int i=1;i<=36;i++)group.add(ally(i,7,true));
        var one=group.get(0);var two=group.get(1);var far=ally(55,7.001,true);var decline=ally(56,5,false);
        group.addAll(List.of(one,far,decline));var reverse=new ArrayList<>(group);Collections.reverse(reverse);
        h.set(0,ROLL,group,null,null);h.a=new View(mage(0,false),ROLL,true,group,null,null);
        status(Status.STALE,v.cast(0,0,Phase.AIM));
        h.set(1,ROLL,group,null,null);status(Status.WINDUP,v.cast(1,1,Phase.AIM));
        h.set(7,ROLL,group,null,null);status(Status.NOT_READY,v.cast(2,7,Phase.FINISH));
        h.set(8,ROLL,group,null,null);h.b=new View(mage(8,true),ROLL,true,reverse,null,null);
        eq(new Result(Status.COVERED,36,88),v.cast(3,8,Phase.FINISH));
        h.set(9,null,group,far,hit(1,9,far,true,0));status(Status.NO_EFFECT,v.cast(4,9,Phase.DEFEND));
        h.set(10,null,group,decline,hit(2,10,decline,true,0));status(Status.NO_EFFECT,v.cast(5,10,Phase.DEFEND));
        h.set(11,null,group,two,hit(3,11,two,false,0));status(Status.STALE,v.cast(6,11,Phase.DEFEND));
        h.set(12,null,group,two,hit(4,12,two,true,6));status(Status.NO_EFFECT,v.cast(7,12,Phase.DEFEND));
        var hit=hit(5,13,two,true,3);h.set(13,null,group,two,hit);
        status(Status.REDUCED,v.cast(8,13,Phase.DEFEND));eq(1,h.calls);
        h.set(13,null,group,two,hit);status(Status.REPLAY,v.cast(9,13,Phase.DEFEND));eq(1,h.calls);
        var reduced=new ArrayList<>(group);reduced.removeIf(a->a.owner().equals(one.owner()));
        h.set(14,null,reduced,one,hit(6,14,one,true,0));eq(new Result(Status.NO_EFFECT,35,88),v.cast(10,14,Phase.DEFEND));
        h.set(15,null,group,one,hit(7,15,one,true,0));status(Status.NO_EFFECT,v.cast(11,15,Phase.DEFEND));
        h.set(88,null,group,two,hit(8,88,two,true,0));status(Status.NO_EFFECT,v.cast(12,88,Phase.DEFEND));
        h.set(287,null,group,null,null);status(Status.NOT_READY,v.cast(13,287,Phase.AIM));
        h.set(288,ROLL,group,null,null);status(Status.STALE,v.cast(14,288,Phase.AIM));
        var here=ally(72,2,true);
        h.set(289,null,List.of(here),null,null);status(Status.WINDUP,v.cast(15,289,Phase.AIM));
        h.set(296,null,List.of(here),null,null);eq(new Result(Status.COVERED,1,376),v.cast(16,296,Phase.FINISH));
        h.set(297,null,List.of(here),here,hit(9,297,here,true,0));h.unknown=true;
        status(Status.UNKNOWN,v.cast(17,297,Phase.DEFEND));status(Status.OFF,v.cast(18,298,Phase.DEFEND));eq(2,h.calls);
        System.out.println("PASS F025 exact Pack Shelter Roll/fixed center, strongest-only consent and exit");
    }
}
