package origins.partybond.root;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.DreepyDriftline.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class DreepyDriftlineTest {
    static final UUID OWNER=new UUID(40,1),PET_ID=new UUID(40,2),ITEM=new UUID(40,3),GEN=new UUID(40,4),OTHER=new UUID(40,5);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE_OBJ=new Object(),REV=new Object(),BOND=new Object(),RAY=new Object(),STACK=new Object();
    static final V EYE=new V(0,65,0);
    static final Bow REAL=new Bow(BOW,ITEM,GEN,OWNER,STACK,true);
    static Hunter h(int tick,Bow b,PlayerClass role){
        return new Hunter(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:dreepy",true,true,true,true),role,Affinity.GHOST,PET_ID,BOND,LIFE_OBJ,REV,ROOM,EYE,0,1,true,true,b);
    }
    static Contact t(int n,double x,double z,boolean visible,boolean pve){
        return new Contact(new UUID(400,n),new Object(),ROOM,new V(x,65,z),true,pve,visible,true);
    }
    static class Fixture implements Host {
        Frame a,b;List<Contact> out,in;Set<UUID> hits=Set.of();boolean blocked,ambiguous;int reads,checks,calls;Plan latest;
        void set(int tick,Bow bow,Choice c,Contact first,List<Contact> a,List<Contact> b){
            var h=h(tick,bow,PlayerClass.HUNTER);this.a=new Frame(h,c,first);this.b=this.a;out=a;in=b;reads=checks=0;
        }
        public Frame current(UUID owner,int tick,Phase phase,Skill s){eq(OWNER,owner);return reads++==0?a:b;}
        public Survey inspect(Frame f,Lane l,int tick){return new Survey(RAY,WORLD,ROOM,l,tick,true,!blocked,true,checks++==0?out:in);}
        public Settlement attackOnce(Frame f,Plan p){
            if(f!=b||!OWNER.equals(p.owner()))throw new AssertionError();
            latest=p;calls++;if(ambiguous)throw new IllegalStateException();
            return new Settlement(true,hits);
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    static void near(double x,double y){if(Math.abs(x-y)>1e-8)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var path=Path.of(args[1]);var f=new Fixture();
        state(State.OFF,DreepyDriftline.candidateOnly(false,null,null,null,null,null).shoot(0,0,Phase.AIM,Skill.DRIFTLINE));
        try{DreepyDriftline.candidateOnly(true,roots,SERVER,OWNER,f,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var d=DreepyDriftline.candidateOnly(true,roots,SERVER,OWNER,f,path);
        var hit=t(1,0,11.99,true,true);var miss=t(2,.5,6,true,true);var returnOnly=t(3,.625,6,true,true);
        var outside=t(4,.626,6,true,true);var pvp=t(5,0,6,true,false);var hidden=t(6,0,6,false,true);
        var list=new ArrayList<Contact>();for(int i=10;i<41;i++)list.add(t(i,.2,3,true,true));
        list.addAll(List.of(hit,miss,returnOnly,outside,pvp,hidden,hit));
        var reverse=new ArrayList<>(list);Collections.reverse(reverse);
        f.set(0,null,Choice.RIGHT,null,list,reverse);state(State.STALE,d.shoot(0,0,Phase.AIM,Skill.DRIFTLINE));
        f.set(1,new Bow(BOW,ITEM,GEN,OTHER,STACK,true),Choice.RIGHT,null,list,reverse);
        state(State.STALE,d.shoot(1,1,Phase.AIM,Skill.DRIFTLINE));
        f.set(2,null,Choice.STRAIGHT,null,list,reverse);state(State.WINDUP,d.shoot(2,2,Phase.AIM,Skill.DRIFTLINE));
        f.set(8,null,Choice.STRAIGHT,null,list,reverse);state(State.NOT_READY,d.shoot(3,8,Phase.FIRE,Skill.DRIFTLINE));
        f.set(9,null,Choice.STRAIGHT,null,list,reverse);f.hits=Set.of(hit.id());
        var mark=d.shoot(4,9,Phase.FIRE,Skill.DRIFTLINE);
        eq(new Result(State.MARKED,33,1,new Guide(2,new V(0,65,12),69,Set.of(hit.id()))),mark);
        f.set(10,null,Choice.STRAIGHT,null,list,reverse);state(State.WINDUP,d.shoot(5,10,Phase.AIM,Skill.RETURN_LANE));
        f.set(17,null,Choice.STRAIGHT,null,list,reverse);f.hits=Set.of(miss.id(),returnOnly.id());
        eq(new Result(State.RETURNED,33,2,null),d.shoot(6,17,Phase.FIRE,Skill.RETURN_LANE));
        eq(false,f.latest.targets().contains(hit));eq(true,f.latest.targets().contains(returnOnly));
        state(State.REPLAY,d.shoot(6,17,Phase.FIRE,Skill.RETURN_LANE));
        f.set(168,REAL,Choice.RIGHT,null,List.of(),List.of());state(State.NOT_READY,d.shoot(7,168,Phase.AIM,Skill.DRIFTLINE));
        f.set(169,REAL,Choice.RIGHT,null,List.of(),List.of());state(State.WINDUP,d.shoot(8,169,Phase.AIM,Skill.DRIFTLINE));
        f.set(176,new Bow(BOW,ITEM,OTHER,OWNER,STACK,true),Choice.RIGHT,null,List.of(),List.of());
        state(State.STALE,d.shoot(9,176,Phase.FIRE,Skill.DRIFTLINE));
        f.set(177,REAL,Choice.RIGHT,null,List.of(),List.of());state(State.WINDUP,d.shoot(10,177,Phase.AIM,Skill.DRIFTLINE));
        f.set(184,REAL,Choice.RIGHT,null,List.of(),List.of());f.hits=Set.of();
        var canted=d.shoot(11,184,Phase.FIRE,Skill.DRIFTLINE);state(State.MARKED,canted);
        near(11,Math.sqrt(canted.guide().ending().distance2(EYE)));near(11*Math.sin(Math.toRadians(12)),canted.guide().ending().x());
        var choice=t(51,0,8,true,true);var intervening=t(52,0,6,true,true);
        f.set(244,null,Choice.STRAIGHT,choice,List.of(choice,intervening),List.of(choice,intervening));
        state(State.STALE,d.shoot(12,244,Phase.AIM,Skill.RETURN_LANE));
        f.set(245,null,Choice.STRAIGHT,choice,List.of(choice),List.of(choice));state(State.WINDUP,d.shoot(13,245,Phase.AIM,Skill.RETURN_LANE));
        f.set(252,null,Choice.STRAIGHT,choice,List.of(choice),List.of(choice));f.hits=Set.of(choice.id());
        eq(new Result(State.FALLBACK,1,1,null),d.shoot(14,252,Phase.FIRE,Skill.RETURN_LANE));
        f.set(345,null,Choice.STRAIGHT,null,List.of(),List.of());state(State.WINDUP,d.shoot(15,345,Phase.AIM,Skill.DRIFTLINE));
        f.set(352,null,Choice.STRAIGHT,null,List.of(),List.of());f.hits=Set.of();f.ambiguous=true;
        state(State.UNKNOWN,d.shoot(16,352,Phase.FIRE,Skill.DRIFTLINE));
        state(State.OFF,d.shoot(17,353,Phase.AIM,Skill.DRIFTLINE));eq(5,f.calls);
        System.out.println("PASS F040 exact Drake guide mask, independent outbound/return, and authored reed-bow yaw");
    }
}
