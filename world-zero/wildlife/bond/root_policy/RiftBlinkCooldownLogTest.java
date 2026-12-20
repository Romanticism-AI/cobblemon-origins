package origins.partybond.root;
import java.io.IOException;
import java.nio.channels.OverlappingFileLockException;
import java.nio.file.Files;
import java.nio.file.StandardOpenOption;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicReference;

public final class RiftBlinkCooldownLogTest {
    interface Check {void run()throws Exception;}
    private static void need(boolean fact,String what){if(!fact)throw new AssertionError(what);}
    private static void refused(Check check)throws Exception {
        try{check.run();throw new AssertionError("expected refusal");}
        catch(IOException|OverlappingFileLockException expected){}
    }
    public static void main(String[] args)throws Exception {
        var world=new UUID(2,1);var actor=new UUID(2,2);var other=new UUID(2,3);
        var root=Files.createTempDirectory("blink-log-test");
        var f=root.resolve("exact");var bad=root.resolve("torn");
        var replacementLog=root.resolve("replace");var capacityLog=root.resolve("capacity");
        var maxClock=root.resolve("max");
        long t=(1L<<33)+100;
        try{
            refused(()->RiftBlinkCooldownLog.open(f,world,actor).close());
            RiftBlinkCooldownLog.provision(f,world,actor);
            refused(()->RiftBlinkCooldownLog.provision(f,world,actor));
            refused(()->RiftBlinkCooldownLog.open(f,other,actor).close());
            refused(()->RiftBlinkCooldownLog.open(f,world,other).close());
            try(var first=RiftBlinkCooldownLog.open(f,world,actor)){
                refused(()->RiftBlinkCooldownLog.open(f,world,actor).close());
                var grant=first.reserve(t);
                need(grant!=null&&!grant.claim(t-1)&&!grant.claim(t+9),"invalid lease");
                var offThreadDisk=new AtomicReference<Exception>();
                var nativeMoved=new AtomicBoolean();
                Thread.ofPlatform().start(()->{
                    try{first.reserve(t);}catch(IOException denied){offThreadDisk.set(denied);}
                    nativeMoved.set(grant.claim(t+3)&&!grant.claim(t+3)&&!grant.finish(t+4,true)&&grant.finish(t+3,true));
                }).join();
                need(offThreadDisk.get()!=null&&nativeMoved.get(),"thread separation or native result");
                need(first.settle(grant)&&!first.settle(grant),"result was not exactly once");
            }
            try(var second=RiftBlinkCooldownLog.open(f,world,actor)){
                need(second.reserve(0)==null&&second.reserve(t+502)==null,"restart reset cooldown");
                var grant=second.reserve(t+503);
                need(grant!=null&&grant.cancel(t+503)&&!grant.claim(t+503)&&second.settle(grant),"cancel not fenced");
                var denied=second.reserve(t+503);
                need(denied.claim(t+504)&&denied.finish(t+504,false)&&second.settle(denied),"verified no-write not released");
                var unresolved=second.reserve(t+504);
                need(unresolved.claim(t+505)&&!second.settle(unresolved),"ambiguous move got a terminal record");
            }
            RiftBlinkCooldownLog.Grant revoked;
            try(var third=RiftBlinkCooldownLog.open(f,world,actor)){
                need(third.reserve(t+1011)==null,"ambiguous grace lost after reopen");
                revoked=third.reserve(t+1012);need(revoked!=null,"expired reservation remained wedged");
            }
            need(!revoked.claim(t+1013),"closed pending permit still claimable");
            RiftBlinkCooldownLog.provision(replacementLog,world,actor);
            try(var replacement=RiftBlinkCooldownLog.open(replacementLog,world,actor)){
                var old=replacement.reserve(t);
                need(replacement.reserve(t+507)==null,"old crash fence too short");
                var next=replacement.reserve(t+508);
                need(next!=null&&!old.claim(t+1)&&!old.cancel(t+1)&&!replacement.settle(old),"old grant replayed after replacement");
                need(next.claim(t+509)&&next.finish(t+509,true)&&replacement.settle(next),"replacement did not settle at its own tick");
            }
            RiftBlinkCooldownLog.provision(capacityLog,world,actor);
            try(var capacity=RiftBlinkCooldownLog.open(capacityLog,world,actor)){
                need(capacity.reserve(t)!=null,"initial unresolved record");
                for(int i=0;i<2047;i++){
                    long now=t+508+i;
                    var ok=capacity.reserve(now);
                    need(ok!=null&&ok.cancel(now)&&capacity.settle(ok),"capacity lost before documented bound");
                }
                var before=Files.readAllBytes(capacityLog);
                need(before.length==36+4095*37,"expected one terminal slot left");
                refused(()->capacity.reserve(t+508+2047));
                need(java.util.Arrays.equals(before,Files.readAllBytes(capacityLog)),"capacity refusal wrote bytes");
            }
            RiftBlinkCooldownLog.provision(maxClock,world,actor);
            try(var max=RiftBlinkCooldownLog.open(maxClock,world,actor)){
                long start=Long.MAX_VALUE-508;
                var limit=max.reserve(start);
                need(limit.claim(start+8)&&limit.finish(start+8,true)&&max.settle(limit),"terminal tick overflow boundary");
            }
            try(var max=RiftBlinkCooldownLog.open(maxClock,world,actor)){
                need(max.reserve(Long.MAX_VALUE-508)==null,"max terminal state not preserved");
                refused(()->max.reserve(Long.MAX_VALUE));
            }
            Files.copy(f,bad);
            Files.write(bad,new byte[]{0x55},StandardOpenOption.APPEND);
            refused(()->RiftBlinkCooldownLog.open(bad,world,actor).close());
            var bytes=Files.readAllBytes(f);bytes[50]^=0x04;
            Files.write(bad,bytes,StandardOpenOption.TRUNCATE_EXISTING);
            refused(()->RiftBlinkCooldownLog.open(bad,world,actor).close());
            System.out.println("F007 cooldown log: saved-world reopen, actual finish tick, one-shot, capacity and fail-closed corruption PASS");
        }finally{
            Files.deleteIfExists(maxClock);Files.deleteIfExists(capacityLog);Files.deleteIfExists(replacementLog);
            Files.deleteIfExists(bad);Files.deleteIfExists(f);Files.deleteIfExists(root);
        }
    }
}
