package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
final class OddishPowderModeLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var dir=Files.createTempDirectory("origins-oddish-mode");try{
            var p=dir.resolve("mode");var w=UUID.randomUUID();var owner=UUID.randomUUID();var a=UUID.randomUUID();var b=UUID.randomUUID();long t=(1L<<33)+33;
            var l=OddishPowderModeLedger.open(p,w,true);ok(l.nextViolet(owner,t));var first=l.reserve(owner,a,t);ok(first!=null&&first.violet()&&first.until()==t+160);
            var r=OddishPowderModeLedger.open(p,w,false);ok(!r.ready(owner,t+159)&&r.reserve(owner,b,t+159)==null&&!r.nextViolet(owner,t+160));
            var second=r.reserve(owner,b,t+160);ok(second!=null&&!second.violet()&&r.nextViolet(owner,t+320));var third=r.reserve(owner,a,t+320);ok(third!=null&&third.violet());
            ok(!r.retains(first,t+321)&&r.retains(third,t+321));
            Files.delete(p);try{OddishPowderModeLedger.open(p,w,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var fs=Files.list(dir)){for(var p:fs.toList())Files.deleteIfExists(p);}Files.deleteIfExists(dir);}
        System.out.println("PASS F049 atomic Violet/Green/Violet owner mode+160t durable cooldown across reopen/specimen switches, no reset");
    }
}
