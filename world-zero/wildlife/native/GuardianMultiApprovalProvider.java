package origins.nativeproof;

import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.Instant;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Dormant verifier for independently operator-signed deployment and
 * per-run approvals. No actual approvals, signing CLI, credentials,
 * connected client, installed-world trust, or registration is supplied. */
final class GuardianMultiApprovalProvider implements GuardianMultiPrivateHost.IndependentApproval {
    static final String DEPLOYMENT="ORIGINS-GUARDIAN-OPERATOR-DEPLOYMENT-1";
    static final String RUN="ORIGINS-GUARDIAN-OPERATOR-RUN-1";
    static final String LATE_DEPLOYMENT="ORIGINS-GUARDIAN-OPERATOR-LATE-STAGE-DEPLOYMENT-1";
    static final String LATE_RUN="ORIGINS-GUARDIAN-OPERATOR-LATE-STAGE-RUN-1";
    interface WorldTrust {
        /** Independent real installed world and source identity, not merely
         * matching eight regional block witnesses. */
        boolean installed(class_3218 world,UUID deployment,GuardianMultiArena.Scope exact);
        /** Independent authenticated native access for that current channel. */
        boolean authenticated(class_3222 player,Object exactSession);
        String installationKeyPin();
    }
    record Deployment(UUID id,GuardianMultiArena.Scope scope,Instant expires,GuardianMultiLateInstalledWorldTrust.Stage stage,String reviewKeyPin) {
        Deployment(UUID id,GuardianMultiArena.Scope scope,Instant expires){this(id,scope,expires,null,null);}
    }
    record Run(UUID deployment,String run,String site,GuardianMultiArena.Scope scope,UUID first,UUID second,
               UUID firstLead,UUID secondLead,UUID guardianEntity,UUID guardian,String guardianLoadout,
               UUID supportEntity,UUID support,String supportLoadout,Instant expires) {}
    private final class_3218 world;
    private final Deployment deployment;
    private final byte[] key;
    private final String pin;
    private final WorldTrust trust;
    private final Map<String,Run> approved=new HashMap<>();
    private GuardianMultiApprovalProvider(class_3218 world,Deployment deployment,byte[] key,String pin,WorldTrust trust){
        this.world=world;this.deployment=deployment;this.key=key.clone();this.pin=pin;this.trust=trust;
    }
    private static boolean auth(byte[] key,byte[] raw,String mac){
        return key!=null&&key.length>=32&&raw!=null&&raw.length<=4096&&mac!=null&&mac.matches("[a-f0-9]{64}")
            &&MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII));
    }
    private static UUID id(String s){
        var u=UUID.fromString(s);
        if(!u.toString().equals(s)||(u.getMostSignificantBits()==0&&u.getLeastSignificantBits()==0))
            throw new IllegalArgumentException("canonical nonzero UUID required");
        return u;
    }
    private static Instant expiry(String s){
        if(!s.matches("[1-9][0-9]{0,10}"))throw new IllegalArgumentException("canonical expiry required");
        return Instant.ofEpochSecond(Long.parseLong(s));
    }
    static String loadout(String site){
        var t=GuardianLoadoutSpec.target(site);
        return t==null?"":t.species()+"|"+t.nativeLevel()+"|"+String.join(",",t.moves().stream().map(m->m.id()+"/"+m.pp()).toList());
    }
    static Optional<Deployment> verifyDeployment(byte[] key,byte[] raw,String mac,GuardianMultiArena.Scope scope,Instant now){
        try{
            if(!auth(key,raw,mac)||scope==null||now==null||scope.equals(GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope)||scope.equals(GuardianMultiArena.STAGE33_PAIR))return Optional.empty();
            var s=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            if(s.length!=7||!s[0].equals(DEPLOYMENT)||!s[2].equals("minecraft:overworld")||!s[3].equals(scope.mapGeometry())
                ||!s[4].equals(scope.manifest())||!s[6].equals("explicit-private-native-review"))return Optional.empty();
            var d=new Deployment(id(s[1]),scope,expiry(s[5]));
            return d.expires().isAfter(now)?Optional.of(d):Optional.empty();
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    static Optional<Deployment> verifyLateDeployment(byte[] key,byte[] raw,String mac,GuardianMultiArena.Scope scope,
            GuardianMultiLateInstalledWorldTrust.Stage stage,Instant now){
        try{
            if(!auth(key,raw,mac)||!GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope.equals(scope)||stage==null||now==null)return Optional.empty();
            var s=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            if(s.length!=11||!s[0].equals(LATE_DEPLOYMENT)||!s[2].equals("minecraft:overworld")||!s[3].equals(scope.mapGeometry())||
                !s[4].equals(scope.manifest())||!s[5].equals(stage.code)||!s[6].equals(stage.archive)||!s[7].equals(stage.packset)||
                !s[8].matches("[a-f0-9]{64}")||!s[10].equals("explicit-private-stage-packset-native-review"))return Optional.empty();
            var d=new Deployment(id(s[1]),scope,expiry(s[9]),stage,s[8]);
            return d.expires().isAfter(now)?Optional.of(d):Optional.empty();
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    static Optional<Run> verifyRun(byte[] key,byte[] raw,String mac,Deployment d,Instant now){
        try{
            if(!auth(key,raw,mac)||d==null||now==null||!d.expires().isAfter(now))return Optional.empty();
            var s=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            boolean late=d.stage()!=null;
            if(late&&(s.length!=21||!s[0].equals(LATE_RUN)||!s[17].equals("explicit-both-specimens-seats-exact-packset")||
                      !s[18].equals(d.stage().code)||!s[19].equals(d.stage().archive)||!s[20].equals(d.stage().packset)))
                return Optional.empty();
            if(!late&&(s.length!=18||!s[0].equals(RUN)||!s[17].equals("explicit-both-specimens-and-seats")))return Optional.empty();
            if(!s[1].equals(d.id().toString())||!s[2].matches("[a-f0-9]{32}")
                ||!s[4].equals(d.scope().mapGeometry())||!s[5].equals(d.scope().manifest())
                ||GuardianMultiEvidence.supportProfile(s[3])==null
                ||!s[12].equals(loadout(s[3]))||!s[15].equals(loadout(GuardianMultiEvidence.supportProfile(s[3]))))return Optional.empty();
            var r=new Run(d.id(),s[2],s[3],d.scope(),id(s[6]),id(s[7]),id(s[8]),id(s[9]),id(s[10]),id(s[11]),s[12],
                id(s[13]),id(s[14]),s[15],expiry(s[16]));
            var identities=List.of(r.first(),r.second(),r.firstLead(),r.secondLead(),r.guardianEntity(),r.guardian(),r.supportEntity(),r.support());
            if(new HashSet<>(identities).size()!=8||!r.expires().isAfter(now)||r.expires().isAfter(d.expires()))return Optional.empty();
            return Optional.of(r);
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    static Optional<GuardianMultiApprovalProvider> reviewedCandidateOnly(boolean explicit,class_3218 world,GuardianMultiArena arena,
        byte[] key,String independentKeyPin,byte[] signedDeployment,String mac,WorldTrust trust){
        if(!explicit||world==null||arena==null||key==null||independentKeyPin==null||
            (!(trust instanceof GuardianMultiInstalledWorldTrust)&&!(trust instanceof GuardianMultiLateInstalledWorldTrust))||
            trust.installationKeyPin().equals(independentKeyPin))return Optional.empty();
        try{
            if(!world.method_8503().method_18854()||!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(key)).equals(independentKeyPin))
                return Optional.empty();
            var d=trust instanceof GuardianMultiLateInstalledWorldTrust late
                ?verifyLateDeployment(key,signedDeployment,mac,arena.scope(),late.stage(),Instant.now()).orElse(null)
                :verifyDeployment(key,signedDeployment,mac,arena.scope(),Instant.now()).orElse(null);
            if(d==null||d.stage()!=null&&(d.reviewKeyPin().equals(independentKeyPin)||d.reviewKeyPin().equals(trust.installationKeyPin()))||
                !trust.installed(world,d.id(),d.scope()))return Optional.empty();
            return Optional.of(new GuardianMultiApprovalProvider(world,d,key,independentKeyPin,trust));
        }catch(NoSuchAlgorithmException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    boolean registerApprovedRun(byte[] signed,String mac){
        try{
            if(!scopeCurrent(world,deployment.scope()))return false;
            var r=verifyRun(key,signed,mac,deployment,Instant.now()).orElse(null);
            if(r==null)return false;
            var old=approved.get(r.run());
            if(old!=null)return old.equals(r);
            approved.values().removeIf(v->!v.expires().isAfter(Instant.now()));
            if(approved.size()>=128)return false;
            approved.put(r.run(),r);return true;
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    static boolean matchesDraft(Run a,GuardianMultiSignedDraft.Draft draft){
        return a!=null&&draft!=null&&a.run().equals(draft.run())&&a.site().equals(draft.site())&&a.scope().equals(draft.scope())
            &&a.first().equals(draft.first())&&a.second().equals(draft.second())&&a.firstLead().equals(draft.firstLead())
            &&a.secondLead().equals(draft.secondLead())&&a.guardianEntity().equals(draft.guardianEntity())&&a.guardian().equals(draft.guardian())
            &&a.supportEntity().equals(draft.supportEntity())&&a.support().equals(draft.support())
            &&a.guardianLoadout().equals(loadout(draft.site()))&&a.supportLoadout().equals(loadout(GuardianMultiEvidence.supportProfile(draft.site())))
            &&!draft.expires().isAfter(a.expires());
    }
    boolean approvedDraft(GuardianMultiSignedDraft.Draft draft){
        return draft!=null&&scopeCurrent(world,draft.scope())&&matchesDraft(approved.get(draft.run()),draft)
            &&approved.get(draft.run()).expires().isAfter(Instant.now());
    }
    GuardianMultiLateInstalledWorldTrust.Stage stage(){return deployment.stage();}
    boolean acceptsReviewKey(String exact){
        return exact!=null&&(deployment.stage()==null||deployment.reviewKeyPin().equals(exact));
    }
    @Override public String approvalKeyPin(){return pin;}
    @Override public String installationKeyPin(){return trust.installationKeyPin();}
    @Override public boolean scopeCurrent(class_3218 exact,GuardianMultiArena.Scope scope){
        try{return exact==world&&deployment.scope().equals(scope)&&world.method_8503().method_18854()
            &&deployment.expires().isAfter(Instant.now())&&trust.installed(world,deployment.id(),scope);}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    @Override public boolean reviewed(GuardianMultiPrivateHost.Check phase,GuardianMultiEvidence.Reservation r,GuardianMultiArena.Scope scope){
        try{
            if(phase==null||r==null||r.world()!=world||!scopeCurrent(world,scope))return false;
            var a=approved.get(r.run());
            return a!=null&&a.site().equals(r.site())&&a.scope().equals(scope)&&a.expires().isAfter(Instant.now())
                &&!r.expires().isAfter(a.expires())&&a.first().equals(r.first().player().method_5667())
                &&a.second().equals(r.second().player().method_5667())
                &&a.guardianEntity().equals(r.guardian().entity().method_5667())&&a.guardian().equals(r.guardian().pokemon().getUuid())
                &&a.supportEntity().equals(r.support().entity().method_5667())&&a.support().equals(r.support().pokemon().getUuid())
                &&a.guardianLoadout().equals(loadout(r.site()))&&a.supportLoadout().equals(loadout(GuardianMultiEvidence.supportProfile(r.site())))
                &&trust.authenticated(r.first().player(),r.first().session())&&trust.authenticated(r.second().player(),r.second().session());
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    @Override public boolean linked(GuardianMultiEvidence.Reservation r,GuardianMultiRoster.Lead lead){
        try{
            if(!reviewed(GuardianMultiPrivateHost.Check.DEPLOYMENT,r,deployment.scope())||lead==null)return false;
            var a=approved.get(r.run());
            return (lead.seat()==r.first()&&a.firstLead().equals(lead.mon().getUuid()))
                ||(lead.seat()==r.second()&&a.secondLead().equals(lead.mon().getUuid()));
        }catch(RuntimeException|LinkageError denied){return false;}
    }
}
