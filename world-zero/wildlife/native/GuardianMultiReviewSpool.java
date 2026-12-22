package origins.nativeproof;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.security.*;
import java.util.*;
import static java.nio.file.StandardOpenOption.*;

/** Explicit separately keyed private receipt transport; no scheduler/reward.
 * The shipped mod does not open or invoke this candidate. */
final class GuardianMultiReviewSpool {
    private static final String HEADER="ORIGINS-GUARDIAN-MULTI-REVIEW-SPOOL-1";
    private final Path base;
    private final GuardianMultiArena.Scope scope;
    private final byte[] key;
    private final String keyPin;
    private final GuardianMultiLateInstalledWorldTrust.Stage stage;
    private GuardianMultiReviewSpool(Path base,GuardianMultiArena.Scope scope,byte[] key,String keyPin,GuardianMultiLateInstalledWorldTrust.Stage stage){
        this.base=base;this.scope=scope;this.key=key.clone();this.keyPin=keyPin;this.stage=stage;
    }
    static GuardianMultiReviewSpool reviewedCandidateOnly(boolean explicitlyReviewed,Path base,
            GuardianMultiArena.Scope scope,byte[] key,String expectedIndependentKeyPin)throws IOException,NoSuchAlgorithmException{
        if(!explicitlyReviewed||scope==null||scope.equals(GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope)||(!scope.equals(GuardianMultiArena.ROOM_ONLY)&&Arrays.stream(GuardianMultiArena.FullMap.values()).noneMatch(m->m.scope.equals(scope)))
            ||key==null||key.length<32||expectedIndependentKeyPin==null
            ||!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(key)).equals(expectedIndependentKeyPin))
            throw new IOException("independently reviewed scoped receipt key required");
        var d=attrs(base);
        if(!base.isAbsolute()||!base.equals(base.toRealPath())||!d.isDirectory()||d.fileKey()==null
            ||!d.permissions().equals(PosixFilePermissions.fromString("rwx------")))throw new IOException("canonical private directory required");
        return new GuardianMultiReviewSpool(base,scope,key,expectedIndependentKeyPin,null);
    }
    static GuardianMultiReviewSpool reviewedLateCandidateOnly(boolean explicitlyReviewed,Path base,
            GuardianMultiArena.Scope scope,GuardianMultiLateInstalledWorldTrust.Stage stage,byte[] key,String expectedIndependentKeyPin)throws IOException,NoSuchAlgorithmException{
        if(!explicitlyReviewed||!GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope.equals(scope)||stage==null||
            key==null||key.length<32||expectedIndependentKeyPin==null||
            !HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(key)).equals(expectedIndependentKeyPin))
            throw new IOException("independent late stage review key and exact packset scope required");
        var d=attrs(base);
        if(!base.isAbsolute()||!base.equals(base.toRealPath())||!d.isDirectory()||d.fileKey()==null||
            !d.permissions().equals(PosixFilePermissions.fromString("rwx------")))throw new IOException("canonical private directory required");
        return new GuardianMultiReviewSpool(base,scope,key,expectedIndependentKeyPin,stage);
    }
    GuardianMultiLateInstalledWorldTrust.Stage stage(){return stage;}
    GuardianMultiArena.Scope scope(){return scope;}
    String keyPin(){return keyPin;}
    void publish(GuardianMultiEvidence.Review review)throws IOException{
        if(review==null||!scope.equals(review.scope()))throw new IOException("wrong review map scope");
        byte[] canonical=scope.equals(GuardianMultiArena.ROOM_ONLY)?GuardianMultiReviewReceipt.canonical(review)
            :GuardianMultiReviewReceipt.canonicalFull(review,scope);
        if(stage!=null)canonical=latePayload("ORIGINS-GUARDIAN-MULTI-LATE-STAGE-REVIEW-1",stage,canonical);
        publishExact(base,review.run(),envelope(canonical,GuardianMultiReviewReceipt.mac(key,canonical)));
    }
    /** Durable one-way run claim before registry dispatch. A process restart,
     * cancelled battle or uncertain write never reopens the original run. */
    boolean claimDispatch(GuardianMultiRoster.Prepared plan)throws IOException{
        if(plan==null)throw new IOException("missing prepared native dispatch");
        var r=plan.reservation();
        if(r==null||r.run()==null||!r.run().matches("[a-f0-9]{32}"))throw new IOException("invalid dispatch run");
        byte[] data=String.join("\n","ORIGINS-GUARDIAN-MULTI-DISPATCH-1",r.run(),r.site(),
            scope.mapGeometry(),scope.manifest(),r.first().player().method_5667().toString(),r.second().player().method_5667().toString(),
            plan.first().mon().getUuid().toString(),plan.second().mon().getUuid().toString(),
            r.guardian().entity().method_5667().toString(),r.guardian().pokemon().getUuid().toString(),
            r.support().entity().method_5667().toString(),r.support().pokemon().getUuid().toString(),
            Long.toString(r.expires().getEpochSecond()),Long.toString(java.time.Instant.now().getEpochSecond()),
            Long.toString(r.world().method_8510())).getBytes(StandardCharsets.US_ASCII);
        if(stage!=null)data=latePayload("ORIGINS-GUARDIAN-MULTI-LATE-STAGE-DISPATCH-1",stage,data);
        return claimExact(base,r.run(),envelope(data,GuardianMultiReviewReceipt.mac(key,data)));
    }
    static byte[] latePayload(String header,GuardianMultiLateInstalledWorldTrust.Stage stage,byte[] data)throws IOException{
        if(stage==null||data==null||data.length==0||!Set.of("ORIGINS-GUARDIAN-MULTI-LATE-STAGE-REVIEW-1",
            "ORIGINS-GUARDIAN-MULTI-LATE-STAGE-DISPATCH-1").contains(header))throw new IOException("explicit stage domain");
        var h=(String.join("\n",header,stage.code,stage.archive,stage.packset)+"\n").getBytes(StandardCharsets.US_ASCII);
        var out=Arrays.copyOf(h,h.length+data.length);System.arraycopy(data,0,out,h.length,data.length);return out;
    }
    static byte[] envelope(byte[] canonical,String mac)throws IOException{
        if(canonical==null||canonical.length<1||canonical.length>4096||mac==null||!mac.matches("[a-f0-9]{64}"))
            throw new IOException("invalid retained review envelope");
        byte[] head=(HEADER+"\n"+canonical.length+"\n"+mac+"\n").getBytes(StandardCharsets.US_ASCII);
        var out=Arrays.copyOf(head,head.length+canonical.length);
        System.arraycopy(canonical,0,out,head.length,canonical.length);return out;
    }
    /** Inert byte transport exposed only for tests; exact no-clobber publication. */
    static void publishExact(Path base,String run,byte[] raw)throws IOException{
        publishNamed(base,run,raw,true,"guardian-multi-");
    }
    static boolean claimExact(Path base,String run,byte[] raw)throws IOException{return publishNamed(base,run,raw,false,"guardian-multi-");}
    /** Scenario and canonical share a single run-burn namespace, but
     * scenario review files never use the canonical inbox prefix. */
    boolean claimScenario(GuardianMultiArena.Scope exact,String run,byte[] raw)throws IOException{return claimScenario(exact,null,run,raw);}
    boolean claimScenario(GuardianMultiArena.Scope exact,GuardianMultiLateInstalledWorldTrust.Stage expected,String run,byte[] raw)throws IOException{
        if(!scope.equals(exact)||stage!=expected)throw new IOException("wrong original spool scope or stage packset");
        return claimExact(base,run,raw);
    }
    void publishScenario(GuardianMultiArena.Scope exact,String run,byte[] raw)throws IOException{publishScenario(exact,null,run,raw);}
    void publishScenario(GuardianMultiArena.Scope exact,GuardianMultiLateInstalledWorldTrust.Stage expected,String run,byte[] raw)throws IOException{
        if(!scope.equals(exact)||stage!=expected)throw new IOException("wrong original spool scope or stage packset");
        publishScenarioExact(base,run,raw);
    }
    static void publishScenarioExact(Path base,String run,byte[] raw)throws IOException{
        publishNamed(base,run,raw,true,"limited-scenario-");
    }
    /** Separate Stage33 signed native scheduler event transport; never the legacy inbox name. */
    static boolean publishNativeStage33Exact(Path base,String event,byte[] raw)throws IOException{
        return publishNamed(base,event,raw,true,"native33-event-");
    }
    static boolean publishNativeStage33GuardianEvidence(Path base,String event,byte[] raw)throws IOException{
        return publishNamed(base,event,raw,true,"native33-guardian-evidence-");
    }
    static boolean publishNativeStage33ReturnEvidence(Path base,String event,byte[] raw)throws IOException{
        return publishNamed(base,event,raw,true,"native33-return-evidence-");
    }
    static boolean publishNativeStage33EggEvidence(Path base,String event,byte[] raw)throws IOException{
        return publishNamed(base,event,raw,true,"native33-egg-evidence-");
    }
    private static boolean publishNamed(Path base,String run,byte[] raw,boolean review,String prefix)throws IOException{
        if(run==null||!run.matches("[a-f0-9]{32}")||raw==null||raw.length<1||raw.length>("native33-guardian-evidence-".equals(prefix)?Stage33NativeEventSpool.MAX_GUARDIAN_FILE:4300)
            ||base==null||!base.isAbsolute()||!base.equals(base.toRealPath()))throw new IOException("private exact receipt required");
        var exact=raw.clone();var d=attrs(base);
        if(!d.isDirectory()||d.fileKey()==null||!d.permissions().equals(PosixFilePermissions.fromString("rwx------")))
            throw new IOException("unsafe private receipt directory");
        Path destination=base.resolve(prefix+run+(review?".review":".dispatch"));
        try(var parent=FileChannel.open(base,READ,LinkOption.NOFOLLOW_LINKS)){
            stable(base,d);
            Path temp=Files.createTempFile(base,".guardian-multi-work-",".tmp",
                PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
            var temporary=attrs(temp);
            try{
                file(temporary,d);
                try(var writer=FileChannel.open(temp,Set.of(WRITE,LinkOption.NOFOLLOW_LINKS))){
                    var b=ByteBuffer.wrap(exact);while(b.hasRemaining())writer.write(b);writer.force(true);
                }
                stable(base,d);
                if(!temporary.fileKey().equals(attrs(temp).fileKey()))throw new IOException("temporary receipt changed");
                boolean fresh;
                try{Files.createLink(destination,temp);fresh=true;}
                catch(FileAlreadyExistsException existing){fresh=false;}
                if(!review&&!fresh)return false; // durable dispatch claim is never replayable
                verify(base,d,destination,exact);parent.force(true);verify(base,d,destination,exact);
                return fresh;
            }finally{
                stable(base,d);
                if(!temporary.fileKey().equals(attrs(temp).fileKey()))throw new IOException("temporary receipt replaced");
                Files.delete(temp);parent.force(true);
            }
        }
    }
    private static PosixFileAttributes attrs(Path p)throws IOException{
        if(p==null)throw new IOException("missing private path");
        return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
    }
    private static void stable(Path base,PosixFileAttributes before)throws IOException{
        var now=attrs(base);
        if(!base.equals(base.toRealPath())||!now.isDirectory()||!before.fileKey().equals(now.fileKey())
            ||!before.owner().equals(now.owner())||!before.permissions().equals(now.permissions()))throw new IOException("private directory changed");
    }
    private static void file(PosixFileAttributes a,PosixFileAttributes d)throws IOException{
        if(!a.isRegularFile()||a.fileKey()==null||!a.owner().equals(d.owner())
            ||!a.permissions().equals(PosixFilePermissions.fromString("rw-------")))throw new IOException("unsafe review file");
    }
    private static void verify(Path base,PosixFileAttributes d,Path destination,byte[] exact)throws IOException{
        stable(base,d);var a=attrs(destination);file(a,d);
        if(a.size()!=exact.length)throw new IOException("different retained review");
        try(var reader=FileChannel.open(destination,READ,LinkOption.NOFOLLOW_LINKS)){
            var buf=ByteBuffer.allocate(exact.length+1);while(buf.hasRemaining()&&reader.read(buf)!=-1){}
            if(buf.position()!=exact.length||!MessageDigest.isEqual(exact,Arrays.copyOf(buf.array(),buf.position())))
                throw new IOException("different retained review");
            var after=attrs(destination);file(after,d);
            if(!a.fileKey().equals(after.fileKey())||a.size()!=after.size()||!a.lastModifiedTime().equals(after.lastModifiedTime()))
                throw new IOException("retained review changed");
        }
        stable(base,d);
    }
}
