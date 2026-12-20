package origins.fishing;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.UUID;
import java.util.concurrent.TimeUnit;

final class PrivateMeltwaterLeaseServiceTest {
    private static final UUID DEPLOY=new UUID(111,222), ACTOR=new UUID(333,444), LEASE=new UUID(555,666), HOOK1=new UUID(777,888);
    private static final Object WORLD=new Object(), OWNER=new Object(), HOOK=new Object(), WINDOW=new Object();
    private static PrivateMeltwaterLeaseService.Frame f(long tick,UUID bobber) {
        return new PrivateMeltwaterLeaseService.Frame(DEPLOY,WORLD,OWNER,HOOK,LEASE,ACTOR,bobber,WINDOW,tick,20);
    }
    private static PrivateMeltwaterLeaseService.Frame at(long callback,UUID bobber,long worldTick) {
        return new PrivateMeltwaterLeaseService.Frame(DEPLOY,WORLD,OWNER,HOOK,LEASE,ACTOR,bobber,WINDOW,
            callback,20,worldTick);
    }
    private static void ok(boolean v,String m){if(!v)throw new AssertionError(m);}
    @FunctionalInterface private interface Operation {void run() throws IOException;}
    private static void refused(Operation op) {
        try{ op.run(); throw new AssertionError("expected refusal"); }
        catch(IOException expected){}
    }
    private static boolean awaitBurn(PrivateMeltwaterLeaseService service,PrivateMeltwaterLeaseService.Frame frame)
            throws InterruptedException {
        long until=System.nanoTime()+TimeUnit.SECONDS.toNanos(2);
        do {
            if(service.burnOnce(frame))return true;
            Thread.sleep(5);
        } while(System.nanoTime()<until);
        return false;
    }
    private static void awaitPublication(PrivateMeltwaterLeaseService service,PrivateMeltwaterLeaseService.Frame frame)
            throws InterruptedException {
        long until=System.nanoTime()+TimeUnit.SECONDS.toNanos(2);
        while(!service.ready(frame)&&System.nanoTime()<until) Thread.sleep(5);
        ok(service.ready(frame),"old worker grant actually published after fsync");
    }
    private static void openUnexpected(Path file,UUID deployment,Object world,boolean trusted)throws IOException{
        var service=PrivateMeltwaterLeaseService.open(file,deployment,world,trusted);
        service.close();
    }
    private static final long OLD_UPTIME=1_728_000, NEW_UPTIME=1_200;

    /** Diagnostics only: verify the old-format behavior without inventing a native clock. */
    private static void diagnoseClockRestart() throws Exception {
        Path parent=Files.createTempDirectory("meltwater-local-clock-",PosixFilePermissions.asFileAttribute(
            PosixFilePermissions.fromString("rwx------")));
        Path log=parent.resolve("meltwater.lease");
        Process child=null;
        try {
            PrivateMeltwaterLeaseService.provision(log,DEPLOY,true);
            child=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","java").toString(),
                "-cp",System.getProperty("java.class.path"),PrivateMeltwaterLeaseServiceTest.class.getName(),
                "--diagnostic-child",log.toString()).redirectErrorStream(true).start();
            ok(child.waitFor(15,TimeUnit.SECONDS),"diagnostic child did not exit");
            ok(child.exitValue()==71&&new String(child.getInputStream().readAllBytes(),StandardCharsets.US_ASCII)
                .contains("DURABLE_NOT_TAKEN"),"previous JVM halted after fsync");
            long oneCommit=Files.size(log);
            ok(oneCommit>24,"real prior record exists");
            try(var service=PrivateMeltwaterLeaseService.open(log,DEPLOY,WORLD,true)) {
                var fresh=f(NEW_UPTIME,new UUID(70,71));
                service.publish(fresh);
                ok(service.request(fresh),"post-restart thread accepted a fresh distinct float request");
                ok(!awaitBurn(service,fresh)&&Files.size(log)==oneCommit,"known restart defect no longer observed");
            }
            System.out.println("KNOWN BLOCKER: old JVM tick 1728000 blocks a fresh distinct float at "
                +"new JVM tick 1200. No lease replay or native gameplay claimed.");
        } finally {
            if(child!=null&&child.isAlive())child.destroyForcibly().waitFor(5,TimeUnit.SECONDS);
            Files.deleteIfExists(log);
            Files.deleteIfExists(parent);
        }
    }

    public static void main(String[] args) throws Exception {
        if(args.length==1&&args[0].equals("--diagnose-clock-restart")) {
            diagnoseClockRestart();
            return;
        }
        boolean diagnosticChild=args.length==2&&args[0].equals("--diagnostic-child");
        if(args.length==1||diagnosticChild) {
            // Actual independent JVM dies after observing its one durable claim, before take/offer/close.
            var service=PrivateMeltwaterLeaseService.open(Path.of(args[diagnosticChild?1:0]),DEPLOY,WORLD,true);
            var f=f(diagnosticChild?OLD_UPTIME:100,HOOK1);service.publish(f);
            ok(service.request(f)&&awaitBurn(service,f),"child durable claim before abrupt stop");
            System.out.println("DURABLE_NOT_TAKEN");
            System.out.flush();
            Runtime.getRuntime().halt(71);
        }
        Path parent=Files.createTempDirectory("meltwater-combined-",PosixFilePermissions.asFileAttribute(
            PosixFilePermissions.fromString("rwx------")));
        try {
            Path log=parent.resolve("meltwater.lease");
            Path v2=parent.resolve("meltwater-world-clock.lease");
            long t=1L<<33;
            PrivateMeltwaterLeaseService.provisionWorldClockCandidate(v2,DEPLOY,true);
            var freshV2Bytes=Files.readAllBytes(v2);
            refused(()->openUnexpected(v2,DEPLOY,WORLD,true));
            ok(java.util.Arrays.equals(freshV2Bytes,Files.readAllBytes(v2)),"legacy reader did not rewrite V2");
            try(var writer=PrivateMeltwaterLeaseService.openWorldClockCandidate(v2,DEPLOY,WORLD,true)) {
                var wrong=f(8,HOOK1);
                writer.publish(wrong);
                ok(!writer.request(wrong),"world clock is required");
                var before=at(1728000,HOOK1,t);
                ok(before.still(at(1728001,HOOK1,t+1))&&!before.still(at(1728001,HOOK1,t+2)),
                    "only the same continuing clock interval can reuse a READY grant");
                writer.publish(before);
                ok(writer.request(before)&&awaitBurn(writer,before),"durable high uptime and long world clock");
            }
            try(var writer=PrivateMeltwaterLeaseService.openWorldClockCandidate(v2,DEPLOY,WORLD,true)) {
                long heldSize=Files.size(v2);
                var fresh=at(1200,new UUID(1,2),t+618);
                writer.publish(fresh);
                ok(writer.request(fresh)&&!awaitBurn(writer,fresh),"site still held until exact world tick");
                var burnedBefore=at(1201,HOOK1,t+619);
                writer.publish(burnedBefore);
                ok(writer.request(burnedBefore)&&!awaitBurn(writer,burnedBefore),"old durable UUID remains spent");
                ok(Files.size(v2)==heldSize,"denials leave journal unchanged");
                var availableWorld=at(1202,new UUID(1,2),t+620);
                writer.publish(availableWorld);
                ok(writer.request(availableWorld)&&awaitBurn(writer,availableWorld)
                    &&writer.take(availableWorld).tick()==1202,"fresh float admitted after restart; relay receives callback tick");
            }

            refused(()->openUnexpected(log,DEPLOY,WORLD,true));
            PrivateMeltwaterLeaseService.provision(log,DEPLOY,true);
            refused(()->PrivateMeltwaterLeaseService.provision(log,DEPLOY,true));
            var freshV1Bytes=Files.readAllBytes(log);
            refused(()-> {
                try(var legacy=PrivateMeltwaterLeaseService.openWorldClockCandidate(log,DEPLOY,WORLD,true)) {
                    ok(legacy==null,"V2 may not adopt or reinterpret V1");
                }
            });
            ok(java.util.Arrays.equals(freshV1Bytes,Files.readAllBytes(log)),"V2 reader did not rewrite V1");
            refused(()->openUnexpected(log,new UUID(9,9),WORLD,true));
            refused(()->openUnexpected(log,DEPLOY,WORLD,false));
            try(var held=PrivateMeltwaterLeaseService.open(log,DEPLOY,WORLD,true)) {
                refused(()->openUnexpected(log,DEPLOY,WORLD,true));
                long size=Files.size(log);
                var stale=f(20,new UUID(24,24));
                var current=f(21,new UUID(25,25));
                held.publish(stale);held.publish(current);
                ok(!held.request(stale)&&!held.burnOnce(stale)&&held.take(stale)==null,"stale actual frame");
                var alien=new PrivateMeltwaterLeaseService.Frame(DEPLOY,new Object(),OWNER,HOOK,LEASE,ACTOR,
                    HOOK1,WINDOW,21,20);
                held.publish(alien);ok(!held.request(alien),"wrong world identity");
                held.publish(stale);
                ok(!held.request(stale),"monotonic stale frame cannot re-publish");
                held.publish(current);
                ok(!held.request(current),"revoked same-tick frame cannot re-publish");
                ok(Files.size(log)==size,"tick scheduling denials did not write");
            }
            Path readyLog=parent.resolve("revoked-ready.lease");
            PrivateMeltwaterLeaseService.provision(readyLog,DEPLOY,true);
            try(var service=PrivateMeltwaterLeaseService.open(readyLog,DEPLOY,WORLD,true)) {
                var current=f(40,HOOK1);
                service.publish(current);
                ok(service.request(current),"ordinary worker reservation");
                awaitPublication(service,current);
                long committed=Files.size(readyLog);
                service.publish(null);
                ok(!service.ready(current),"revoked source frame no longer ready");
                var reopened=new PrivateMeltwaterLeaseService.Frame(DEPLOY,WORLD,OWNER,HOOK,LEASE,
                    ACTOR,HOOK1,new Object(),41,19);
                ok(current.sameNative(reopened)&&reopened.tick()<current.lastTick(),"identity and old deadline alone match");
                service.publish(reopened);
                ok(!service.ready(reopened)&&!service.burnOnce(reopened)&&service.take(reopened)==null,
                    "already durable old grant cannot be spent by a different READY window");
                ok(Files.size(readyLog)==committed,"durable original cooldown record stays unchanged");
            }
            Process child=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","java").toString(),
                "-cp",System.getProperty("java.class.path"),PrivateMeltwaterLeaseServiceTest.class.getName(),log.toString())
                .redirectErrorStream(true).start();
            ok(child.waitFor(15,TimeUnit.SECONDS),"child did not halt in time");
            ok(child.exitValue()==71&&new String(child.getInputStream().readAllBytes(),StandardCharsets.US_ASCII)
                .contains("DURABLE_NOT_TAKEN"),"real process crash marker");
            long firstSize=Files.size(log);
            try(var service=PrivateMeltwaterLeaseService.open(log,DEPLOY,WORLD,true)) {
                var old=f(100,HOOK1); service.publish(old);
                ok(!service.burnOnce(old)&&service.take(old)==null,"crashed committed lease is a fence, never a reconstructed grant");
                ok(service.request(old)&&!awaitBurn(service,old),"old bobber burned across restart");
                // 100+19 native ticks of offered window +600 cooldown cannot be bypassed with a new hook.
                var early=f(718,new UUID(8,8));service.publish(early);
                ok(service.request(early)&&!awaitBurn(service,early),"both site and float must commit together");
                var later=f(719,HOOK1);service.publish(later);
                ok(service.request(later)&&!awaitBurn(service,later),"same previously burned bobber even after the site reopens");
                ok(Files.size(log)==firstSize,"refusals did not append unrelated site/float writes");
                var available=f(720,new UUID(9,10));service.publish(available);
                ok(service.request(available)&&awaitBurn(service,available),"fresh later float acquired exact durable combined lease");
                var foreignOwner=new PrivateMeltwaterLeaseService.Frame(DEPLOY,WORLD,new Object(),HOOK,LEASE,
                    ACTOR,available.bobber(),WINDOW,720,20);
                ok(service.take(foreignOwner)==null,"untrusted owner instance cannot take served claim");
                var sameValues=f(720,available.bobber());
                ok(service.take(sameValues)==null,"different frame object cannot take exact native same-turn handoff");
                var grant=service.take(available);
                ok(grant!=null&&grant.bobber().equals(available.bobber())&&grant.actor().equals(ACTOR)
                    &&grant.tick()==720&&grant.site().equals("lower_meltwater_pocket"),"one precise immutable site claim");
                var key=new ReelSettlement.Key(new Object(),WORLD,available.owner(),HOOK,new Object(),720,ACTOR,available.bobber());
                var equalButForeign=new F005ManagedHandoff.Reservation(DEPLOY,available.bobber(),ACTOR,grant.site(),720);
                ok(!service.claimNativeSpawn(equalButForeign,key),"forged equivalent receipt never joins");
                var staleKey=new ReelSettlement.Key(key.server(),WORLD,available.owner(),HOOK,key.frame(),721,ACTOR,key.bobber());
                ok(!service.claimNativeSpawn(grant,staleKey),"stale tick cannot consume exact lease");
                var wrongHook=new ReelSettlement.Key(key.server(),WORLD,available.owner(),new Object(),key.frame(),720,ACTOR,key.bobber());
                ok(!service.claimNativeSpawn(grant,wrongHook),"detached native hook with original UUID refused");
                ok(service.claimNativeSpawn(grant,key)&&!service.claimNativeSpawn(grant,key),"durable join once, no replay");
                ok(service.stillClaimedForSpawn(grant,key)&&!service.stillClaimedForSpawn(grant,staleKey),"fresh recheck only");
                service.publish(null);
                ok(!service.stillClaimedForSpawn(grant,key),"revocation before insertion blocks");
                ok(service.take(available)==null&&!service.burnOnce(available),"same frame replay");
            }
            Path migrated=parent.resolve("retired-v1-export.lease");
            byte[] preserved=Files.readAllBytes(log);
            try(var live=PrivateMeltwaterLeaseService.open(log,DEPLOY,WORLD,true)) {
                ok(live!=null,"legacy open");
                refused(()->PrivateMeltwaterLeaseService.exportLegacyWorldClockCandidate(log,migrated,DEPLOY,t,true));
            }
            ok(!Files.exists(migrated),"busy source is not exported");
            refused(()->PrivateMeltwaterLeaseService.exportLegacyWorldClockCandidate(log,migrated,DEPLOY,t,false));
            refused(()->PrivateMeltwaterLeaseService.exportLegacyWorldClockCandidate(v2,migrated,DEPLOY,t,true));
            PrivateMeltwaterLeaseService.exportLegacyWorldClockCandidate(log,migrated,DEPLOY,t,true);
            byte[] exported=Files.readAllBytes(migrated);
            refused(()->PrivateMeltwaterLeaseService.exportLegacyWorldClockCandidate(log,migrated,DEPLOY,t,true));
            ok(java.util.Arrays.equals(exported,Files.readAllBytes(migrated))
                &&java.util.Arrays.equals(preserved,Files.readAllBytes(log)),"no clobber, source remains byte-exact");
            refused(()->openUnexpected(migrated,DEPLOY,WORLD,true));
            ok(exported.length==24+2*104,"exactly two spent rows emitted");
            for(int row=24;row<exported.length;row+=104) {
                var prefix=java.nio.ByteBuffer.wrap(exported);
                ok(prefix.getLong(row+8)==-1&&prefix.getLong(row+16)==t+639,"fixed conservative saved-clock fence");
                for(int j=24;j<72;j++) ok(exported[row+j]==preserved[row+j],"all three exact identities retained");
            }
            try(var imported=PrivateMeltwaterLeaseService.openWorldClockCandidate(migrated,DEPLOY,WORLD,true)) {
                var beforeFence=at(1,new UUID(86,87),t+638);
                imported.publish(beforeFence);
                ok(imported.request(beforeFence)&&!awaitBurn(imported,beforeFence),"new float denied until transition fence");
                var firstSpent=at(2,HOOK1,t+639);
                imported.publish(firstSpent);
                ok(imported.request(firstSpent)&&!awaitBurn(imported,firstSpent),"first previously spent float remains closed");
                var secondSpent=at(3,new UUID(9,10),t+640);
                imported.publish(secondSpent);
                ok(imported.request(secondSpent)&&!awaitBurn(imported,secondSpent),"second previously spent float remains closed");
                var fresh=at(4,new UUID(86,87),t+641);
                imported.publish(fresh);
                ok(imported.request(fresh)&&awaitBurn(imported,fresh)&&imported.take(fresh).tick()==4,"new reward can proceed with fresh live tick");
            }
            try(var now=PrivateMeltwaterLeaseService.openWorldClockCandidate(migrated,DEPLOY,WORLD,true)) {
                ok(now!=null,"valid import prefix followed by live record reopens");
            }
            System.out.println("PASS offline retained-source export: busy and wrong-version refusal, exact identities, no clobber, conservative transition fence");
            // A trailing interrupted record is never silently ignored, compacted, or repaired.
            Files.write(log,new byte[]{7},StandardOpenOption.APPEND);
            long corrupt=Files.size(log);
            refused(()->openUnexpected(log,DEPLOY,WORLD,true));
            refused(()->PrivateMeltwaterLeaseService.exportLegacyWorldClockCandidate(log,parent.resolve("bad-import"),DEPLOY,t,true));
            ok(!Files.exists(parent.resolve("bad-import")),"torn source does not publish candidate");
            ok(Files.size(log)==corrupt,"torn journal preserved for independent operator review");
            System.out.println("PASS exclusive writer, immutable scope, stale/wrong-owner refusal, abrupt child after fsync, no lease replay, shared site cooldown, permanent float duplicate block, exact same-frame transfer, torn journal fail-closed");
        } finally {
            try(var all=Files.walk(parent)) {
                for(var item:all.sorted(Comparator.reverseOrder()).toList()) Files.deleteIfExists(item);
            }
        }
    }
}
