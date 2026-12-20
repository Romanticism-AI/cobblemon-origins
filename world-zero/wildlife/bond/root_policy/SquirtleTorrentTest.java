package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.SquirtleTorrent.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class SquirtleTorrentTest {
    static final UUID OWNER=new UUID(26,1),PET_ID=new UUID(26,2),FOE_ID=new UUID(26,3);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),FOE=new Object(),ROOM=new Object(),LIFE_OBJ=new Object(),REV=new Object(),BOND=new Object(),
        ROLE=new Object(),ORACLE=new Object(),BRACE=new Object();
    static final V EYE=new V(0,66,0);
    static Caster mage(int tick,Object life,boolean guardian){
        return new Caster(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:squirtle",true,true,true,true),new Guardian(OWNER,SESSION,REV,guardian?ROLE:new Object()),
            true,PET_ID,BOND,life,ROOM,EYE);
    }
    static Incoming h(int id,int tick,int before,int after,int blocked,boolean direct){
        return new Incoming(new UUID(260,id),new Object(),FOE,ACTOR,ROOM,tick,true,direct,1000,before,after,blocked,blocked==0?null:BRACE);
    }
    static Jet j(int id,int tick,double distance,boolean first){
        return new Jet(new UUID(261,id),new Object(),ACTOR,FOE,FOE_ID,ROOM,new V(0,66,distance),tick,true,true,true,true,first);
    }
    static class Fixture implements Host {
        Frame a,b;int reads,tries;boolean stale,uncertain,miss;
        void set(int tick,Incoming h,Jet j){a=new Frame(mage(tick,LIFE_OBJ,true),h,j);b=a;reads=0;}
        public Frame current(UUID owner,int tick,Phase p){eq(OWNER,owner);return reads++==0?a:b;}
        public boolean reservedGuardian(Guardian g){return g.role()==ROLE;}
        public Receipt corroborate(Frame f,int tick,Phase p){
            boolean d=p==Phase.DAMAGE_TAKEN;return new Receipt(ORACLE,d?f.incoming().action():f.jet().action(),d?ACTOR:FOE,
                ROOM,tick,!(stale&&reads>1));
        }
        public Commit spendOnSuccessfulJetOnce(Plan p){
            if(p.exact()!=b||p.jet()!=b.jet()||p.trigger()==null)throw new AssertionError();
            tries++;
            if(uncertain)throw new IllegalStateException("ambiguous");
            return miss?Commit.MISS:Commit.APPLIED_ON_HIT;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var p=Path.of(args[1]);var f=new Fixture();
        eq(State.OFF,SquirtleTorrent.candidateOnly(false,null,null,null,null,null).handle(0,0,Phase.WATER_JET));
        try{SquirtleTorrent.candidateOnly(true,roots,SERVER,OWNER,f,Path.of(args[0]));throw new AssertionError("pin");}
        catch(java.io.IOException expected){}
        var x=SquirtleTorrent.candidateOnly(true,roots,SERVER,OWNER,f,p);
        f.set(0,h(1,0,900,300,0,true),null);f.a=new Frame(mage(0,LIFE_OBJ,false),f.a.incoming(),null);
        eq(State.INVALID,x.handle(0,0,Phase.DAMAGE_TAKEN));
        f.set(1,h(2,1,900,350,0,false),null);eq(State.INVALID,x.handle(1,1,Phase.DAMAGE_TAKEN));
        f.set(2,h(3,2,350,100,0,true),null);eq(State.BASE,x.handle(2,2,Phase.DAMAGE_TAKEN));
        f.set(3,h(4,3,800,600,49,true),null);eq(State.BASE,x.handle(3,3,Phase.DAMAGE_TAKEN));
        f.set(4,h(5,4,800,600,50,true),null);f.stale=true;eq(State.STALE,x.handle(4,4,Phase.DAMAGE_TAKEN));f.stale=false;
        f.set(5,h(6,5,800,600,50,true),null);eq(State.ARMED,x.handle(5,5,Phase.DAMAGE_TAKEN));
        f.set(6,h(7,6,351,350,0,true),null);eq(State.COOLDOWN,x.handle(6,6,Phase.DAMAGE_TAKEN));
        f.set(7,null,j(1,7,10.001,true));eq(State.INVALID,x.handle(7,7,Phase.WATER_JET));
        f.set(8,null,j(2,8,10,false));eq(State.INVALID,x.handle(8,8,Phase.WATER_JET));
        var m=j(3,9,10,true);f.set(9,null,m);f.miss=true;eq(State.MISS,x.handle(9,9,Phase.WATER_JET));f.miss=false;
        f.set(9,null,m);eq(State.REPLAY,x.handle(10,9,Phase.WATER_JET));
        f.set(10,null,j(4,10,10,true));eq(State.APPLIED,x.handle(11,10,Phase.WATER_JET));
        f.set(11,null,j(5,11,10,true));eq(State.BASE,x.handle(12,11,Phase.WATER_JET));
        f.set(245,h(8,245,351,350,0,true),null);eq(State.ARMED,x.handle(13,245,Phase.DAMAGE_TAKEN));
        f.set(325,null,j(6,325,8,true));eq(State.BASE,x.handle(14,325,Phase.WATER_JET));
        f.set(485,h(9,485,800,600,50,true),null);eq(State.ARMED,x.handle(15,485,Phase.DAMAGE_TAKEN));
        f.set(486,null,j(7,486,7,true));f.b=new Frame(mage(486,new Object(),true),null,f.a.jet());
        eq(State.STALE,x.handle(16,486,Phase.WATER_JET));
        f.set(487,null,j(8,487,7,true));eq(State.BASE,x.handle(17,487,Phase.WATER_JET));
        f.set(725,h(10,725,351,350,0,true),null);eq(State.ARMED,x.handle(18,725,Phase.DAMAGE_TAKEN));
        f.set(726,null,j(9,726,10,true));f.uncertain=true;eq(State.UNKNOWN,x.handle(19,726,Phase.WATER_JET));
        eq(State.OFF,x.handle(20,727,Phase.WATER_JET));eq(3,f.tries);
        System.out.println("PASS F026 exact Torrent, 5% real brace / 35% crossing, single effective Water Jet");
    }
}
