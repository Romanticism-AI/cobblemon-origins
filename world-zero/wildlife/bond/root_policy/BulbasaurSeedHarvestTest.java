package origins.partybond.root;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.BulbasaurSeedHarvest.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class BulbasaurSeedHarvestTest {
    static final UUID OWNER=new UUID(36,1),PET_ID=new UUID(36,2);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),RAY=new Object();
    static final V EYE=new V(0,65,0),POINT=new V(0,65,10);
    static Mage m(int tick,PlayerClass role){
        var read=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,"cobblemon:bulbasaur",
            true,true,true,true);
        return new Mage(read,role,Affinity.GRASS,PET_ID,BOND,LIFE,REV,ROOM,EYE);
    }
    static Rival t(int id,double x,double z,boolean visible,boolean pve){
        return new Rival(new UUID(360,id),new Object(),ROOM,new V(x,65,z),true,pve,visible,true);
    }
    static class Fixture implements Host {
        Wave a,b;int reads,calls;Plan last;Set<UUID> hits=Set.of();boolean force;
        void set(int tick,Rival r,V point,List<Rival> group){
            a=new Wave(m(tick,PlayerClass.MAGE),point,r,RAY,true,true,group);b=a;reads=0;
        }
        public Wave current(UUID owner,int tick,Step phase,Skill skill){eq(OWNER,owner);return reads++==0?a:b;}
        public Settlement settleOnce(Wave exact,Plan p){
            if(exact!=b||!OWNER.equals(p.owner()))throw new AssertionError();
            calls++;last=p;
            long real=p.eligible().stream().filter(c->c.ownSeed()&&hits.contains(c.rival().id())).count();
            return new Settlement(true,hits,force||(p.overgrowAvailable()&&real>=2));
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var path=Path.of(args[1]);var h=new Fixture();
        state(State.OFF,BulbasaurSeedHarvest.candidateOnly(false,null,null,null,null,null).action(0,0,Step.AIM,Skill.HARVEST));
        try{BulbasaurSeedHarvest.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var x=BulbasaurSeedHarvest.candidateOnly(true,roots,SERVER,OWNER,h,path);
        var one=t(1,0,12,true,true);var two=t(2,0,11,true,true);var plain=t(3,0,10,true,true);
        var pvp=t(4,0,10,true,false);var hidden=t(5,0,10,false,true);var outside=t(6,3.501,10,true,true);
        var edge=t(7,3.5,10,true,true);
        h.set(0,one,null,List.of());h.a=new Wave(m(0,PlayerClass.PRIEST),null,one,RAY,true,true,List.of());
        state(State.STALE,x.action(0,0,Step.AIM,Skill.SEED_SHOT));
        h.set(1,pvp,null,List.of());state(State.STALE,x.action(1,1,Step.AIM,Skill.SEED_SHOT));
        h.set(2,one,null,List.of());state(State.WINDUP,x.action(2,2,Step.AIM,Skill.SEED_SHOT));
        h.set(7,one,null,List.of());h.hits=Set.of(one.id());eq(new Result(State.SETTLED,1,1,0,false),x.action(3,7,Step.FINISH,Skill.SEED_SHOT));
        h.set(107,two,null,List.of());state(State.WINDUP,x.action(4,107,Step.AIM,Skill.SEED_SHOT));
        h.set(112,two,null,List.of());h.hits=Set.of(two.id());eq(new Result(State.SETTLED,2,1,0,false),x.action(5,112,Step.FINISH,Skill.SEED_SHOT));
        var group=new ArrayList<Rival>();for(int i=10;i<50;i++)group.add(t(i,.1,10,true,true));
        group.addAll(List.of(one,two,one,plain,pvp,hidden,outside,edge));
        var reverse=new ArrayList<>(group);Collections.reverse(reverse);
        h.set(113,null,POINT,group);state(State.WINDUP,x.action(6,113,Step.AIM,Skill.HARVEST));
        h.set(124,null,POINT,group);h.b=new Wave(m(124,PlayerClass.MAGE),POINT,null,RAY,true,true,reverse);
        h.hits=Set.of(one.id(),plain.id(),edge.id());
        eq(new Result(State.SETTLED,1,3,1,false),x.action(7,124,Step.FINISH,Skill.HARVEST));
        eq(44,h.last.eligible().size());
        state(State.REPLAY,x.action(7,124,Step.FINISH,Skill.HARVEST));
        h.set(212,one,null,List.of());state(State.WINDUP,x.action(8,212,Step.AIM,Skill.SEED_SHOT));
        h.set(217,one,null,List.of());h.hits=Set.of(one.id());
        eq(new Result(State.SETTLED,2,1,0,false),x.action(9,217,Step.FINISH,Skill.SEED_SHOT));
        h.set(317,one,null,List.of());state(State.WINDUP,x.action(10,317,Step.AIM,Skill.SEED_SHOT));
        h.set(322,one,null,List.of());h.hits=Set.of(one.id());
        eq(new Result(State.SETTLED,1,1,0,false),x.action(11,322,Step.FINISH,Skill.SEED_SHOT)); // older second expired, reapply renews
        h.set(422,two,null,List.of());state(State.WINDUP,x.action(12,422,Step.AIM,Skill.SEED_SHOT));
        h.set(427,two,null,List.of());h.hits=Set.of(two.id());
        eq(new Result(State.SETTLED,2,1,0,false),x.action(13,427,Step.FINISH,Skill.SEED_SHOT));
        h.set(428,null,POINT,group);state(State.WINDUP,x.action(14,428,Step.AIM,Skill.HARVEST));
        h.set(439,null,POINT,group);h.hits=Set.of(two.id(),one.id());
        eq(new Result(State.SETTLED,0,2,2,true),x.action(15,439,Step.FINISH,Skill.HARVEST));
        h.set(739,null,POINT,group);state(State.WINDUP,x.action(16,739,Step.AIM,Skill.HARVEST));
        h.set(750,null,POINT,group);h.hits=Set.of(plain.id());h.force=true;
        state(State.UNKNOWN,x.action(17,750,Step.FINISH,Skill.HARVEST));state(State.OFF,x.action(18,751,Step.AIM,Skill.HARVEST));
        System.out.println("PASS F036 exact owner Seeds, bounded Harvest and actual double consumption for Overgrow");
    }
}
