package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.GeodudeSturdy.*;

public final class GeodudeSturdyTest {
    static final UUID OWNER=new UUID(1,1),PET_ID=new UUID(1,2),FOE_ID=new UUID(1,3),FOREIGN=new UUID(1,4);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROLE=new Object(),REV=new Object(),BOND=new Object(),FOE=new Object(),EVAL=new Object();
    static final Encounter ONE=new Encounter(new UUID(10,1),new Object()),TWO=new Encounter(new UUID(10,2),new Object()),
        THREE=new Encounter(new UUID(10,3),new Object());
    static Hit hit(int n,int tick,Encounter who,Damage d){return new Hit(new UUID(100,n),new Object(),FOE_ID,FOE,ACTOR,who,tick,d,true,true);}
    static Prediction prediction(Hit h,float hp,float loss,boolean hasTotem,boolean finalLoss){
        return new Prediction(EVAL,h.action(),ACTOR,h.tick(),hp,20f,loss,finalLoss,hasTotem,true);
    }
    static Frame f(Hit h,Object session,UUID owner,Object revision){
        var root=new Read(SERVER,WORLD,ACTOR,session,PARTY,PET,h.tick(),OWNER,OWNER,owner,PET_ID,"cobblemon:geodude",
            true,true,true,true);
        return new Frame(root,new Guardian(OWNER,session,revision,ROLE),Affinity.GROUND,PET_ID,BOND,h.encounter(),h);
    }
    static final class Authority implements Host {
        Frame a,b;Prediction p,q;int reads,predicts,calls;boolean reserved=true,unknown,refuse;Plan last;
        void set(Hit h,float hp,float loss){a=f(h,SESSION,OWNER,REV);b=a;p=prediction(h,hp,loss,false,true);q=p;reads=0;predicts=0;}
        public Frame read(UUID owner,int tick){eq(OWNER,owner);eq(a.hit().tick(),tick);return reads++==0?a:b;}
        public boolean provisionalGuardian(Guardian g){return reserved&&g.provisionalRole()==ROLE;}
        public Prediction predictFinalHealthLoss(Hit exact){if(exact!=a.hit())throw new AssertionError();return predicts++==0?p:q;}
        public Commit commitExactOnce(Frame f,Plan plan){
            if(f!=b||plan.prediction()!=q||plan.hit()!=b.hit()||plan.resultingHealth()!=ONE_HEART
               ||plan.prediction().nativeHealth()-plan.allowedHealthLoss()!=ONE_HEART)throw new AssertionError("wrong health");
            calls++;last=plan;
            if(unknown)throw new IllegalStateException("ambiguous");
            return refuse?Commit.REFUSED:Commit.APPLIED;
        }
    }
    static void eq(Object expected,Object got){if(!expected.equals(got))throw new AssertionError(expected+" != "+got);}
    public static void main(String[] args)throws Exception {
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var source=Path.of(args[1]);
        var host=new Authority();var knobs=new Rules(40);
        try{GeodudeSturdy.candidateOnly(true,roots,SERVER,OWNER,knobs,host,Path.of(args[0]));throw new AssertionError("bad pin");}
        catch(java.io.IOException expected){}
        eq(State.OFF,GeodudeSturdy.candidateOnly(false,null,null,null,null,null,null).intercept(0,0));
        var g=GeodudeSturdy.candidateOnly(true,roots,SERVER,OWNER,knobs,host,source);
        host.set(hit(1,0,ONE,Damage.ORDINARY_CONTROLLED_PVE),14f,100f);host.reserved=false;
        eq(State.INVALID,g.intercept(0,0));host.reserved=true;
        host.set(hit(2,1,ONE,Damage.UNAVOIDABLE),14f,90f);eq(State.NO_EFFECT,g.intercept(1,1));eq(0,host.predicts);
        host.set(hit(3,2,ONE,Damage.SCRIPTED),14f,90f);eq(State.NO_EFFECT,g.intercept(2,2));
        host.set(hit(4,3,ONE,Damage.PLAYER),14f,90f);eq(State.NO_EFFECT,g.intercept(3,3));
        host.set(hit(5,4,ONE,Damage.ORDINARY_CONTROLLED_PVE),14f,13.999f);
        eq(State.NO_EFFECT,g.intercept(4,4));eq(0,host.calls);
        host.set(hit(6,5,ONE,Damage.ORDINARY_CONTROLLED_PVE),1.75f,90f);eq(State.NO_EFFECT,g.intercept(5,5));
        var h=hit(7,6,ONE,Damage.ORDINARY_CONTROLLED_PVE);host.set(h,14f,100f);
        host.p=prediction(h,14f,100f,true,true);host.q=host.p;
        eq(State.NO_EFFECT,g.intercept(6,6));eq(0,host.calls);
        h=hit(8,7,ONE,Damage.ORDINARY_CONTROLLED_PVE);host.set(h,14f,14f);
        host.p=prediction(h,14f,14f,false,false);host.q=host.p;
        eq(State.STALE,g.intercept(7,7));eq(0,host.calls);
        h=hit(9,8,ONE,Damage.ORDINARY_CONTROLLED_PVE);host.set(h,14f,14f);
        host.q=prediction(h,13f,14f,false,true);
        eq(State.STALE,g.intercept(8,8));host.set(h,14f,100f);eq(State.REPLAY,g.intercept(9,8));
        h=hit(10,9,ONE,Damage.ORDINARY_CONTROLLED_PVE);host.set(h,14f,14f);
        host.b=f(h,SESSION,FOREIGN,REV);
        eq(State.STALE,g.intercept(10,9));
        h=hit(11,10,ONE,Damage.ORDINARY_CONTROLLED_PVE);host.set(h,14f,14f);
        eq(State.SAVED,g.intercept(11,10));eq(12f,host.last.allowedHealthLoss());eq(2f,host.last.resultingHealth());
        host.set(h,14f,14f);eq(State.REPLAY,g.intercept(12,10));
        host.set(hit(12,11,TWO,Damage.ORDINARY_CONTROLLED_PVE),14f,50f);eq(State.COOLDOWN,g.intercept(13,11));
        h=hit(13,50,new Encounter(ONE.id(),new Object()),Damage.ORDINARY_CONTROLLED_PVE);host.set(h,14f,30f);
        host.a=f(h,new Object(),OWNER,new Object());host.b=host.a;
        eq(State.SPENT,g.intercept(14,50));eq(1,host.calls);
        host.set(hit(14,50,TWO,Damage.ORDINARY_CONTROLLED_PVE),2f,50f);
        eq(State.SAVED,g.intercept(15,50));eq(0f,host.last.allowedHealthLoss());eq(2,host.calls);
        host.set(hit(15,90,THREE,Damage.ORDINARY_CONTROLLED_PVE),20f,90f);host.unknown=true;
        eq(State.UNKNOWN,g.intercept(16,90));eq(State.OFF,g.intercept(17,91));eq(3,host.calls);
        System.out.println("PASS F001 exact lethal native health prediction and scoped one-heart save");
    }
}
