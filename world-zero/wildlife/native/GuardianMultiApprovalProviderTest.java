package origins.nativeproof;

import java.time.Instant;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import java.util.List;

/** Synthetic HMAC examples only; never registered as actual approval or native host. */
final class GuardianMultiApprovalProviderTest {
    static UUID u(int n){return new UUID(0,n);}
    static byte[] bytes(String s){return s.getBytes(StandardCharsets.US_ASCII);}
    public static void main(String[] args){
        byte[] key=new byte[32];for(int i=0;i<key.length;i++)key[i]=(byte)i;
        var map=GuardianMultiArena.FullMap.V3_PHYSICAL.scope;
        var now=Instant.ofEpochSecond(34);
        String deployment=String.join("\n",GuardianMultiApprovalProvider.DEPLOYMENT,u(90).toString(),"minecraft:overworld",
            map.mapGeometry(),map.manifest(),"200","explicit-private-native-review");
        var d=GuardianMultiApprovalProvider.verifyDeployment(key,bytes(deployment),GuardianMultiReviewReceipt.mac(key,bytes(deployment)),map,now).orElseThrow();
        if(GuardianMultiApprovalProvider.verifyDeployment(key,bytes(deployment),GuardianMultiReviewReceipt.mac(key,bytes(deployment)),
            GuardianMultiArena.FullMap.V3.scope,now).isPresent()
            ||GuardianMultiApprovalProvider.verifyDeployment(key,bytes(deployment),GuardianMultiReviewReceipt.mac(key,bytes(deployment)),
                GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS.scope,now).isPresent())throw new AssertionError("cross-map operator approval");
        String gl=GuardianMultiApprovalProvider.loadout("whiteout"),sl=GuardianMultiApprovalProvider.loadout("iceglass");
        if(!gl.equals("cobblemon:sneasel|10|scratch/35,leer/30")||!sl.equals("cobblemon:snorunt|8|powdersnow/25,astonish/15,leer/30"))
            throw new AssertionError("exact reviewed-for-proposal species and move envelope");
        String raw=String.join("\n",GuardianMultiApprovalProvider.RUN,u(90).toString(),"a".repeat(32),"whiteout",
            map.mapGeometry(),map.manifest(),u(1).toString(),u(2).toString(),u(101).toString(),u(102).toString(),
            u(103).toString(),u(104).toString(),gl,u(105).toString(),u(106).toString(),sl,"130","explicit-both-specimens-and-seats");
        var run=GuardianMultiApprovalProvider.verifyRun(key,bytes(raw),GuardianMultiReviewReceipt.mac(key,bytes(raw)),d,now).orElseThrow();
        var draft=new GuardianMultiSignedDraft.Draft("a".repeat(32),"whiteout",500,2000,3000,Instant.ofEpochSecond(30),Instant.ofEpochSecond(130),
            u(1),10,u(2),10,u(101),u(102),u(103),u(104),u(105),u(106),"f".repeat(64),map);
        if(!GuardianMultiApprovalProvider.matchesDraft(run,draft))throw new AssertionError("exact original draft");
        var swapped=new GuardianMultiSignedDraft.Draft(draft.run(),draft.site(),500,2000,3000,draft.opened(),draft.expires(),
            u(1),10,u(2),10,u(102),u(101),u(103),u(104),u(105),u(106),"f".repeat(64),map);
        if(GuardianMultiApprovalProvider.matchesDraft(run,swapped))throw new AssertionError("swapped original lead");
        for(String bad: new String[]{raw.replace(gl,sl),raw.replace(sl,gl),raw.replace("scratch/35","scratch/99"),
            raw.replace(u(106).toString(),u(104).toString()),raw.replace("130","201"),raw.replace(map.manifest(),GuardianMultiArena.PIN),
            raw.replace("explicit-both-specimens-and-seats","implicit"),raw+"\n"}){
            if(GuardianMultiApprovalProvider.verifyRun(key,bytes(bad),GuardianMultiReviewReceipt.mac(key,bytes(bad)),d,now).isPresent())
                throw new AssertionError("invalid synthetic signed operator approval");
        }
        if(GuardianMultiApprovalProvider.verifyRun(key,bytes(raw),"0".repeat(64),d,now).isPresent()
            ||GuardianMultiApprovalProvider.verifyRun(key,bytes(raw),GuardianMultiReviewReceipt.mac(key,bytes(raw)),d,Instant.ofEpochSecond(130)).isPresent())
            throw new AssertionError("wrong/expired operator approval");
        var late=GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope;
        String oldLate=String.join("\n",GuardianMultiApprovalProvider.DEPLOYMENT,u(90).toString(),"minecraft:overworld",
            late.mapGeometry(),late.manifest(),"200","explicit-private-native-review");
        if(GuardianMultiApprovalProvider.verifyDeployment(key,bytes(oldLate),GuardianMultiReviewReceipt.mac(key,bytes(oldLate)),late,now).isPresent())
            throw new AssertionError("geometry-only deployment cannot approve stage31/32");
        for(var stage:GuardianMultiLateInstalledWorldTrust.Stage.values()){
            var other=stage==GuardianMultiLateInstalledWorldTrust.Stage.COMMERCIAL31?GuardianMultiLateInstalledWorldTrust.Stage.WORKSHOP32:GuardianMultiLateInstalledWorldTrust.Stage.COMMERCIAL31;
            String lateApproval=String.join("\n",GuardianMultiApprovalProvider.LATE_DEPLOYMENT,u(90).toString(),"minecraft:overworld",
                late.mapGeometry(),late.manifest(),stage.code,stage.archive,stage.packset,"f".repeat(64),"200","explicit-private-stage-packset-native-review");
            var dLate=GuardianMultiApprovalProvider.verifyLateDeployment(key,bytes(lateApproval),GuardianMultiReviewReceipt.mac(key,bytes(lateApproval)),late,stage,now).orElseThrow();
            if(GuardianMultiApprovalProvider.verifyLateDeployment(key,bytes(lateApproval),GuardianMultiReviewReceipt.mac(key,bytes(lateApproval)),late,other,now).isPresent())
                throw new AssertionError("same-map other stage approval crossed");
            var lateRaw=raw.replace(GuardianMultiApprovalProvider.RUN,GuardianMultiApprovalProvider.LATE_RUN)
                .replace(map.mapGeometry(),late.mapGeometry()).replace(map.manifest(),late.manifest())
                .replace("explicit-both-specimens-and-seats","explicit-both-specimens-seats-exact-packset")+"\n"+stage.code+"\n"+stage.archive+"\n"+stage.packset;
            if(GuardianMultiApprovalProvider.verifyRun(key,bytes(lateRaw),GuardianMultiReviewReceipt.mac(key,bytes(lateRaw)),dLate,now).isEmpty())
                throw new AssertionError("exact signed stage run missing");
            var oldRun=raw.replace(map.mapGeometry(),late.mapGeometry()).replace(map.manifest(),late.manifest());
            if(GuardianMultiApprovalProvider.verifyRun(key,bytes(oldRun),GuardianMultiReviewReceipt.mac(key,bytes(oldRun)),dLate,now).isPresent())
                throw new AssertionError("geometry-only run reused for late stage");
            for(String bad:List.of(lateRaw.replace(stage.packset,other.packset),lateRaw.replace(stage.archive,other.archive),lateRaw.replace(gl,sl))){
                if(GuardianMultiApprovalProvider.verifyRun(key,bytes(bad),GuardianMultiReviewReceipt.mac(key,bytes(bad)),dLate,now).isPresent())
                    throw new AssertionError("wrong packset/stage/specimen approval accepted");
            }
        }
        System.out.println("PASS: synthetic explicit operator deployment/run signatures, exact guardian/support profile, same map/draft/lead identities and expiry refusals");
    }
}
