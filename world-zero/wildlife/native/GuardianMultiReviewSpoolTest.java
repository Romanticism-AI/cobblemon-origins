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
            try(var list=Files.list(d)){if(list.anyMatch(p->p.getFileName().toString().contains("work-")))throw new AssertionError("temporary file leaked");}
            System.out.println("PASS: inert durable no-clobber dispatch burn, exact receipt retry, conflict, private modes and symlink refusal");
        }finally{try(var list=Files.list(d)){for(var p:list.toList())Files.delete(p);}Files.delete(d);}
    }
}
