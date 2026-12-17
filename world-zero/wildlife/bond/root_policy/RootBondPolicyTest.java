package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;

final class RootBondPolicyTest {
    static final Object SERVER=new Object(), WORLD=new Object(), OWNER=new Object(), SESSION=new Object(),
        PARTY=new Object(), MON=new Object();
    static final UUID ACCOUNT=UUID.randomUUID(), SELECTED=UUID.randomUUID();
    static final int TICK=105;
    static void need(boolean valid,String why) { if(!valid) throw new AssertionError(why); }
    static Read observe(String species,UUID party,UUID owner,boolean exact,boolean standard,boolean first,boolean nativeOwned) {
        return new Read(SERVER,WORLD,OWNER,SESSION,PARTY,MON,TICK,ACCOUNT,party,owner,SELECTED,
                species,exact,standard,first,nativeOwned);
    }
    static Read valid(String species) { return observe(species,ACCOUNT,ACCOUNT,true,true,true,true); }
    static void reasons(RootBondPolicy p,Read o,Reason why) {
        var d=p.assess(PlayerClass.HUNTER,TICK,SELECTED,o,o);
        need(d.reason()==why && d.skills()==SkillDecision.NOT_ELIGIBLE && d.family()==null,why+" got "+d);
    }
    public static void main(String[] args) throws Exception {
        var root=Path.of(args[0]);
        var policy=RootBondPolicy.readExact(root);
        int n=0;
        for(var role:PlayerClass.values()) for(var species:policy.entries().values()) {
            var read=valid(species.species());
            var d=policy.assess(role,TICK,SELECTED,read,read);
            need(d.reason()==Reason.BASE_ELIGIBLE && species.family().equals(d.family())
                && d.skills()==SkillDecision.NO_VERIFIED_ACTIVE_MAPPING,"role or effect exclusion for "+species.family());
            n++;
        }
        need(n==450 && PlayerClass.forCanonicalScore(6)==null,"wrong design/playable class mix");
        var geodude=valid("cobblemon:geodude");
        need(policy.assess(null,TICK,SELECTED,geodude,geodude).reason()==Reason.BASE_ELIGIBLE,
            "role selection is not native ownership");
        reasons(policy,observe("cobblemon:geodude",UUID.randomUUID(),ACCOUNT,true,true,true,true),Reason.NATIVE_OWNERSHIP_UNVERIFIED);
        reasons(policy,observe("cobblemon:geodude",ACCOUNT,UUID.randomUUID(),true,true,true,true),Reason.NATIVE_OWNERSHIP_UNVERIFIED);
        reasons(policy,observe("cobblemon:geodude",ACCOUNT,null,true,true,true,true),Reason.NATIVE_OWNERSHIP_UNVERIFIED);
        reasons(policy,observe("cobblemon:geodude",ACCOUNT,ACCOUNT,true,true,true,false),Reason.NATIVE_OWNERSHIP_UNVERIFIED);
        reasons(policy,observe("cobblemon:geodude",ACCOUNT,ACCOUNT,false,true,true,true),Reason.NOT_REGISTERED_ROOT);
        reasons(policy,observe("cobblemon:geodude",ACCOUNT,ACCOUNT,true,false,true,true),Reason.NONSTANDARD_OR_EVOLVED);
        reasons(policy,observe("cobblemon:pidgeotto",ACCOUNT,ACCOUNT,true,true,false,true),Reason.NONSTANDARD_OR_EVOLVED);
        reasons(policy,valid("cobblemon:corviknight"),Reason.NOT_REGISTERED_ROOT);
        reasons(policy,null,Reason.PRIVATE_SESSION_MISSING);
        need(policy.assess(PlayerClass.HUNTER,TICK+1,SELECTED,geodude,geodude).reason()==Reason.STALE_OR_REPLACED,"stale tick accepted");
        need(policy.assess(PlayerClass.HUNTER,TICK,UUID.randomUUID(),geodude,geodude).reason()==Reason.NATIVE_OWNERSHIP_UNVERIFIED,
            "wrong selected specimen accepted");
        for(var state:new Read[]{
            new Read(SERVER,WORLD,OWNER,new Object(),PARTY,MON,TICK,ACCOUNT,ACCOUNT,ACCOUNT,SELECTED,"cobblemon:geodude",true,true,true,true),
            new Read(SERVER,WORLD,OWNER,SESSION,new Object(),MON,TICK,ACCOUNT,ACCOUNT,ACCOUNT,SELECTED,"cobblemon:geodude",true,true,true,true),
            new Read(SERVER,WORLD,OWNER,SESSION,PARTY,new Object(),TICK,ACCOUNT,ACCOUNT,ACCOUNT,SELECTED,"cobblemon:geodude",true,true,true,true),
            new Read(SERVER,new Object(),OWNER,SESSION,PARTY,MON,TICK,ACCOUNT,ACCOUNT,ACCOUNT,SELECTED,"cobblemon:geodude",true,true,true,true),
            valid("cobblemon:abra")})
            need(policy.assess(PlayerClass.HUNTER,TICK,SELECTED,geodude,state).reason()==Reason.STALE_OR_REPLACED,"replaced object accepted");
        var corrupt=Files.createTempFile(root.getParent(),"changed-root-roster-",".tsv");
        try {
            Files.writeString(corrupt,Files.readString(root).replace("cobblemon:geodude","cobblemon:graveler"));
            try { RootBondPolicy.readExact(corrupt); throw new AssertionError("tampered manifest accepted"); }
            catch(IOException expected) {}
        } finally { Files.deleteIfExists(corrupt); }
        need(NativeRootBondEligibility.candidateOnly(false,null,null,null).inspect(null,null,0,null).reason()==Reason.OFF,
            "OFF did not short-circuit native inputs");
        System.out.println("PASS: 450 synthetic exact roster/class decisions including Guardian motifs; zero mapping activations; no native ownership/foreign/evolved/alternate/unregistered/old or replaced state and tampered manifest refused");
    }
}
