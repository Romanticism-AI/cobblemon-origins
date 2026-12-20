package origins.partybond.root;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.ChinglingHelpingHand.*;
import static origins.partybond.root.PidgeyKeenEye.V;

public final class ChinglingHelpingHandTest {
    static final UUID PRIEST_ID=new UUID(10,1),PET_ID=new UUID(10,2),FOE_ID=new UUID(10,3);
    static final Object SERVER=new Object(),WORLD=new Object(),PRIEST=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),BOND=new Object(),REV=new Object(),FOE=new Object();
    static final V EYE=new V(0,65,0);
    static Caster c(int tick,PlayerClass role,Object session){
        return new Caster(new Read(SERVER,WORLD,PRIEST,session,PARTY,PET,tick,PRIEST_ID,PRIEST_ID,PRIEST_ID,PET_ID,
            "cobblemon:chingling",true,true,true,true),role,Affinity.PSYCHIC,PET_ID,BOND,PARTY,ROOM,REV,EYE,true);
    }
    static Ally ally(int n,double d,boolean visible,boolean consent){
        return new Ally(new UUID(100,n),new Object(),new Object(),PARTY,ROOM,new Object(),new V(0,65,d),true,true,
            consent,true,visible);
    }
    static Attack strike(Ally a,int tick,int id,boolean pve){
        return new Attack(new UUID(101,id),new Object(),a.account(),a.actor(),FOE,FOE_ID,ROOM,tick,true,pve,true,true);
    }
    static final class Reader implements Host {
        Pulse a,b;Use x,y;int reads,settlements;boolean uncertain;
        void roster(int tick,List<Ally> first,List<Ally> second){
            var c=c(tick,PlayerClass.PRIEST,SESSION);
            a=new Pulse(c,true,first);b=new Pulse(c,true,second);reads=0;
        }
        void use(int tick,Ally ally,Attack hit){x=new Use(c(tick,PlayerClass.PRIEST,SESSION),ally,hit);y=x;reads=0;}
        public Pulse readPulse(UUID owner,int tick){eq(PRIEST_ID,owner);return reads++==0?a:b;}
        public Use readUse(UUID owner,int tick){eq(PRIEST_ID,owner);return reads++==0?x:y;}
        public Commit settleGroupOffenseOnce(Use u){
            if(u!=y||!u.attack().controlledPveHostile())throw new AssertionError("untrusted output");
            settlements++;
            if(uncertain)throw new IllegalStateException("uncertain");
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State s,Result r){eq(s,r.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var catalog=Path.of(args[1]);
        var host=new Reader();var knobs=new Rules(8,20,30);
        try{ChinglingHelpingHand.candidateOnly(true,roots,SERVER,PRIEST_ID,knobs,host,Path.of(args[0]));
            throw new AssertionError("wrong catalog");}catch(java.io.IOException expected){}
        var policy=ChinglingHelpingHand.candidateOnly(true,roots,SERVER,PRIEST_ID,knobs,host,catalog);
        state(State.OFF,ChinglingHelpingHand.candidateOnly(false,null,null,null,null,null,null).cast(0,0));
        var group=new ArrayList<Ally>();for(int i=1;i<=40;i++)group.add(ally(i,8,true,true));
        var covered=ally(90,7,false,true);var refusal=ally(91,7,true,false);var far=ally(92,8.001,true,true);
        group.add(covered);group.add(refusal);group.add(far);group.add(group.get(0));
        var shuffled=new ArrayList<>(group);Collections.reverse(shuffled);
        host.roster(0,group,shuffled);host.b=new Pulse(c(0,PlayerClass.MAGE,SESSION),true,shuffled);
        state(State.STALE,policy.cast(0,0));eq(0,host.settlements);
        host.roster(1,group,shuffled);host.b=new Pulse(c(1,PlayerClass.PRIEST,SESSION),false,shuffled);
        state(State.STALE,policy.cast(1,1));
        host.roster(2,group,shuffled);
        eq(new Result(State.ARMED,40,22),policy.cast(2,2));eq(0,host.settlements);
        host.use(3,covered,strike(covered,3,1,true));state(State.NO_GRANT,policy.apply(3,3));
        host.use(4,refusal,strike(refusal,4,2,true));state(State.NO_GRANT,policy.apply(4,4));
        host.use(5,far,strike(far,5,3,true));state(State.NO_GRANT,policy.apply(5,5));
        var one=group.get(0);
        host.use(6,one,strike(one,6,4,false));state(State.INVALID,policy.apply(6,6));eq(0,host.settlements);
        host.use(7,one,strike(one,7,5,true));
        eq(new Result(State.APPLIED,39,22),policy.apply(7,7));
        host.use(8,one,strike(one,8,6,true));state(State.NO_GRANT,policy.apply(8,8));
        var two=group.get(1);
        var stop=new Ally(two.account(),two.actor(),two.session(),two.group(),two.room(),new Object(),two.aim(),true,true,false,true,true);
        host.use(9,stop,strike(stop,9,7,true));state(State.STALE,policy.apply(9,9));
        host.use(10,two,strike(two,10,8,true));state(State.NO_GRANT,policy.apply(10,10));
        var three=group.get(2);
        host.roster(11,group,shuffled);state(State.COOLDOWN,policy.cast(11,11));
        host.use(21,three,strike(three,21,9,true));state(State.APPLIED,policy.apply(12,21));eq(2,host.settlements);
        var four=group.get(3);
        host.use(22,four,strike(four,22,10,true));state(State.NO_GRANT,policy.apply(13,22));
        host.roster(32,List.of(one),List.of(one));state(State.ARMED,policy.cast(14,32));
        host.use(33,one,strike(one,33,5,true));state(State.REPLAY,policy.apply(15,33));eq(2,host.settlements);
        host.use(34,one,strike(one,34,11,true));host.uncertain=true;state(State.UNKNOWN,policy.apply(16,34));
        state(State.OFF,policy.apply(17,35));eq(3,host.settlements);
        var other=ChinglingHelpingHand.candidateOnly(true,roots,SERVER,PRIEST_ID,knobs,host,catalog);
        host.roster(0,List.of(one),List.of(one));state(State.ARMED,other.cast(0,0));
        host.use(1,one,strike(one,1,12,true));host.y=new Use(c(1,PlayerClass.PRIEST,new Object()),one,host.x.attack());
        state(State.STALE,other.apply(1,1));
        host.use(2,one,strike(one,2,13,true));state(State.NO_GRANT,other.apply(2,2));
        System.out.println("PASS F010 Helping Hand group offense, consent, scope and exact action fence");
    }
}
