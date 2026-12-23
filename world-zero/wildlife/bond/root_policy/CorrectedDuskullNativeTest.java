package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Files;
import java.util.UUID;
import static origins.partybond.root.NativeCorrectedDuskullGaze.*;
public final class CorrectedDuskullNativeTest{
 private static int checks;private static void ok(boolean b){checks++;if(!b)throw new AssertionError("check "+checks);}
 public static void main(String[] args)throws Exception{
  var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
  ok(off.cast(new Object(),Ability.GAZE,Step.AIM,1)==State.OFF);
  ok(off.cast(new Object(),Ability.GRAVE,Step.AIM,1)==State.OFF);
  ok(off.beforeNativeAbsorption(null,8,1)==8&&!off.afterNativeDamage(null,1));
  ok(nominal(1000)==850&&nominal(0)==0&&nominal(1_000_001)==0);
  ok(Ability.GAZE.cast==5&&Ability.GRAVE.cast==9);
  ok(defense(true,true,true)==18&&!usesFrisk(true,true,true));
  ok(defense(false,true,true)==10&&!usesFrisk(false,true,true));
  ok(defense(true,false,true)==12&&usesFrisk(true,false,true));
  ok(defense(true,false,false)==0&&!usesFrisk(true,false,false));
  ok(defense(false,false,true)==0);
  ok(reduced(10,18)>=8.2&&reduced(10,18)<8.200001);
  ok(reduced(10,12)>=8.8&&reduced(10,12)<8.800001);
  ok(reduced(10,10)==9&&reduced(10,0)==10&&reduced(10,19)==10);
  try{PrivateNativeMitigationCoordinator.correctedDuskull(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){checks++;}
  var dir=Files.createTempDirectory("origins-corrected-duskull-");
  try{
   var w=UUID.randomUUID();var u=UUID.randomUUID();var mon=UUID.randomUUID();long now=(1L<<33)+9;
   var path=dir.resolve("duskull");var ledger=CorrectedDuskullCooldownLedger.open(path,w,true);
   var gaze=CorrectedDuskullCooldownLedger.Lane.GAZE;var grave=CorrectedDuskullCooldownLedger.Lane.GRAVE;var frisk=CorrectedDuskullCooldownLedger.Lane.FRISK;
   ok(ledger.reserve(u,mon,gaze,now).until()==now+120);
   ok(ledger.reserve(u,mon,grave,now).until()==now+360);
   ok(ledger.reserve(u,mon,frisk,now).until()==now+160);
   var reopened=CorrectedDuskullCooldownLedger.open(path,w,false);
   ok(!reopened.ready(u,gaze,now+119));ok(reopened.ready(u,gaze,now+120));ok(!reopened.ready(u,frisk,now+120));ok(!reopened.ready(u,grave,now+120));
   ok(reopened.reserve(u,UUID.randomUUID(),gaze,now+120)!=null);
   try{CorrectedTurtwigRazorCooldownLedger.open(path,w,false);throw new AssertionError();}catch(IOException expected){checks++;}
   Files.delete(path.resolveSibling("duskull.lock"));
   try{CorrectedDuskullCooldownLedger.open(path,w,false);throw new AssertionError();}catch(IOException expected){checks++;}
   ok(!Files.exists(path.resolveSibling("duskull.lock")));
  }finally{try(var files=Files.list(dir)){for(var x:files.toList())Files.deleteIfExists(x);}Files.delete(dir);}
  System.out.println("PASS F041 selected Guardian Gaze/Grave/Frisk independently typed native candidate, exclusive mitigation and saved cooldown checks="+checks+"; OFF");
 }
}
