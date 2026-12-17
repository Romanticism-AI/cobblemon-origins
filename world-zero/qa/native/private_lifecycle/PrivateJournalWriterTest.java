package origins.qa.lifecycle;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Arrays;
import java.util.Map;
import java.util.UUID;

final class PrivateJournalWriterTest {
    static void need(boolean ok,String why) { if(!ok) throw new AssertionError(why); }
    static final PrivateJournalWriter.Run FIXTURE=new PrivateJournalWriter.Run(
        "1".repeat(32),"2".repeat(40),"3".repeat(64),"4".repeat(64),"5".repeat(32),"fixture");
    static final PrivateJournalWriter.OpenEvidence PROOF=
        new PrivateJournalWriter.OpenEvidence(FIXTURE,true,true,true,false,true);
    static final PrivateLifecycle.Facts SYNTHETIC_FACTS=
        new PrivateLifecycle.Facts(true,true,true,true,true,true,true,false,true,false,true);
    static final byte[] KEY=new byte[32], PSEUDONYM_KEY=new byte[32];
    static { Arrays.fill(KEY,(byte)73); Arrays.fill(PSEUDONYM_KEY,(byte)61); }
    @FunctionalInterface interface Throws { void run() throws Exception; }
    static void reject(Class<? extends Exception> kind,Throws fn) throws Exception {
        try { fn.run(); throw new AssertionError("unexpected acceptance"); }
        catch(Exception e) { if(!kind.isInstance(e)) throw e; }
    }
    public static void main(String[] args) throws Exception {
        var dir=Path.of(args[0]);
        var journal=dir.resolve("fixture.ndjson");
        var rawId=UUID.fromString("fc3868aa-1f67-42e3-bcfa-e752586bf016"); // synthetic only, not a credential
        try(var writer=PrivateJournalWriter.open(journal,FIXTURE,PROOF,1,KEY)) {
            var hooks=new PrivateLifecycle(UUID.fromString("11111111-1111-1111-1111-111111111111"),PSEUDONYM_KEY,writer);
            var channel=new Object();
            need(hooks.join(channel,rawId,10,SYNTHETIC_FACTS),"test join");
            need(hooks.leave(channel,24),"test leave");
            channel=new Object();
            need(hooks.join(channel,rawId,35,SYNTHETIC_FACTS),"test rejoin");
            need(hooks.leave(channel,38),"test final leave");
        }
        need(!Files.readString(journal).contains(rawId.toString()),"raw UUID escaped");
        need(Files.getPosixFilePermissions(journal).equals(PosixFilePermissions.fromString("rw-------")),"bad journal mode");
        reject(IOException.class,()->PrivateJournalWriter.open(journal,FIXTURE,PROOF,1,KEY));
        var wrong=new PrivateJournalWriter.Run("9".repeat(32),FIXTURE.sourceRevision(),FIXTURE.worldSha(),
                                               FIXTURE.packsetSha(),FIXTURE.collector(),FIXTURE.mode());
        reject(IOException.class,()->PrivateJournalWriter.open(dir.resolve("not-created.ndjson"),wrong,PROOF,1,KEY));
        reject(IOException.class,()->PrivateJournalWriter.open(dir.resolve("rcon.ndjson"),FIXTURE,
                                 new PrivateJournalWriter.OpenEvidence(FIXTURE,true,true,true,true,true),1,KEY));
        need(!Files.exists(dir.resolve("not-created.ndjson")) && !Files.exists(dir.resolve("rcon.ndjson")),"invalid scope created file");
        var unsafeParent=Files.createDirectory(dir.resolve("unsafe"),PosixFilePermissions.asFileAttribute(
            PosixFilePermissions.fromString("rwxr-xr-x")));
        reject(IOException.class,()->PrivateJournalWriter.open(unsafeParent.resolve("unsafe.ndjson"),FIXTURE,PROOF,1,KEY));
        var symbolic=Files.createSymbolicLink(dir.resolve("link.ndjson"),journal);
        reject(IOException.class,()->PrivateJournalWriter.open(symbolic,FIXTURE,PROOF,1,KEY));

        var bad=dir.resolve("aborted.ndjson");
        try(var writer=PrivateJournalWriter.open(bad,FIXTURE,PROOF,1,KEY)) {
            var wrongEvent=new PrivateLifecycle.Event(5,"result",Map.of("actor","a".repeat(32),"session","b".repeat(32)));
            reject(IllegalStateException.class,()->writer.observe(wrongEvent));
            var plausible=new PrivateLifecycle.Event(6,"join",Map.of("actor","a".repeat(32),"session","b".repeat(32),
                            "transport","network","operator",false,"mojang_verified",true));
            reject(IllegalStateException.class,()->writer.observe(plausible));
            need(Files.readAllLines(bad).size()==1,"aborted write added a record");
        }
        var fault=dir.resolve("partial.ndjson");
        var calls=new int[1];
        try(var writer=PrivateJournalWriter.fixtureWithAppend(fault,FIXTURE,PROOF,1,KEY,(out,bytes)->{
            if(++calls[0]==1) PrivateJournalWriter.writeExactly(out,bytes);
            else {
                var partial=bytes.slice();
                partial.limit(16);
                PrivateJournalWriter.writeExactly(out,partial);
                throw new IOException("simulated partial disk write");
            }
        })) {
            var event=new PrivateLifecycle.Event(6,"join",Map.of("actor","a".repeat(32),"session","b".repeat(32),
                    "transport","network","operator",false,"mojang_verified",true));
            reject(IllegalStateException.class,()->writer.observe(event));
            var size=Files.size(fault);
            reject(IllegalStateException.class,()->writer.observe(event));
            reject(IOException.class,()->PrivateJournalWriter.open(fault,FIXTURE,PROOF,1,KEY));
            need(size==Files.size(fault) && !Files.readString(fault).endsWith("\n") && calls[0]==2,
                 "fault path retried/truncated/rewrote prefix");
        }
        System.out.println("PASS: fixture lifecycle with 0600 exclusive write; denied mismatched/unsafe/symlink/open flags, unsupported stage event; partial append absorbs all retries");
    }
}
