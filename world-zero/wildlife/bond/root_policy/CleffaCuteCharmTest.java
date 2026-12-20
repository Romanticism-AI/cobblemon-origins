package origins.partybond.root;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.CleffaCuteCharm.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;

public final class CleffaCuteCharmTest {
    static final UUID OWNER=new UUID(11,1),PET_ID=new UUID(11,2),OTHER=new UUID(11,3);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),BOND=new Object(),REV=new Object(),ROLE=new Object(),EVALUATOR=new Object();
    static Caster caster(int tick,Object session){
        var root=new Read(SERVER,WORLD,ACTOR,session,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,"cobblemon:cleffa",true,true,true,true);
        return new Caster(root,new Guardian(OWNER,session,REV,ROLE),Affinity.FAIRY,PET_ID,BOND,ROOM,new V(0,65,0),true);
    }
    static Foe foe(int id,Kind k,double y,double z,boolean ray){
        return new Foe(new UUID(111,id),new Object(),ROOM,k,new V(0,y,z),
            new Body(new V(-.2,y-.2,z-.2),new V(.2,y+.2,z+.2)),true,true,ray);
    }
    static Hit hit(int id,int tick,Foe from,UUID to,Object who,boolean ordinary){
        return new Hit(new UUID(112,id),new Object(),from.id(),from.nativeEntity(),to,who,ROOM,tick,true,ordinary);
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    static final class Authority implements Host {
        List<Foe> a,b;Defense d,e;UUID immune,wrong;boolean guardian=true,uncertain,changed;
        int reads,checks,paid;
        void setup(List<Foe> first,List<Foe> last){a=first;b=last;reads=0;checks=0;}
        void defend(Foe f,Hit h){reads=0;checks=0;d=new Defense(caster(h.tick(),SESSION),f,h);e=d;}
        public Pulse pulse(UUID owner,int tick){eq(OWNER,owner);return new Pulse(caster(tick,SESSION),true,reads++==0?a:b);}
        public Defense defense(UUID owner,int tick){eq(OWNER,owner);return reads++==0?d:e;}
        public boolean provisionalGuardian(Guardian g){return guardian&&g.roleGrant()==ROLE;}
        public Eligibility charmEligibility(Foe f,int tick){
            return new Eligibility(f.id(),f.id().equals(wrong)?new Object():f.nativeEntity(),
                changed&&checks++!=0?new Object():EVALUATOR,ROOM,tick,!f.id().equals(immune));
        }
        public Commit applyPersonalMitigationOnce(Defense exact){
            if(exact!=e||exact.hit().victim()!=ACTOR)throw new AssertionError("other recipient");
            paid++;
            if(uncertain)throw new IllegalStateException("ambiguous mitigation");
            return Commit.APPLIED;
        }
    }
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var src=Path.of(args[1]);
        var host=new Authority();var cfg=new Rules(6,2,20,30);
        state(State.OFF,CleffaCuteCharm.candidateOnly(false,null,null,null,null,null,null).cast(0,0));
        try{CleffaCuteCharm.candidateOnly(true,roots,SERVER,OWNER,cfg,host,Path.of(args[0]));throw new AssertionError("wrong pin");}
        catch(java.io.IOException expected){}
        var c=CleffaCuteCharm.candidateOnly(true,roots,SERVER,OWNER,cfg,host,src);
        var all=new ArrayList<Foe>();for(int n=1;n<=60;n++)all.add(foe(n,Kind.CONTROLLED_NORMAL,65,6,true));
        var one=all.get(0);var two=all.get(1);
        var boss=foe(90,Kind.BOSS,65,1,true);var player=foe(91,Kind.PLAYER,65,1,true);
        var ally=foe(92,Kind.ALLY,65,1,true);var blocked=foe(93,Kind.CONTROLLED_NORMAL,65,1,false);
        var high=foe(94,Kind.CONTROLLED_NORMAL,67.01,1,true);var far=foe(95,Kind.CONTROLLED_NORMAL,65,6.01,true);
        var immune=foe(96,Kind.CONTROLLED_NORMAL,65,1,true);host.immune=immune.id();
        var replaced=foe(97,Kind.CONTROLLED_NORMAL,65,1,true);host.wrong=replaced.id();
        all.addAll(List.of(one,boss,player,ally,blocked,high,far,immune,replaced));
        var reversed=new ArrayList<>(all);Collections.reverse(reversed);
        host.setup(all,reversed);host.guardian=false;
        state(State.STALE,c.cast(0,0));host.guardian=true;
        host.setup(all,reversed);eq(new Result(State.ARMED,60,21),c.cast(1,1));eq(0,host.paid);
        var serial=2;
        for(var f:List.of(boss,player,ally,blocked,high,far,immune,replaced)){
            host.defend(f,hit(serial,2,f,OWNER,ACTOR,true));
            state(State.NO_EFFECT,c.mitigate(serial++,2));
        }
        host.defend(one,hit(20,3,one,OTHER,new Object(),true));state(State.NO_EFFECT,c.mitigate(serial++,3));
        host.defend(one,hit(21,4,one,OWNER,ACTOR,false));state(State.NO_EFFECT,c.mitigate(serial++,4));
        var h=hit(22,5,one,OWNER,ACTOR,true);host.defend(one,h);host.changed=true;
        state(State.STALE,c.mitigate(serial++,5));host.changed=false;
        host.defend(one,h);state(State.REPLAY,c.mitigate(serial++,5));
        host.defend(one,hit(23,6,one,OWNER,ACTOR,true));state(State.SETTLED,c.mitigate(serial++,6));
        host.defend(two,hit(24,7,two,OWNER,ACTOR,true));state(State.SETTLED,c.mitigate(serial++,7));eq(2,host.paid);
        host.setup(all,reversed);state(State.COOLDOWN,c.cast(serial++,8));
        host.defend(one,hit(25,21,one,OWNER,ACTOR,true));state(State.NO_EFFECT,c.mitigate(serial++,21));
        host.setup(List.of(one),List.of(one));state(State.ARMED,c.cast(serial++,31));
        host.defend(one,hit(26,32,one,OWNER,ACTOR,true));host.uncertain=true;
        state(State.UNKNOWN,c.mitigate(serial++,32));state(State.OFF,c.mitigate(serial,33));eq(3,host.paid);
        var r=CleffaCuteCharm.candidateOnly(true,roots,SERVER,OWNER,cfg,host,src);
        host.setup(List.of(one),List.of(one));state(State.ARMED,r.cast(0,0));
        var a=hit(30,1,one,OWNER,ACTOR,true);host.defend(one,a);host.e=new Defense(caster(1,new Object()),one,a);
        state(State.STALE,r.mitigate(1,1));host.defend(one,hit(31,2,one,OWNER,ACTOR,true));
        state(State.NO_EFFECT,r.mitigate(2,2));eq(3,host.paid);
        System.out.println("PASS F011 personal radial Cute Charm private eligibility and exact hit fence");
    }
}
