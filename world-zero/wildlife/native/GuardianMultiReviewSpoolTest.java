package origins.nativeproof;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Arrays;

final class GuardianMultiReviewSpoolTest {
    interface IO {void run()throws IOException;}
    static void denied(IO op)throws IOException{
        try{op.run();throw new AssertionError("unsafe publication accepted");}catch(IOException expected){}
    }
    public static void main(String[] args)throws Exception{
        Path d=Files.createTempDirectory("guardian-multi-spool-test-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------"))).toRealPath();
        String run="a".repeat(32);byte[] payload="inert fixture transport only".getBytes(StandardCharsets.US_ASCII);
        byte[] raw=GuardianMultiReviewSpool.envelope(payload,"0".repeat(64));
        try{
            byte[] fixtureKey=new byte[32];
            denied(()->{try{GuardianMultiReviewSpool.reviewedCandidateOnly(false,d,GuardianMultiArena.ROOM_ONLY,fixtureKey,"0".repeat(64));}
                catch(java.security.NoSuchAlgorithmException e){throw new AssertionError(e);}});
            denied(()->{try{GuardianMultiReviewSpool.reviewedCandidateOnly(true,d,GuardianMultiArena.ROOM_ONLY,fixtureKey,"0".repeat(64));}
                catch(java.security.NoSuchAlgorithmException e){throw new AssertionError(e);}});
            var late=GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope;
            String fixturePin=java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(fixtureKey));
            denied(()->{try{GuardianMultiReviewSpool.reviewedCandidateOnly(true,d,late,fixtureKey,fixturePin);}
                catch(java.security.NoSuchAlgorithmException e){throw new AssertionError(e);}});
            var s31=GuardianMultiLateInstalledWorldTrust.Stage.COMMERCIAL31;var s32=GuardianMultiLateInstalledWorldTrust.Stage.WORKSHOP32;
            var l31=GuardianMultiReviewSpool.reviewedLateCandidateOnly(true,d,late,s31,fixtureKey,fixturePin);
            var l32=GuardianMultiReviewSpool.reviewedLateCandidateOnly(true,d,late,s32,fixtureKey,fixturePin);
            if(l31.stage()!=s31||l32.stage()!=s32)throw new AssertionError("explicit stage receipt transport");
            var p31=GuardianMultiReviewSpool.latePayload("ORIGINS-GUARDIAN-MULTI-LATE-STAGE-REVIEW-1",s31,payload);
            var p32=GuardianMultiReviewSpool.latePayload("ORIGINS-GUARDIAN-MULTI-LATE-STAGE-REVIEW-1",s32,payload);
            if(Arrays.equals(p31,p32)||!new String(p31,StandardCharsets.US_ASCII).contains(s31.packset)||
                !new String(p32,StandardCharsets.US_ASCII).contains(s32.packset))throw new AssertionError("same-map stage receipt domain");
            if(!GuardianMultiReviewSpool.claimExact(d,run,raw)||GuardianMultiReviewSpool.claimExact(d,run,raw)
                ||GuardianMultiReviewSpool.claimExact(d,run,new byte[]{1}))
                throw new AssertionError("durable dispatch claim may never replay");
            GuardianMultiReviewSpool.publishExact(d,run,raw);
            GuardianMultiReviewSpool.publishExact(d,run,raw);
            var review=d.resolve("guardian-multi-"+run+".review");
            if(!Arrays.equals(Files.readAllBytes(review),raw)||!Files.getPosixFilePermissions(review).equals(PosixFilePermissions.fromString("rw-------")))
                throw new AssertionError("exact private review");
            denied(()->GuardianMultiReviewSpool.publishExact(d,run,new byte[]{1}));
            denied(()->GuardianMultiReviewSpool.publishExact(d,"../bad",raw));
            Files.setPosixFilePermissions(review,PosixFilePermissions.fromString("rw-r--r--"));
            denied(()->GuardianMultiReviewSpool.publishExact(d,run,raw));
            Files.setPosixFilePermissions(review,PosixFilePermissions.fromString("rw-------"));
            var fake=d.resolve("guardian-multi-"+"b".repeat(32)+".review");
            Files.createSymbolicLink(fake,review);
            denied(()->GuardianMultiReviewSpool.publishExact(d,"b".repeat(32),raw));
            byte[] large=new byte[Stage33NativeEventSpool.MAX_GUARDIAN_EVIDENCE];Arrays.fill(large,(byte)'x');
            var solo=Stage33SoloGuardianEventExporter.evidenceEnvelope(large,fixtureKey);
            var pair=Stage33PairGuardianEventExporter.evidenceEnvelope(large,fixtureKey);
            var longId="c".repeat(32);
            if(!GuardianMultiReviewSpool.publishNativeStage33GuardianEvidence(d,longId,solo)||
                GuardianMultiReviewSpool.publishNativeStage33GuardianEvidence(d,longId,solo))
                throw new AssertionError("larger exact guardian receipt still no-clobber");
            if(!Arrays.equals(Files.readAllBytes(d.resolve("native33-guardian-evidence-"+longId+".review")),solo))throw new AssertionError("larger exact guardian bytes");
            denied(()->GuardianMultiReviewSpool.publishNativeStage33GuardianEvidence(d,longId,pair));
            denied(()->GuardianMultiReviewSpool.publishNativeStage33Exact(d,longId,solo));
            denied(()->GuardianMultiReviewSpool.publishNativeStage33ReturnEvidence(d,longId,solo));
            denied(()->GuardianMultiReviewSpool.publishNativeStage33EggEvidence(d,longId,solo));
            denied(()->GuardianMultiReviewSpool.publishNativeStage33GuardianEvidence(d,"d".repeat(32),new byte[Stage33NativeEventSpool.MAX_GUARDIAN_FILE+1]));
            denied(()->Stage33SoloGuardianEventExporter.evidenceEnvelope(new byte[Stage33NativeEventSpool.MAX_GUARDIAN_EVIDENCE+1],fixtureKey));
            denied(()->Stage33PairGuardianEventExporter.evidenceEnvelope(new byte[Stage33NativeEventSpool.MAX_GUARDIAN_EVIDENCE+1],fixtureKey));
            try(var list=Files.list(d)){if(list.anyMatch(p->p.getFileName().toString().contains("work-")))throw new AssertionError("temporary file leaked");}
            System.out.println("PASS: inert durable no-clobber dispatch burn, exact receipt retry, conflict, private modes and symlink refusal");
        }finally{try(var list=Files.list(d)){for(var p:list.toList())Files.delete(p);}Files.delete(d);}
    }
}
