package origins.partybond.root;

import java.nio.file.*;
import java.util.*;
/** Strict native classpath, independent plate/guard arithmetic and durable cooldown.
 * No synthetic authenticated actor, damage or equipment receipt. */
public final class CorrectedAronNativeTest{
 private static int checks;private static void ok(boolean x){if(!x)throw new AssertionError("Aron "+checks);checks++;}
 public static void main(String[] args)throws Exception{
  var bank=new CorrectedAronPlateBank();long b=1L<<34;
  ok(bank.size(b)==0&&bank.percent(b)==20);ok(!bank.positive(b));ok(bank.positive(b+1));ok(bank.percent(b+1)==32&&bank.size(b+1)==1);
  ok(!bank.positive(b+2));ok(!bank.positive(b+80));ok(!bank.positive(b+81));ok(bank.positive(b+82));ok(bank.size(b+82)==2);
  ok(!bank.positive(b+162));ok(bank.size(b+162)==2);ok(!bank.consume(b+162,20));ok(bank.consume(b+162,32));ok(bank.size(b+162)==1);ok(bank.consume(b+162,32));ok(bank.percent(b+162)==20&&bank.size(b+162)==0);
  ok(!bank.positive(b+161));ok(bank.percent(b+161)==0);
  ok(!bank.positive(b+170));ok(bank.positive(b+171));ok(bank.size(b+370)==1);ok(bank.size(b+371)==0);ok(bank.percent(b+371)==20);
  ok(!bank.positive(b+372));bank.clear();ok(!bank.positive(b+373));ok(bank.positive(b+374));bank.clear();ok(bank.percent(b+374)==20);
  float[] incoming={0f,.00001f,.1f,1f,7.333f,20f,100f,2048f,2049f,Float.POSITIVE_INFINITY};
  for(float stock:incoming)for(int pct:new int[]{20,32}){
   int units=NativeAronIronBrace.units(stock);float out=NativeCorrectedAronIronBrace.reduced(stock,pct);ok(out==NativeAronIronBrace.conservative(stock,units<=0?0:(int)((long)units*pct/100)));
  }
  ok(NativeCorrectedAronIronBrace.reduced(10,0)==10);ok(NativeCorrectedAronIronBrace.reduced(10,25)==10);ok(NativeCorrectedAronIronBrace.reduced(10,20)==8);ok(NativeCorrectedAronIronBrace.reduced(10,32)>6.79f&&NativeCorrectedAronIronBrace.reduced(10,32)<6.81f);
  Path root=Files.createTempDirectory("corrected-aron-ledger-");try{
   var world=new UUID(0,1);var owner=new UUID(0,2);var specimen=new UUID(0,3);var next=new UUID(0,4);var lane=CorrectedAronCooldownLedger.Lane.BRACE;Path f=root.resolve("cooldowns");
   var ledger=CorrectedAronCooldownLedger.open(f,world,true);ok(ledger.ready(owner,lane,b));var r=ledger.reserve(owner,specimen,lane,b);ok(r!=null&&r.until()==b+240&&ledger.retains(r,b));ok(!ledger.ready(owner,lane,b+239));ok(ledger.reserve(owner,next,lane,b+239)==null);
   ledger=CorrectedAronCooldownLedger.open(f,world,false);ok(ledger.retains(r,b+239));ok(ledger.ready(owner,lane,b+240));ok(!ledger.retains(r,b+240));ok(ledger.reserve(owner,next,lane,b+240)!=null);ok(!ledger.ready(owner,lane,b+239));ok(!ledger.retains(r,b+240));
   try{CorrectedAronCooldownLedger.open(f,new UUID(0,5),false);throw new AssertionError("foreign world");}catch(java.io.IOException denied){checks++;}
  }finally{try(var walk=Files.walk(root)){for(Path p:walk.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
  var off=NativeCorrectedAronIronBrace.candidateOnly(false,null,null,null,null,null,null,null,null,null);ok(off.cast(null,NativeCorrectedAronIronBrace.Step.START,0)==NativeCorrectedAronIronBrace.State.OFF);ok(off.beforeNativeAbsorption(null,10,0)==10);
  System.out.println("Corrected Aron native candidate checks="+checks+"; exact plate/brace math and saved cooldown; OFF, no native actor/effects");
 }
}
