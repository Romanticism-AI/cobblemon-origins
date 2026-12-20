package origins.partybond.root;

import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.FrillishHex.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;

public final class FrillishHexTest {
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROLE=new Object(),REV=new Object(),ROOM=new Object(),BOND=new Object(),FOE=new Object(),EVAL=new Object();
    static final UUID OWNER=new UUID(12,1),OTHER=new UUID(12,2),PET_ID=new UUID(12,3),FOE_ID=new UUID(12,4),
        STATUS_ID=new UUID(12,5);
    static final V EYE=new V(0,65,0),CONTACT=new V(0,65,4);
    static final Body BOX=new Body(new V(-.3,64,3.7),new V(.3,66,4.3));
    static Impact hit(int id,int tick){return new Impact(new UUID(120,id),new Object(),Action.HEX,ACTOR,FOE,FOE_ID,ROOM,tick,true,true);}
    static Poison good(Impact h){return new Poison(STATUS_ID,EVAL,h.event(),Status.ABYSSAL_STING_POISON,OWNER,BOND,FOE,FOE_ID,
        ROOM,h.tick(),Math.max(0,h.tick()-1),h.tick()+1,true);}
    static Frame frame(Impact h,UUID owner,boolean ray,Object profile,Affinity affinity){
        var root=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,h.tick(),OWNER,OWNER,owner,PET_ID,"cobblemon:frillish",true,true,true,true);
        return new Frame(root,new Guardian(OWNER,SESSION,ROLE,profile),affinity,PET_ID,BOND,ROOM,EYE,CONTACT,BOX,true,ray,h);
    }
    static final class TestAuthority implements Host {
        Impact h;Poison p,second;Frame a,b;int reads,poisonReads,calls;boolean scoped=true,uncertain;
        void set(Impact impact,Poison status){h=impact;p=status;second=status;reads=0;poisonReads=0;
            a=frame(h,OWNER,true,REV,Affinity.GHOST);b=a;}
        public Frame readImpact(UUID actor,int tick){
            eq(OWNER,actor);eq(h.tick(),tick);return reads++==0?a:b;
        }
        public boolean provisionalGuardian(Guardian g){return scoped&&g.roleGrant()==ROLE;}
        public Poison independentPoisonAtImpact(Impact i){eq(h,i);return poisonReads++==0?p:second;}
        public Commit settleOnce(Frame exact,Interaction effect){
            if(exact!=b||effect.impact()!=h||effect.qualifyingStatus()!=second||!OWNER.equals(effect.account()))
                throw new AssertionError("wrong transaction");
            calls++;
            if(uncertain)throw new IllegalStateException("ambiguous settlement");
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var catalog=Path.of(args[1]);
        var host=new TestAuthority();var knobs=new Rules(7,10);
        try{FrillishHex.candidateOnly(true,roots,SERVER,OWNER,knobs,host,Path.of(args[0]));
            throw new AssertionError("accepted bad source");}catch(java.io.IOException expected){}
        var f=FrillishHex.candidateOnly(true,roots,SERVER,OWNER,knobs,host,catalog);
        eq(Outcome.OFF,FrillishHex.candidateOnly(false,null,null,null,null,null,null).resolve(0,0));
        var h=hit(1,1);host.set(h,good(h));host.scoped=false;
        eq(Outcome.INVALID,f.resolve(0,1));host.scoped=true;
        h=hit(2,2);host.set(h,null);eq(Outcome.BASE_ONLY,f.resolve(1,2));
        host.set(h,good(h));eq(Outcome.REPLAY,f.resolve(2,2));eq(0,host.calls);
        h=hit(3,3);
        host.set(h,new Poison(STATUS_ID,EVAL,h.event(),Status.OTHER_POISON,OWNER,BOND,FOE,FOE_ID,ROOM,3,1,5,true));
        eq(Outcome.BASE_ONLY,f.resolve(3,3));
        h=hit(4,4);
        host.set(h,new Poison(STATUS_ID,EVAL,h.event(),Status.ABYSSAL_STING_POISON,OTHER,BOND,FOE,FOE_ID,ROOM,4,3,5,true));
        eq(Outcome.BASE_ONLY,f.resolve(4,4));
        h=hit(5,5);
        host.set(h,new Poison(STATUS_ID,EVAL,h.event(),Status.ABYSSAL_STING_POISON,OWNER,BOND,FOE,FOE_ID,ROOM,5,3,5,true));
        eq(Outcome.BASE_ONLY,f.resolve(5,5));
        h=hit(6,6);host.set(h,good(h));host.second=null;
        eq(Outcome.STALE,f.resolve(6,6));eq(0,host.calls);
        h=hit(7,7);host.set(h,good(h));host.b=frame(h,OWNER,false,REV,Affinity.GHOST);
        eq(Outcome.STALE,f.resolve(7,7));eq(0,host.calls);
        h=hit(8,8);host.set(h,good(h));host.a=frame(h,OTHER,true,REV,Affinity.GHOST);
        eq(Outcome.INVALID,f.resolve(8,8));eq(0,host.calls);
        h=hit(9,9);host.set(h,good(h));host.b=frame(h,OWNER,true,new Object(),Affinity.GHOST);
        eq(Outcome.STALE,f.resolve(9,9));eq(0,host.calls);
        h=hit(10,10);
        host.set(h,new Poison(STATUS_ID,h.event(),h.event(),Status.ABYSSAL_STING_POISON,OWNER,BOND,FOE,FOE_ID,ROOM,10,9,11,true));
        eq(Outcome.BASE_ONLY,f.resolve(10,10));eq(0,host.calls);
        h=hit(11,11);host.set(h,good(h));eq(Outcome.QUALIFIED,f.resolve(11,11));eq(1,host.calls);
        host.set(h,good(h));eq(Outcome.REPLAY,f.resolve(12,11));
        h=hit(12,12);host.set(h,good(h));eq(Outcome.COOLDOWN,f.resolve(13,12));eq(1,host.calls);
        h=hit(13,20);
        host.set(h,new Poison(STATUS_ID,EVAL,h.event(),Status.ABYSSAL_STING_POISON,OWNER,BOND,new Object(),FOE_ID,ROOM,20,19,21,true));
        eq(Outcome.BASE_ONLY,f.resolve(14,20));
        h=hit(14,21);host.set(h,good(h));host.uncertain=true;
        eq(Outcome.UNKNOWN,f.resolve(15,21));eq(2,host.calls);
        eq(Outcome.OFF,f.resolve(16,22));eq(2,host.calls);
        System.out.println("PASS F012 native-independent own poison/Hex ledger, scope and exactly-once");
    }
}
