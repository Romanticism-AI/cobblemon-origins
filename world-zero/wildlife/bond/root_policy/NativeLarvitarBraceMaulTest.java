package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.NativeLarvitarBraceMaul.*;
import static origins.partybond.root.PidgeyKeenEye.*;
final class NativeLarvitarBraceMaulTest{
 private static void ok(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
    for(var k:Skill.values())ok(off.cast(new Object(),1,Step.AIM,k).state()==State.OFF);
    ok(Skill.BRACE.cast==13&&Skill.MAUL.cast==11&&Skill.BRACE.lane.cd==160&&Skill.MAUL.lane.cd==160&&pct(false)==135&&pct(true)==160);
    var a=new V(0,0,0);ok(cone(a,new V(0,0,3.5),0,1)&&!cone(a,new V(0,0,3.501),0,1)&&!cone(a,new V(2,0,2),0,1));
    ok(travel(.25,a,new V(.25,0,0))==.5&&travel(.25,a,new V(.26,0,0))>.5&&Double.isInfinite(travel(-1,a,a)));
    var bank=new LarvitarBraceBank();var seat=new LarvitarBraceBank.Seat(new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),UUID.randomUUID());
    ok(LarvitarBraceBank.braceUnits(10000)==3*LarvitarBraceBank.SCALE);
    var head=bank.install(seat,new Object(),LarvitarBraceBank.braceUnits(10000),10);ok(head!=null&&head.expires()==70&&bank.retains(head,seat,10));
    var attack=new LarvitarBraceBank.Attack(UUID.randomUUID(),new Object(),seat,11);ok(bank.advance(seat,11));var debit=bank.debit(attack,2);ok(debit!=null&&debit.remainder()==0&&debit.amount()==2*LarvitarBraceBank.SCALE);
    ok(bank.finish(debit,attack)&&bank.debit(attack,1)==null);
    var a2=new LarvitarBraceBank.Attack(UUID.randomUUID(),new Object(),seat,12);ok(bank.advance(seat,12));var d2=bank.debit(a2,4);ok(d2!=null&&d2.remainder()==3&&bank.finish(d2,a2));
    var a3=new LarvitarBraceBank.Attack(UUID.randomUUID(),new Object(),seat,13);ok(bank.debit(a3,1)==null);
    head=bank.install(seat,new Object(),LarvitarBraceBank.braceUnits(10000),13);ok(head!=null);
    ok(bank.advance(seat,15)&&!bank.retains(head,seat,15)); // gap clears
    head=bank.install(seat,new Object(),LarvitarBraceBank.braceUnits(10000),15);ok(head!=null);
    var changed=new LarvitarBraceBank.Seat(seat.world(),seat.actor(),new Object(),seat.life(),seat.bond(),seat.profile(),seat.room(),seat.specimen());
    ok(bank.advance(changed,16)&&!bank.retains(head,changed,16));
    var debitOff=new NativeLarvitarBraceDebit(null,null,null,null,null);ok(debitOff.beforeNativeAbsorption(null,4,0)==4&&!debitOff.afterNativeDamage(null,0));
    System.out.println("PASS F076 native Dirt Brace/MAUL OFF: .5 cumulative stance, 30% B/60t nonstacking barrier, Grit 140t, 70°/3.5 native cone 135/160%");
 }
}
