package origins.partybond.root;
import java.util.*;
import origins.partybond.root.SolosisPressureBook.Key;
final class SpearowReadBookTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args){var b=new SpearowReadBook();var k=new Key(UUID.randomUUID(),UUID.randomUUID(),new Object());var q=new Key(UUID.randomUUID(),UUID.randomUUID(),new Object());var cast=UUID.randomUUID();
        ok(Boolean.FALSE.equals(b.observe(k,cast,0,false,true))&&b.observe(k,cast,1,false,true)==null&&Boolean.FALSE.equals(b.observe(q,UUID.randomUUID(),1,false,true)));
        ok(Boolean.TRUE.equals(b.observe(k,UUID.randomUUID(),120,false,true))&&b.arm(k,120)&&b.marked(k,219)&&!b.marked(q,219)&&!b.arm(q,121));
        ok(b.consume(k,121)&&!b.consume(k,121)&&b.armTalon(121)&&!b.launch(false,122)&&b.launch(true,122)&&!b.launch(true,122));
        ok(Boolean.FALSE.equals(b.observe(q,UUID.randomUUID(),122,true,false))&&Boolean.TRUE.equals(b.observe(q,UUID.randomUUID(),280,true,true))&&b.arm(q,280)&&!b.marked(q,380));
        b.purge(380,x->false);ok(!b.hasRead(380)&&b.armTalon(380)&&!b.launch(true,440));
        ok(Boolean.FALSE.equals(b.observe(k,UUID.randomUUID(),441,false,true))&&b.alias(new Key(UUID.randomUUID(),k.pokemon(),new Object())));System.out.println("PASS F059 own two distinct casts/120t, Read100t, one exact consumption, Talon60t launch once and ICD external");
    }
}
