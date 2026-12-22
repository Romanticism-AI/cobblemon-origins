package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeParasPatchTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=NativeParasPatch.candidateOnly(false,null,null,null,null,null,null,null,null,null);
    for(var k:NativeParasPatch.Skill.values())ok(off.cast(new Object(),k,0,false)==NativeParasPatch.State.OFF);
    var bank=new NativeParasPatch.PulseWindow();var a=UUID.randomUUID();var b=UUID.randomUUID();long t=(1L<<33)+5;
    ok(bank.reserve(a,t)&&!bank.reserve(a,t)&&!bank.ready(a,t+39)&&bank.reserve(b,t+20)&&bank.reserve(a,t+40)&&!bank.reserve(b,t+59)&&bank.reserve(b,t+60));
    ok(NativeParasPatch.amount(1000,34,1000)==340&&NativeParasPatch.amount(1000,65,400)==400&&NativeParasPatch.amount(1000,50,1000)==500);
    var c=new V(3,80,3);ok(NativeParasPatch.inside(new V(5.6,81,3),c,2.6)&&!NativeParasPatch.inside(new V(3,82,3),c,2.6)&&!NativeParasPatch.inside(new V(6,80,3),c,2.6));
    System.out.println("PASS F087 OFF patch pulse cadence, shared exact recipient lock 40t, bounded 34%/65%/50% capped healing");
 }
}
