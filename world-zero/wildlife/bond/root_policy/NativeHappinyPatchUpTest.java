package origins.partybond.root;
import static origins.partybond.root.NativeHappinyPatchUp.*;
final class NativeHappinyPatchUpTest {
 private static void ok(boolean v){if(!v)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
    ok(off.cast(new Object(),1,Step.AIM).state()==State.OFF&&CAST==7&&CD==100);
    ok(amount(4000,10000,false)==4000&&amount(4000,10000,true)==4600&&amount(4000,2000,true)==2000);
    ok(amount(0,2000,true)==0&&amount(200,0,true)==0);
    ok(off.triage(new Object(),1,Step.AIM,null).state()==State.OFF);
    ok(triageAmount(4000,10000)==3000&&triageAmount(4000,1000)==1000&&triageAmount(4000,0)==0);
    ok(SouthernSupportWardBank.Source.TRIAGE.life==60&&SouthernSupportWardBank.wardUnits(4000,35)==91750);
    var p=new HappinyNativePouch();
    p.advance(1);ok(!p.effective(1)&&!p.effective(1)&&!p.charged());
    for(int t=2;t<=101;t++)p.advance(t);
    ok(p.effective(101)&&p.charge(101)&&p.charged()&&!p.charge(101));
    ok(!HappinyNativePouch.spend(true,true,8,20)&&HappinyNativePouch.spend(true,true,7.99f,20)&&!HappinyNativePouch.spend(true,false,1,20)&&!HappinyNativePouch.spend(true,true,0,20));
    ok(p.consume()&&!p.consume());p.advance(102);ok(!p.effective(102));
    for(int t=103;t<=262;t++)p.advance(t);
    ok(!p.effective(262)&&!p.charge(262));p.advance(400);ok(!p.effective(400));
    for(int t=401;t<=500;t++)p.advance(t);
    ok(p.effective(500)&&p.charge(500));p.advance(502);ok(!p.charged());
    System.out.println("PASS F074 Patch Up/Triage native OFF: 75%H +35%H ward60, shared direct-heal pouch; 7t/100t, 100/115% H, strict below40 ally, pair<160t, gap clears, no self spend");
 }
}
