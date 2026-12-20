package origins.partybond.root;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.BeldumPolarity.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class BeldumPolarityTest {
    static final UUID OWNER=new UUID(34,1),PET_ID=new UUID(34,2),OTHER=new UUID(34,3);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),RAY=new Object();
    static final V EYE=new V(0,65,0),POINT=new V(0,65,8);
    static Mage m(int tick,PlayerClass role,Object life){
        return new Mage(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:beldum",true,true,true,true),role,Affinity.STEEL,PET_ID,BOND,life,REV,ROOM,EYE);
    }
    static Rival t(int n,double x,double z,boolean hostile,boolean visible){
        return new Rival(new UUID(340,n),new Object(),ROOM,new V(x,65,z),true,hostile,visible,true);
    }
    static class Fixture implements Host {
        Wave a,b;int reads,calls;Set<UUID> hits=Set.of();boolean unknown;Plan last;
        void set(int tick,Rival r,V p,List<Rival> list){a=new Wave(m(tick,PlayerClass.MAGE,LIFE),p,r,RAY,true,true,list);b=a;reads=0;}
        public Wave current(UUID own,int tick,Step step,Skill skill){eq(OWNER,own);return reads++==0?a:b;}
        public Settlement settleOnce(Wave exact,Plan plan){
            if(exact!=b||!OWNER.equals(plan.owner()))throw new AssertionError();
            calls++;last=plan;if(unknown)throw new IllegalStateException();
            return new Settlement(true,hits);
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void status(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception {
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var path=Path.of(args[1]);var h=new Fixture();
        status(State.OFF,BeldumPolarity.candidateOnly(false,null,null,null,null,null).action(0,0,Step.AIM,Skill.POSITIVE));
        try{BeldumPolarity.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var x=BeldumPolarity.candidateOnly(true,roots,SERVER,OWNER,h,path);
        var one=t(1,0,8,true,true);var two=t(2,1,8,true,true);var pvp=t(3,0,8,false,true);
        var far=t(4,3.501,8,true,true);var edge=t(5,3.5,8,true,true);var behind=t(6,0,8,true,false);
        h.set(0,one,null,List.of());h.a=new Wave(m(0,PlayerClass.HUNTER,LIFE),null,one,RAY,true,true,List.of());
        status(State.STALE,x.action(0,0,Step.AIM,Skill.POSITIVE));
        h.set(1,pvp,null,List.of());status(State.STALE,x.action(1,1,Step.AIM,Skill.POSITIVE));
        h.set(2,t(8,0,12.001,true,true),null,List.of());status(State.STALE,x.action(2,2,Step.AIM,Skill.POSITIVE));
        h.set(3,one,null,List.of());status(State.WINDUP,x.action(3,3,Step.AIM,Skill.POSITIVE));
        h.set(7,one,null,List.of());status(State.NOT_READY,x.action(4,7,Step.FINISH,Skill.POSITIVE));
        h.set(8,one,null,List.of());h.hits=Set.of(one.id());eq(new Result(State.SETTLED,1,1,0),x.action(5,8,Step.FINISH,Skill.POSITIVE));
        h.set(9,one,null,List.of());status(State.WINDUP,x.action(6,9,Step.AIM,Skill.NEGATIVE));
        h.set(14,one,null,List.of());eq(new Result(State.SETTLED,1,1,0),x.action(7,14,Step.FINISH,Skill.NEGATIVE));
        var all=new ArrayList<Rival>();for(int i=10;i<50;i++)all.add(t(i,.2,8,true,true));
        all.addAll(List.of(one,one,two,pvp,far,edge,behind));
        var reverse=new ArrayList<>(all);Collections.reverse(reverse);
        h.set(15,null,POINT,all);status(State.WINDUP,x.action(8,15,Step.AIM,Skill.BREAK));
        h.set(26,null,POINT,all);h.b=new Wave(m(26,PlayerClass.MAGE,LIFE),POINT,null,RAY,true,true,reverse);h.hits=Set.of(one.id(),edge.id());
        eq(new Result(State.SETTLED,0,2,1),x.action(9,26,Step.FINISH,Skill.BREAK));
        eq(43,h.last.eligible().size());eq(Skill.NEGATIVE,h.last.eligible().getFirst().ownPolarity());
        eq(null==h.last.eligible().get(1).ownPolarity(),true);
        status(State.REPLAY,x.action(9,26,Step.FINISH,Skill.BREAK));
        h.set(107,two,null,List.of());status(State.NOT_READY,x.action(10,107,Step.AIM,Skill.POSITIVE));
        h.set(108,two,null,List.of());status(State.WINDUP,x.action(11,108,Step.AIM,Skill.POSITIVE));
        h.hits=Set.of();h.set(113,two,null,List.of());eq(new Result(State.SETTLED,0,0,0),x.action(12,113,Step.FINISH,Skill.POSITIVE));
        h.set(114,two,null,List.of());status(State.WINDUP,x.action(13,114,Step.AIM,Skill.NEGATIVE));
        h.hits=Set.of(two.id());h.set(119,two,null,List.of());eq(new Result(State.SETTLED,1,1,0),x.action(14,119,Step.FINISH,Skill.NEGATIVE));
        h.set(326,null,POINT,all);status(State.WINDUP,x.action(15,326,Step.AIM,Skill.BREAK));
        h.hits=Set.of(OTHER);h.set(337,null,POINT,all);status(State.UNKNOWN,x.action(16,337,Step.FINISH,Skill.BREAK));
        status(State.OFF,x.action(17,338,Step.FINISH,Skill.BREAK));
        System.out.println("PASS F034 exact owned polarity replacement and bounded deterministic Field Break");
    }
}
