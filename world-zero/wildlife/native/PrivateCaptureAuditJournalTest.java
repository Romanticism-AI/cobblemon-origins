package origins.nativeproof;

import java.io.IOException;
import java.nio.channels.OverlappingFileLockException;
import java.nio.file.Files;
import java.nio.file.StandardOpenOption;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import static origins.nativeproof.NativeCaptureInspection.*;

public final class PrivateCaptureAuditJournalTest {
    private static UUID id(long n){return new UUID(1,n);}
    private static void need(boolean v,String what){if(!v)throw new AssertionError(what);}
    interface Checked {void run()throws Exception;}
    private static void refused(Checked code)throws Exception {
        try{code.run();throw new AssertionError("expected invalid or owned journal");}
        catch(IOException|OverlappingFileLockException expected){}
    }
    /** Reflection solely fabricates controlled source-level test input; no native event is claimed. */
    private static CallbackObservation fixture(Observation o){
        if(o==null)return null;
        try {
            var ctor=CallbackObservation.class.getDeclaredConstructor(Observation.class);
            ctor.setAccessible(true);return ctor.newInstance(o);
        }catch(ReflectiveOperationException failure){throw new AssertionError(failure);}
    }
    public static void main(String[] args)throws Exception {
        need(java.util.Arrays.stream(PrivateCaptureAuditJournal.class.getDeclaredMethods())
                .filter(m->m.getName().equals("recordObserved"))
                .allMatch(m->m.getParameterTypes()[1]==CallbackObservation.class),"plain receipt sink present");
        var folder=Files.createTempDirectory("capture-audit-test");
        var exact=folder.resolve("journal");var corrupt=folder.resolve("corrupt");var pc=folder.resolve("pc");
        var world=id(1);var boot=id(2);var ball=id(3);var seal=id(4);var restarted=id(5);var wrong=id(6);
        var attempt=new Attempt(id(7),boot,id(8),id(9),"cobblemon:piplup");
        var changed=new Attempt(id(7),boot,id(8),id(10),"cobblemon:piplup");
        var scope=new PrivateCaptureAuditJournal.Scope(world,ball,attempt);
        var observed=new Observation(attempt,boot,ball,Location.PARTY);
        try{
            refused(()->PrivateCaptureAuditJournal.open(exact,scope).close());
            PrivateCaptureAuditJournal.provision(exact,scope);
            refused(()->PrivateCaptureAuditJournal.provision(exact,scope));
            refused(()->PrivateCaptureAuditJournal.open(exact,new PrivateCaptureAuditJournal.Scope(wrong,ball,attempt)).close());
            refused(()->PrivateCaptureAuditJournal.open(exact,new PrivateCaptureAuditJournal.Scope(world,wrong,attempt)).close());
            refused(()->PrivateCaptureAuditJournal.open(exact,new PrivateCaptureAuditJournal.Scope(world,ball,changed)).close());
            try(var log=PrivateCaptureAuditJournal.open(exact,scope)){
                refused(()->PrivateCaptureAuditJournal.open(exact,scope).close());
                need(!log.recordCleanStop(world,boot,seal)&&!log.recordRestart(world,seal,restarted),"advanced without capture");
                var rejected=new AtomicBoolean();
                Thread.ofPlatform().start(()->{
                    try{log.recordObserved(world,fixture(observed));}catch(IOException good){rejected.set(true);}
                }).join();
                need(rejected.get(),"off-thread write admitted");
                for(var stale:new Observation[]{
                    null,new Observation(attempt,wrong,ball,Location.PARTY),new Observation(attempt,boot,wrong,Location.PARTY),
                    new Observation(changed,boot,ball,Location.PARTY),new Observation(attempt,boot,ball,null),
                    new Observation(new Attempt(id(7),boot,id(8),id(9),"cobblemon:abra"),boot,ball,Location.PARTY),
                    new Observation(new Attempt(id(7),boot,id(99),id(9),"cobblemon:piplup"),boot,ball,Location.PARTY)
                })need(!log.recordObserved(world,fixture(stale)),"substituted observation");
                need(!log.recordObserved(wrong,fixture(observed)),"wrong world observation");
                need(log.recordObserved(world,fixture(observed)),"exact live event refused");
                need(!log.recordObserved(world,fixture(observed))&&!log.recordObserved(world,fixture(new Observation(attempt,boot,ball,Location.PC))),
                    "duplicate or relocated live event");
                need(log.restartView(world,seal,restarted)==null,"capture alone authorized restart view");
            }
            try(var log=PrivateCaptureAuditJournal.open(exact,scope)){
                need(!log.recordRestart(world,seal,restarted),"unclean reboot accepted");
                need(!log.recordCleanStop(wrong,boot,seal)&&!log.recordCleanStop(world,wrong,seal)&&!log.recordCleanStop(world,boot,boot),"wrong stop witness");
                need(log.recordCleanStop(world,boot,seal)&&!log.recordCleanStop(world,boot,wrong),"clean seal duplicated");
                need(!log.recordRestart(world,wrong,restarted)&&!log.recordRestart(wrong,seal,restarted)
                    &&!log.recordRestart(world,seal,boot)&&!log.recordRestart(world,seal,seal),"wrong restart witness");
                need(log.recordRestart(world,seal,restarted)&&!log.recordRestart(world,seal,wrong),"replacement boot accepted");
            }
            try(var log=PrivateCaptureAuditJournal.open(exact,scope)){
                need(log.restartView(wrong,seal,restarted)==null&&log.restartView(world,wrong,restarted)==null
                    &&log.restartView(world,seal,boot)==null,"wrong restart view produced");
                var view=log.restartView(world,seal,restarted);
                need(view!=null&&observed.equals(view.observation())&&view.matches(world,seal,restarted,attempt)
                    &&!view.matches(world,seal,restarted,changed),"original evidence not preserved");
            }
            PrivateCaptureAuditJournal.provision(pc,scope);
            try(var log=PrivateCaptureAuditJournal.open(pc,scope)){
                var nativePc=new Observation(attempt,boot,ball,Location.PC);
                need(log.recordObserved(world,fixture(nativePc))&&log.recordCleanStop(world,boot,seal)&&log.recordRestart(world,seal,restarted),
                    "PC chain refused");
            }
            try(var log=PrivateCaptureAuditJournal.open(pc,scope)){
                need(log.restartView(world,seal,restarted).observation().location()==Location.PC,"PC location lost");
            }
            byte[] good=Files.readAllBytes(exact);
            Files.write(corrupt,good);Files.write(corrupt,new byte[]{1},StandardOpenOption.APPEND);
            refused(()->PrivateCaptureAuditJournal.open(corrupt,scope).close());
            good[good.length-5]^=2;Files.write(corrupt,good,StandardOpenOption.TRUNCATE_EXISTING);
            refused(()->PrivateCaptureAuditJournal.open(corrupt,scope).close());
            System.out.println("capture journal: exact PARTY/PC, seal/restart, duplicate/scope/thread and corruption refusals PASS");
        }finally{
            Files.deleteIfExists(pc);Files.deleteIfExists(corrupt);Files.deleteIfExists(exact);Files.deleteIfExists(folder);
        }
    }
}
