package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import static origins.partybond.root.MareepFleeceHistory.*;
final class MareepFleeceHistoryTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var dir=Files.createTempDirectory("origins-fleece");try{
            var file=dir.resolve("history");var world=UUID.randomUUID();var owner=UUID.randomUUID();var whom=UUID.randomUUID();var another=UUID.randomUUID();var other=UUID.randomUUID();
            var h=open(file,world,true);long now=(1L<<33)+42;var k=new Key(owner,whom);var one=h.reserve(k,now);
            ok(one!=null&&one.until()==now+160&&h.ready(new Key(owner,another),now)&&h.ready(new Key(other,whom),now)&&!h.ready(new Key(owner,owner),now));
            var reopened=open(file,world,false);ok(!reopened.ready(k,now+159)&&reopened.ready(k,now+160)&&reopened.retains(one,now+159));
            ok(reopened.reserve(k,now+159)==null&&reopened.reserve(k,now+160)!=null&&!reopened.retains(one,now+161));
            Files.delete(file);try{open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var fs=Files.list(dir)){for(var p:fs.toList())Files.deleteIfExists(p);}Files.deleteIfExists(dir);}
        System.out.println("PASS F048 per-owner distinct ally saved-world 160t Fleece history, cross-owner independence, no relog/reset or self credit");
    }
}
