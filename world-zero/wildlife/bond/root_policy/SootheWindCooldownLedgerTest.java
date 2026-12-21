package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
final class SootheWindCooldownLedgerTest {
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-soothe-cooldown-test");
        try{
            var file=temp.resolve("soothe.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=SootheWindCooldownLedger.open(file,world,true);
            long now=(1L<<33)+100;
            ok(ledger.ready(who,now));var r=ledger.reserve(who,mon,now);
            ok(r!=null&&r.until()==now+207&&ledger.retains(r,now+40)&&!ledger.ready(who,now+206));
            ok(ledger.reserve(who,other,now+20)==null);
            var reopened=SootheWindCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,now-1)&&!reopened.ready(who,now+206)&&reopened.retains(r,now+40));
            ok(reopened.reserve(who,other,now+206)==null&&reopened.ready(who,now+207));
            var newer=reopened.reserve(who,other,now+207);ok(newer!=null&&!reopened.retains(r,now+207)&&reopened.retains(newer,now+247));
            var concurrentAccount=UUID.randomUUID();var start=new java.util.concurrent.CountDownLatch(1);
            var got=new java.util.concurrent.atomic.AtomicInteger();var finished=new java.util.concurrent.atomic.AtomicInteger();
            Runnable claim=()->{try{start.await();if(SootheWindCooldownLedger.open(file,world,false).reserve(concurrentAccount,mon,now+400)!=null)got.incrementAndGet();}
                catch(java.io.IOException|InterruptedException denied){}finally{finished.incrementAndGet();}};
            var a=Thread.ofPlatform().start(claim);var b=Thread.ofPlatform().start(claim);start.countDown();a.join();b.join();
            ok(finished.get()==2&&got.get()==1&&!reopened.ready(concurrentAccount,now+400));
            try{SootheWindCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
            try{SootheWindCooldownLedger.open(file,UUID.randomUUID(),false);throw new AssertionError();}catch(java.io.IOException expected){}
            Files.delete(file);
            try{SootheWindCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
            try{SootheWindCooldownLedger.open(file,world,false);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F038 durable owner/root cooldown survives reopen and specimen switch; saved-world clock >2^33, rollback/early/missing/reinitialize refused");
    }
}
