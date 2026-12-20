package origins.nativeproof;

import java.io.IOException;
import java.nio.channels.OverlappingFileLockException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import static origins.nativeproof.NativeCaptureInspection.*;

public final class PrivatePaidCaptureJournalTest {
    private static int checks;
    private static UUID id(long n){return new UUID(14,n);}
    private static final UUID DEPLOYMENT=id(1),WORLD=id(2),ORIGIN=id(3),PLAYER=id(4),MON=id(5),BALL=id(6),
        PAID_SESSION=id(7),NEW_BOOT=id(8),RESTORED_SESSION=id(9),OTHER=id(99);
    private static final Attempt ATTEMPT=new Attempt(id(10),ORIGIN,PLAYER,MON,"cobblemon:piplup");
    private static final PrivatePaidCaptureJournal.Scope SCOPE=new PrivatePaidCaptureJournal.Scope(DEPLOYMENT,WORLD,ATTEMPT);
    private static final PrivatePaidCaptureJournal.SaveSeal SEAL=new PrivatePaidCaptureJournal.SaveSeal(id(11),"ab".repeat(32));
    private static final Observation NATIVE=new Observation(ATTEMPT,ORIGIN,BALL,Location.PARTY);
    private static final class Authority implements PrivatePaidCaptureJournal.SaveAuthority {
        boolean stopped,restarted;
        @Override public boolean cleanlyStopped(PrivatePaidCaptureJournal.Scope s,Observation o,PrivatePaidCaptureJournal.SaveSeal p){
            return stopped&&SCOPE.equals(s)&&NATIVE.equals(o)&&SEAL.equals(p);
        }
        @Override public boolean exactRestart(PrivatePaidCaptureJournal.Scope s,Observation o,PrivatePaidCaptureJournal.SaveSeal p,UUID b){
            return restarted&&SCOPE.equals(s)&&NATIVE.equals(o)&&SEAL.equals(p)&&NEW_BOOT.equals(b);
        }
    }
    private static void need(boolean value){if(!value)throw new AssertionError("case "+(checks+1));checks++;}
    @FunctionalInterface interface Checked {void run()throws Exception;}
    private static void refuses(Checked x)throws Exception{
        try{x.run();throw new AssertionError("invalid paid journal accepted");}
        catch(IOException|OverlappingFileLockException denied){need(true);}
    }
    /** Synthetic source fixture only; actual paid native callback cannot be created by this test. */
    private static PaidCallbackObservation paid(Observation o,UUID deployment,UUID world,UUID signed)throws Exception{
        var c=PaidCallbackObservation.class.getDeclaredConstructor(Observation.class,UUID.class,UUID.class,UUID.class);
        c.setAccessible(true);return c.newInstance(o,deployment,world,signed);
    }
    private static PaidRestartOwnership owned(PrivatePaidCaptureJournal.RestartView v,UUID signed,Location loc)throws Exception{
        var c=PaidRestartOwnership.class.getDeclaredConstructor(PrivatePaidCaptureJournal.RestartView.class,UUID.class,Location.class);
        c.setAccessible(true);return c.newInstance(v,signed,loc);
    }
    public static void main(String[] args)throws Exception{
        var a=new Authority();
        if(args.length==1){
            a.restarted=true;
            try(var j=PrivatePaidCaptureJournal.open(Path.of(args[0]),SCOPE,a)){
                need(j.verified()!=null&&j.verified().original().equals(NATIVE)&&j.verified().persistedLocation()==Location.PC);
                need(j.currentView(SEAL,NEW_BOOT)==null&&!j.recordRestart(SEAL,OTHER));
            }
            return;
        }
        var dir=Files.createTempDirectory(Path.of("."),"paid-capture-test-",
            PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------"))).toAbsolutePath().normalize();
        var file=dir.resolve("paid");var legacy=dir.resolve("legacy");var torn=dir.resolve("torn");var mirror=dir.resolve("mirror");
        var target=paid(NATIVE,DEPLOYMENT,WORLD,PAID_SESSION);
        PrivatePaidCaptureJournal.RestartView stale;
        try{
            refuses(()->PrivatePaidCaptureJournal.open(file,SCOPE,a).close());
            PrivatePaidCaptureJournal.provision(file,SCOPE);
            need(Files.getPosixFilePermissions(file).equals(PosixFilePermissions.fromString("rw-------")));
            refuses(()->PrivatePaidCaptureJournal.provision(file,SCOPE));
            var wrongScope=new PrivatePaidCaptureJournal.Scope(OTHER,WORLD,ATTEMPT);
            refuses(()->PrivatePaidCaptureJournal.open(file,wrongScope,a).close());
            var oldScope=new PrivateCaptureAuditJournal.Scope(WORLD,BALL,ATTEMPT);
            PrivateCaptureAuditJournal.provision(legacy,oldScope);
            Files.setPosixFilePermissions(legacy,PosixFilePermissions.fromString("rw-------"));
            refuses(()->PrivatePaidCaptureJournal.open(legacy,SCOPE,a).close());
            refuses(()->PrivateCaptureAuditJournal.open(file,oldScope).close());
            try(var j=PrivatePaidCaptureJournal.open(file,SCOPE,a)){
                refuses(()->PrivatePaidCaptureJournal.open(file,SCOPE,a).close());
                need(!j.recordStop(SEAL)&&!j.recordRestart(SEAL,NEW_BOOT)&&j.verified()==null);
                var denied=new AtomicBoolean();
                Thread.ofPlatform().start(()->{try{j.recordPaid(target);}catch(IOException expected){denied.set(true);}}).join();
                need(denied.get());
                need(!j.recordPaid(null));
                need(!j.recordPaid(paid(NATIVE,OTHER,WORLD,PAID_SESSION)));
                need(!j.recordPaid(paid(NATIVE,DEPLOYMENT,OTHER,PAID_SESSION)));
                need(!j.recordPaid(paid(NATIVE,DEPLOYMENT,WORLD,new UUID(0,0))));
                need(!j.recordPaid(paid(new Observation(ATTEMPT,OTHER,BALL,Location.PARTY),DEPLOYMENT,WORLD,PAID_SESSION)));
                need(j.recordPaid(target)); // first ball becomes known only here
                need(!j.recordPaid(paid(new Observation(ATTEMPT,ORIGIN,OTHER,Location.PC),DEPLOYMENT,WORLD,PAID_SESSION)));
                need(!j.recordPaid(target)&&!j.recordStop(SEAL));
                a.stopped=true;
                need(j.recordStop(SEAL)&&!j.recordStop(SEAL));
                need(!j.recordRestart(SEAL,NEW_BOOT));
                a.restarted=true;
                need(!j.recordRestart(new PrivatePaidCaptureJournal.SaveSeal(SEAL.id(),"bc".repeat(32)),NEW_BOOT));
                need(!j.recordRestart(SEAL,ORIGIN)&&!j.recordRestart(SEAL,SEAL.id())&&!j.recordRestart(SEAL,OTHER));
                need(j.recordRestart(SEAL,NEW_BOOT)&&!j.recordRestart(SEAL,NEW_BOOT));
                stale=j.currentView(SEAL,NEW_BOOT);
                need(stale!=null&&stale.prior().equals(NATIVE));
                need(!stale.matches(DEPLOYMENT,WORLD,NEW_BOOT,ATTEMPT,PAID_SESSION));
                need(!stale.matches(DEPLOYMENT,OTHER,NEW_BOOT,ATTEMPT,RESTORED_SESSION));
                need(!stale.matches(DEPLOYMENT,WORLD,ORIGIN,ATTEMPT,RESTORED_SESSION));
                need(stale.matches(DEPLOYMENT,WORLD,NEW_BOOT,ATTEMPT,RESTORED_SESSION));
                need(!j.recordOwnership(owned(stale,PAID_SESSION,Location.PC)));
            }
            need(!stale.matches(DEPLOYMENT,WORLD,NEW_BOOT,ATTEMPT,RESTORED_SESSION));
            try(var j=PrivatePaidCaptureJournal.open(file,SCOPE,a)){
                need(!j.recordOwnership(owned(stale,RESTORED_SESSION,Location.PC)));
                var current=j.currentView(SEAL,NEW_BOOT);
                a.restarted=false;
                need(j.currentView(SEAL,NEW_BOOT)==null&&!j.recordOwnership(owned(current,RESTORED_SESSION,Location.PC)));
                a.restarted=true;
                need(current!=null&&j.recordOwnership(owned(current,RESTORED_SESSION,Location.PC)));
                need(!j.recordOwnership(owned(current,RESTORED_SESSION,Location.PC)));
                need(j.currentView(SEAL,NEW_BOOT)==null&&j.verified().persistedLocation()==Location.PC);
            }
            var child=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","java").toString(),"-ea",
                "-cp",System.getProperty("java.class.path"),PrivatePaidCaptureJournalTest.class.getName(),
                file.toString()).inheritIO().start();
            need(child.waitFor(15,TimeUnit.SECONDS)&&child.exitValue()==0);
            byte[] bytes=Files.readAllBytes(file);
            Files.copy(file,torn,java.nio.file.StandardCopyOption.COPY_ATTRIBUTES);
            Files.write(torn,new byte[]{42},StandardOpenOption.APPEND);
            refuses(()->PrivatePaidCaptureJournal.open(torn,SCOPE,a).close());
            bytes[bytes.length-8]^=1;
            Files.write(torn,bytes,StandardOpenOption.TRUNCATE_EXISTING);
            refuses(()->PrivatePaidCaptureJournal.open(torn,SCOPE,a).close());
            Files.createLink(mirror,file);
            refuses(()->PrivatePaidCaptureJournal.open(mirror,SCOPE,a).close());
            refuses(()->PrivatePaidCaptureJournal.open(file,SCOPE,a).close());
            Files.delete(mirror);
            Files.createSymbolicLink(mirror,file);
            refuses(()->PrivatePaidCaptureJournal.open(mirror,SCOPE,a).close());
            System.out.println(checks+" paid capture V2 scope, actual-ball binding, stop/restart, fresh session, persisted ownership and format refusals passed; synthetic input only");
        }finally{
            try(var tree=Files.walk(dir)){for(var path:tree.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(path);}
        }
    }
}
