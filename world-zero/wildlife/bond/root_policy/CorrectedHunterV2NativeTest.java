package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
/** Strict native classpath: actual V2 pin, proposal arithmetic, saved cooldown
 * and native OFF boundaries. Actual stock sleep is separately GameTest-proven. */
public final class CorrectedHunterV2NativeTest{
 private static int checks;private static void ok(boolean v){if(!v)throw new AssertionError("hunter V2 "+checks);checks++;}
 public static void main(String[] args)throws Exception{
  var balance=Path.of(args[0]);ok(CorrectedHunterV2Review.exact(balance));
  var curve=CorrectedCombatBaseCurve.readExactV2(Path.of(args[1]));
  for(int l=1;l<=10;l++){int b=curve.at(l).milliB();ok(NativeCorrectedPidgeyQuickAttack.nominal(b,false)==b);ok(NativeCorrectedPidgeyQuickAttack.nominal(b,true)==b*115/100);ok(NativeCorrectedHoothootDreamEater.nominal(b)==b*85/100);}
  ok(NativeCorrectedPidgeyQuickAttack.nominal(0,true)==0&&NativeCorrectedPidgeyQuickAttack.nominal(999,false)==0&&NativeCorrectedPidgeyQuickAttack.nominal(2126,true)==0);
  ok(NativeCorrectedHoothootDreamEater.nominal(0)==0&&NativeCorrectedHoothootDreamEater.nominal(2126)==0);
  ok(NativeCorrectedPidgeyQuickAttack.travel(Double.NaN)==0);ok(NativeCorrectedPidgeyQuickAttack.travel(1.249)==0);ok(NativeCorrectedPidgeyQuickAttack.travel(1.25)==.5);ok(NativeCorrectedPidgeyQuickAttack.travel(3)==2.25);ok(NativeCorrectedPidgeyQuickAttack.travel(4.5)==3.5);
  ok(NativeCorrectedHoothootDreamEater.cappedHeal(4,2,10,20)==.5f);ok(NativeCorrectedHoothootDreamEater.cappedHeal(4,0,19.75f,20)==.25f);ok(NativeCorrectedHoothootDreamEater.cappedHeal(4,4,10,20)==0);
  ok(NativeCorrectedHoothootDreamEater.cappedHeal(4,1,20,20)==0);ok(NativeCorrectedHoothootDreamEater.cappedHeal(4,1,0,20)==0);ok(NativeCorrectedHoothootDreamEater.cappedHeal(4,-1,10,20)==0);ok(NativeCorrectedHoothootDreamEater.cappedHeal(Float.NaN,1,10,20)==0);
  float h=NativeCorrectedHoothootDreamEater.cappedHeal(9,7.513f,10,20);ok(h>0&&h<=((double)9-7.513f)*.25&&h<=.372);
  long now=1L<<34;var world=new UUID(0,1);var owner=new UUID(0,2);var specimen=new UUID(0,3);Path dir=Files.createTempDirectory("origins-hunter-v2-");
  try{
   Path bad=dir.resolve("bad");Files.writeString(bad,"{}");ok(!CorrectedHunterV2Review.exact(bad));ok(!CorrectedHunterV2Review.exact(null));
   var p=CorrectedPidgeyCooldownLedger.open(dir.resolve("pidgey"),world,true);var a=p.reserve(owner,specimen,CorrectedPidgeyCooldownLedger.Lane.MARK,now);var b=p.reserve(owner,specimen,CorrectedPidgeyCooldownLedger.Lane.QUICK,now);
   ok(a!=null&&b!=null&&a.until()==now+160&&b.until()==now+160);ok(!p.ready(owner,CorrectedPidgeyCooldownLedger.Lane.MARK,now+159)&&!p.ready(owner,CorrectedPidgeyCooldownLedger.Lane.QUICK,now+159));
   p=CorrectedPidgeyCooldownLedger.open(dir.resolve("pidgey"),world,false);ok(p.retains(a,now+159)&&p.retains(b,now+159));ok(p.ready(owner,CorrectedPidgeyCooldownLedger.Lane.MARK,now+160)&&p.ready(owner,CorrectedPidgeyCooldownLedger.Lane.QUICK,now+160));
   var d=CorrectedHoothootCooldownLedger.open(dir.resolve("hoothoot"),world,true);var q=d.reserve(owner,specimen,CorrectedHoothootCooldownLedger.Lane.DREAM,now);ok(q!=null&&q.until()==now+180);d=CorrectedHoothootCooldownLedger.open(dir.resolve("hoothoot"),world,false);ok(d.retains(q,now+179)&&!d.ready(owner,CorrectedHoothootCooldownLedger.Lane.DREAM,now+179));ok(d.ready(owner,CorrectedHoothootCooldownLedger.Lane.DREAM,now+180));
   try{CorrectedHoothootCooldownLedger.open(dir.resolve("pidgey"),world,false);throw new AssertionError("cross species ledger");}catch(java.io.IOException denied){checks++;}
  }finally{try(var walk=Files.walk(dir)){for(Path p:walk.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
  var quick=NativeCorrectedPidgeyQuickAttack.candidateOnly(false,null,null,null,null,null,null,null,null,null,null);ok(quick.cast(null,NativeCorrectedPidgeyQuickAttack.Step.AIM,0)==NativeCorrectedPidgeyQuickAttack.State.OFF);ok(!quick.observeNativeAim(null,0)&&!quick.observeDirect(null,0));
  var dream=NativeCorrectedHoothootDreamEater.candidateOnly(false,null,null,null,null,null,null,null,null,null,null);ok(dream.cast(null,NativeCorrectedHoothootDreamEater.Step.AIM,0)==NativeCorrectedHoothootDreamEater.State.OFF);ok(NativeCobblemonSleepWitness.observe(null,null,0)==null);
  System.out.println("Corrected Hunter V2 native candidate checks="+checks+"; independent proposal pin, arithmetic and saved cooldown/refusal; OFF");
 }
}
