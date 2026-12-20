package origins.partybond.root;

import java.nio.file.Path;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import origins.partybond.root.RootBondPolicy.PlayerClass;
import origins.partybond.root.RootBondPolicy.Read;
import static origins.partybond.root.SpiritProjection.*;

final class SpiritProjectionTest {
    private static final Object SERVER=new Object(), WORLD=new Object(), INSTANCE=new Object(), OWNER=new Object(),
        SESSION=new Object(), TARGET=new Object(), PARTY=new Object(), MON=new Object(), BOND=new Object();
    private static final Scope SCOPE=new Scope(SERVER,WORLD,INSTANCE,OWNER,SESSION,TARGET);
    private static final UUID ACCOUNT=new UUID(1,1), SELECTED=new UUID(2,2);
    private static final int TICK=42;
    private static final Binding VALID_BINDING=new Binding(BOND,MON,SELECTED,Element.ROCK,1,true);
    private static Read root(String species,UUID owner,boolean standard,boolean first) {
        return new Read(SERVER,WORLD,OWNER,SESSION,PARTY,MON,TICK,ACCOUNT,ACCOUNT,owner,SELECTED,
            species,true,standard,first,true);
    }
    private static final Read VALID_ROOT=root("cobblemon:geodude",ACCOUNT,true,true);
    private static Action attack(Object id,long n,int amount) {
        return new Action(id,n,Origin.DIRECT_CLASS_HIT,TargetKind.CONTROLLED_PVE,true,amount);
    }
    private static Readout observe(Action action) {
        return new Readout(SCOPE,TICK,true,PlayerClass.WARRIOR,VALID_ROOT,VALID_BINDING,action);
    }
    private static void need(boolean ok,String message) { if(!ok) throw new AssertionError(message); }
    private static void denied(Decision actual,Result why) {
        need(actual.result()==why && actual.split()==null,"expected "+why+"; got "+actual);
    }
    private static void projected(Decision actual,int input,int elemental) {
        need(actual.result()==Result.PROJECTED && actual.split()!=null,"expected conversion; got "+actual);
        var split=actual.split();
        need(split.physical()+split.elemental()==input && split.elemental()==elemental
            && split.element()==Element.ROCK,"lost, added or mistyped amount "+split);
    }
    static void verifyZeroConversion(RootBondPolicy roots) {
        var policy=SpiritProjection.candidateOnly(true,roots,SCOPE,2500);
        var key=new Object();
        var tiny=observe(attack(key,1,3));
        denied(policy.assess(TICK,tiny,tiny),Result.NO_CONVERSION);
        denied(policy.assess(TICK,tiny,tiny),Result.REPLAY);
        var revised=observe(attack(key,2,4));
        denied(policy.assess(TICK,revised,revised),Result.REPLAY);
        var sameSequence=observe(attack(new Object(),1,4));
        denied(policy.assess(TICK,sameSequence,sameSequence),Result.REPLAY);
        var distinct=observe(attack(new Object(),2,4));
        projected(policy.assess(TICK,distinct,distinct),4,1);
        for(int i=3;i<=MAX_ACTIONS;i++) {
            var small=observe(attack(new Object(),i,3));
            denied(policy.assess(TICK,small,small),Result.NO_CONVERSION);
        }
        var overflow=observe(attack(new Object(),MAX_ACTIONS+1,4));
        denied(policy.assess(TICK,overflow,overflow),Result.EXHAUSTED);
    }
    public static void main(String[] args) throws Exception {
        var roots=RootBondPolicy.readExact(Path.of(args[0]));
        verifyZeroConversion(roots);
        var policy=SpiritProjection.candidateOnly(true,roots,SCOPE,2500);
        denied(SpiritProjection.candidateOnly(false,null,null,Integer.MAX_VALUE).assess(-1,null,null),Result.OFF);
        for(int bps:new int[]{0,2501,Integer.MAX_VALUE}) {
            try {
                SpiritProjection.candidateOnly(true,roots,SCOPE,bps);
                throw new AssertionError("bad rate admitted");
            } catch(IllegalArgumentException expected) {}
        }
        var a=attack(new Object(),1,10_003);
        var read=observe(a);
        denied(policy.assess(TICK+1,read,read),Result.STALE_OR_FOREIGN);
        denied(policy.assess(TICK,read,null),Result.ADMISSION);
        var deniedSession=new Readout(SCOPE,TICK,false,PlayerClass.WARRIOR,VALID_ROOT,VALID_BINDING,a);
        denied(policy.assess(TICK,read,deniedSession),Result.ADMISSION);
        for(var foreign:new Scope[]{
            new Scope(new Object(),WORLD,INSTANCE,OWNER,SESSION,TARGET),
            new Scope(SERVER,new Object(),INSTANCE,OWNER,SESSION,TARGET),
            new Scope(SERVER,WORLD,new Object(),OWNER,SESSION,TARGET),
            new Scope(SERVER,WORLD,INSTANCE,new Object(),SESSION,TARGET),
            new Scope(SERVER,WORLD,INSTANCE,OWNER,new Object(),TARGET),
            new Scope(SERVER,WORLD,INSTANCE,OWNER,SESSION,new Object())}) {
            var swapped=new Readout(foreign,TICK,true,PlayerClass.WARRIOR,VALID_ROOT,VALID_BINDING,a);
            denied(policy.assess(TICK,swapped,read),Result.STALE_OR_FOREIGN);
        }
        for(var untrusted:new Read[]{root("cobblemon:geodude",new UUID(3,3),true,true),
                root("cobblemon:geodude",ACCOUNT,false,true),root("cobblemon:graveler",ACCOUNT,true,false),
                root("cobblemon:unregistered",ACCOUNT,true,true)}) {
            var observation=new Readout(SCOPE,TICK,true,PlayerClass.WARRIOR,untrusted,VALID_BINDING,a);
            denied(policy.assess(TICK,observation,observation),Result.OWNERSHIP);
        }
        for(var b:new Binding[]{new Binding(BOND,MON,SELECTED,Element.ROCK,2,true),
                new Binding(BOND,MON,SELECTED,Element.ROCK,0,true),
                new Binding(BOND,MON,SELECTED,Element.ROCK,1,false),new Binding(BOND,MON,SELECTED,null,1,true),
                new Binding(BOND,new Object(),SELECTED,Element.ROCK,1,true)}) {
            var bad=new Readout(SCOPE,TICK,true,PlayerClass.WARRIOR,VALID_ROOT,b,a);
            denied(policy.assess(TICK,bad,bad),Result.BINDING);
        }
        var changedBinding=new Binding(BOND,MON,SELECTED,Element.GROUND,1,true);
        denied(policy.assess(TICK,read,new Readout(SCOPE,TICK,true,PlayerClass.WARRIOR,VALID_ROOT,changedBinding,a)),
            Result.BINDING);
        var wrongUuid=new Binding(BOND,MON,new UUID(9,9),Element.ROCK,1,true);
        var badUuid=new Readout(SCOPE,TICK,true,PlayerClass.WARRIOR,VALID_ROOT,wrongUuid,a);
        denied(policy.assess(TICK,badUuid,badUuid),Result.OWNERSHIP);
        for(Origin origin:Origin.values()) if(origin!=Origin.DIRECT_CLASS_HIT) {
            var o=observe(new Action(a.identity(),1,origin,TargetKind.CONTROLLED_PVE,true,10_003));
            denied(policy.assess(TICK,o,o),Result.NOT_DIRECT_PHYSICAL);
        }
        var mixed=observe(new Action(a.identity(),1,Origin.DIRECT_CLASS_HIT,TargetKind.CONTROLLED_PVE,false,10_003));
        denied(policy.assess(TICK,mixed,mixed),Result.NOT_DIRECT_PHYSICAL);
        for(var target:new TargetKind[]{TargetKind.PLAYER,TargetKind.UNCONTROLLED}) {
            var o=observe(new Action(a.identity(),1,Origin.DIRECT_CLASS_HIT,target,true,10_003));
            denied(policy.assess(TICK,o,o),Result.TARGET);
        }
        for(int invalid:new int[]{-1,0,MAX_AMOUNT+1,Integer.MAX_VALUE}) {
            var bad=observe(attack(new Object(),1,invalid));
            denied(policy.assess(TICK,bad,bad),Result.INVALID_AMOUNT);
        }
        denied(policy.assess(TICK,read,observe(attack(a.identity(),1,10_002))),Result.STALE_OR_FOREIGN);
        var threadResult=new AtomicReference<Decision>();
        var other=Thread.ofPlatform().start(()->threadResult.set(policy.assess(TICK,read,read)));
        other.join();
        denied(threadResult.get(),Result.ADMISSION);
        projected(policy.assess(TICK,read,read),10_003,2500);
        denied(policy.assess(TICK,read,read),Result.REPLAY);
        var sameIdentity=observe(attack(a.identity(),2,10_003));
        denied(policy.assess(TICK,sameIdentity,sameIdentity),Result.REPLAY);
        var sameSeq=observe(attack(new Object(),1,10_003));
        denied(policy.assess(TICK,sameSeq,sameSeq),Result.REPLAY);
        for(int i=2;i<=MAX_ACTIONS;i++){
            int amount=i==2?MAX_AMOUNT:i*971;
            var hit=observe(attack(new Object(),i,amount));
            projected(policy.assess(TICK,hit,hit),amount,amount/4);
        }
        var overflow=observe(attack(new Object(),MAX_ACTIONS+1,100));
        denied(policy.assess(TICK,overflow,overflow),Result.EXHAUSTED);
        for(int bps:new int[]{1,42,1000,1499,2499,2500}) {
            var candidate=SpiritProjection.candidateOnly(true,roots,SCOPE,bps);
            for(int i=1;i<=450;i++) {
                int amount=i*10_003;
                var hit=observe(attack(new Object(),i,amount));
                projected(candidate.assess(TICK,hit,hit),amount,(int)((long)amount*bps/10_000));
            }
        }
        System.out.println("PASS: pinned RootBondPolicy, OFF/admission/ownership/instance/hit/binding/replay/refusal, 3,725 conserved projections plus zero-conversion adjudication and bounded capacity");
    }
}
