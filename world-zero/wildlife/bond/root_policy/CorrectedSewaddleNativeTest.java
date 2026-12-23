package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Files;
import java.util.UUID;
import static origins.partybond.root.NativeCorrectedSewaddleThreadGuard.*;
public final class CorrectedSewaddleNativeTest {
 private static int checks;private static void ok(boolean v){checks++;if(!v)throw new AssertionError("check "+checks);}
 public static void main(String[] args)throws Exception{
  var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
  ok(off.cast(new Object(),Step.AIM,1)==State.OFF&&off.cast(new Object(),Step.FINISH,5)==State.OFF);
  ok(CAST==4&&DURATION==80&&CD==160);
  var bank=new CorrectedSewaddleThreadBank(false,null,null);
  ok(!bank.available(null,0)&&bank.install(null,null,null,null,0)==null&&bank.debit(null,10,20,0)==null);
  ok(!bank.finish(null,null,0));
  for(float stock:new float[]{1,5,10,30,100,123.125f})for(float max:new float[]{6,20,50,100,255}){
   double exact=(double)stock-Math.min((double)stock*.22,(double)max*.07);
   float out=CorrectedSewaddleThreadBank.reduced(stock,max);
   ok(out<=stock&&out>=exact&&out-exact<=Math.ulp(out));
  }
  ok(CorrectedSewaddleThreadBank.reduced(0,20)==0);
  ok(CorrectedSewaddleThreadBank.reduced(5,0)==5);
  ok(Float.isNaN(CorrectedSewaddleThreadBank.reduced(Float.NaN,20)));
  try{PrivateNativeMitigationCoordinator.correctedThreadGuard(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){checks++;}
  var dir=Files.createTempDirectory("origins-threadguard-cd");try{
   var world=UUID.randomUUID();var owner=UUID.randomUUID();var mon=UUID.randomUUID();long tick=(1L<<33)+32;
   var path=dir.resolve("sewaddle");var ledger=CorrectedSewaddleThreadCooldownLedger.open(path,world,true);var lane=CorrectedSewaddleThreadCooldownLedger.Lane.THREAD;
   ok(ledger.reserve(owner,mon,lane,tick).until()==tick+160);var reopened=CorrectedSewaddleThreadCooldownLedger.open(path,world,false);ok(!reopened.ready(owner,lane,tick+159));ok(reopened.reserve(owner,UUID.randomUUID(),lane,tick+160)!=null);
   try{CorrectedDuskullCooldownLedger.open(path,world,false);throw new AssertionError();}catch(IOException expected){checks++;}
   Files.delete(path.resolveSibling("sewaddle.lock"));try{CorrectedSewaddleThreadCooldownLedger.open(path,world,false);throw new AssertionError();}catch(IOException expected){checks++;}
  }finally{try(var list=Files.list(dir)){for(var p:list.toList())Files.deleteIfExists(p);}Files.delete(dir);}
  System.out.println("PASS F055 selected Guardian Thread Guard typed native candidate, exact capped math and saved cooldown checks="+checks+"; OFF, no actual ally hit");
 }
}
