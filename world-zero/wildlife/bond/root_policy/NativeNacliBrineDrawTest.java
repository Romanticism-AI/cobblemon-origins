package origins.partybond.root;
import java.util.*;
import net.minecraft.*;
import static origins.partybond.root.NativeNacliBrineDraw.*;
final class NativeNacliBrineDrawTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null,null);
    for(var k:Step.values())ok(off.draw(new Object(),0,k).state()==State.OFF);
    ok(pct(true)==40&&pct(false)==55&&reviewedKey("minecraft:slowness")&&!reviewedKey("minecraft:health_boost")&&!reviewedKey("origins:boss_mark"));
    class_155.method_36208();class_2966.method_12851();
    var effect=new class_1293(class_1294.field_5909,120,1);
    var stacked=new class_1293(class_1294.field_5909,40,2,false,true,true,effect);
    ok(!hidden(effect.method_5582())&&hidden(stacked.method_5582()));
    var origin=new Origin(UUID.randomUUID(),new Object(),new Object(),2,true,true,false);ok(origin.valid()&&origin.same(origin));
    ok(!new Origin(UUID.randomUUID(),new Object(),new Object(),0,true,true,true).valid());
    var world=new Object();var bank=new SouthernSupportWardBank(world,new SouthernSupportWardBank.Authority(){public boolean current(SouthernSupportWardBank.Seat s,int t){return true;}public boolean exactExclusive(SouthernSupportWardBank.Seat s,int t){return true;}});
    var seat=new SouthernSupportWardBank.Seat(UUID.randomUUID(),UUID.randomUUID(),world,new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object());
    int units=SouthernSupportWardBank.wardUnits(12000,25);ok(units==3*SouthernSupportWardBank.SCALE);
    ok(bank.install(seat,SouthernSupportWardBank.Source.PURIFY,new Object(),units,10)==SouthernSupportWardBank.Install.APPLIED);
    var head=bank.exact(seat,10);ok(head!=null&&head.expires()==60);
    ok(bank.install(seat,SouthernSupportWardBank.Source.PURIFY,new Object(),units,10)==SouthernSupportWardBank.Install.KEPT&&bank.exact(seat,10)==head);
    var a=new SouthernSupportWardBank.Attack(UUID.randomUUID(),new Object(),seat,11);var d=bank.debit(a,4);ok(d!=null&&d.remainder()==1&&bank.finish(d,a)&&bank.exact(seat,11)==null);
    ok(bank.debit(a,4)==null);
    var nativeOff=new NativeSouthernSupportWardDebit(null,null,null,null,null);ok(nativeOff.beforeNativeAbsorption(null,4,0)==4&&!nativeOff.afterNativeDamage(null,0));
    System.out.println("PASS F077 native Brine OFF: native hidden-chain codec, ordinary taxonomy, 40/55% H, exact custom 25%H/50t barrier");
 }
}
