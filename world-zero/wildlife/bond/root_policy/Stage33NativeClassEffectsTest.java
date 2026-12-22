package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
import net.minecraft.*;
final class Stage33NativeClassEffectsTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();
  ok(Stage33ClassGearProof.exact(null,null,null)==null);
  for(int pct:new int[]{8,10,12,14,15,16}){
   var a=new class_1324(class_5134.field_23719,x->{});a.method_6192(.3);
   var foreign=new class_1322(class_2960.method_60654("origins_private:class_pace_fixture"),.5,class_1322.class_1323.field_6331);a.method_26837(foreign);
   var before=a.method_26839();double v=a.method_6194();var applied=NativeStage33ClassPace.add(a,pct);
   ok(applied.result()==NativeStage33ClassPace.Result.APPLIED&&Math.abs(a.method_6194()-v*(100+pct)/100.0)<1e-12&&a.method_26839().equals(before)&&a.method_6199(foreign.comp_2447())==foreign);
   ok(NativeStage33ClassPace.add(a,pct).result()==NativeStage33ClassPace.Result.FOREIGN);
   ok(NativeStage33ClassPace.remove(applied.lease())==NativeStage33ClassPace.Result.REMOVED&&a.method_6194()==v);
  }
  var slow=new class_1293(class_1294.field_5909,120,1);var shortened=NativeStage33ClassRinse.shorter(slow,12);
  ok(shortened!=null&&slow.method_5584()==120&&shortened.method_5584()==108&&shortened.method_5578()==1);
  var hidden=new class_1293(class_1294.field_5909,40,2,false,true,true,slow);ok(NativeStage33ClassRinse.shorter(hidden,12)==null);
  var w=new Object();var bank=new Stage33ClassGuardBank(true,w,new Stage33ClassGuardBank.Authority(){public boolean current(Stage33ClassGuardBank.Seat s,int t){return true;}public boolean exclusive(Stage33ClassGuardBank.Seat s,int t){return true;}});
  var s=new Stage33ClassGuardBank.Seat(UUID.randomUUID(),UUID.randomUUID(),w,new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object());
  ok(bank.install(s,new Object(),10,0)==Stage33ClassGuardBank.Install.APPLIED);var old=bank.exact(s,0);
  ok(bank.install(s,new Object(),8,0)==Stage33ClassGuardBank.Install.KEPT&&old==bank.exact(s,0));var hit=new Stage33ClassGuardBank.Attack(UUID.randomUUID(),new Object(),s,1);var d=bank.debit(hit,10);ok(d!=null&&d.remainder()==9&&bank.finish(d,hit)&&bank.exact(s,1)==null&&bank.debit(hit,10)==null);
  ok(bank.install(s,new Object(),5,2,true,false)==Stage33ClassGuardBank.Install.APPLIED&&bank.exact(s,2).frontOnly()&&!bank.exact(s,2).groundedOnly());
  var zero=new PidgeyKeenEye.V(0,0,0);
  ok(NativeStage33ClassGuardDebit.front(0,zero,new PidgeyKeenEye.V(0,0,1)));
  ok(!NativeStage33ClassGuardDebit.front(0,zero,new PidgeyKeenEye.V(0,0,-1)));
  ok(!NativeStage33ClassGuardDebit.front(0,zero,new PidgeyKeenEye.V(1,0,0)));
  ok(NativeStage33ClassGuardDebit.front(90,zero,new PidgeyKeenEye.V(-1,0,0)));
  var front=NativeStage33ClassStrike.Skill.FRONT_GUARD;
  ok(front.role==1&&front.cast==6&&front.pct==90&&front.range==3&&PrivateNativeCombatInputGate.ClassSkill.WARRIOR_FRONT_GUARD.strike==front);
  var dir=Files.createTempDirectory("origins-class-cooldown-");var file=dir.resolve("ledger");var owner=UUID.randomUUID();var world=UUID.randomUUID();long now=(1L<<33)+4;
  try{var l=Stage33ClassCooldownLedger.open(file,world,true);var r=l.reserve(owner,Stage33ClassCooldownLedger.Lane.AID,now);ok(r!=null&&l.retains(r,now));
   var reopened=Stage33ClassCooldownLedger.open(file,world,false);ok(!reopened.ready(owner,Stage33ClassCooldownLedger.Lane.AID,now+139)&&reopened.ready(owner,Stage33ClassCooldownLedger.Lane.AID,now+140)&&reopened.ready(owner,Stage33ClassCooldownLedger.Lane.BURST,now));
   var recovery=reopened.reserveRecovery(owner,4,now+1);ok(recovery!=null&&recovery.until()==now+5);
   var again=Stage33ClassCooldownLedger.open(file,world,false);ok(!again.ready(owner,Stage33ClassCooldownLedger.Lane.RECOVERY,now+4)&&again.ready(owner,Stage33ClassCooldownLedger.Lane.RECOVERY,now+5));ok(again.reserveRecovery(owner,3,now+5)==null&&again.reserveRecovery(owner,17,now+5)==null);
  }finally{Files.deleteIfExists(file);Files.deleteIfExists(dir.resolve("ledger.lock"));Files.deleteIfExists(dir);}
  var inci=NativeStage33ClassStrike.Skill.INCISION;var aim=NativeStage33ClassStrike.Skill.AIM;var burst=NativeStage33ClassStrike.Skill.BURST;
  ok(inci.role==2&&inci.cast==4&&inci.pct==100&&inci.range==2.6&&aim.role==3&&aim.cast==7&&aim.pct==110&&aim.min==4&&burst.role==4&&burst.cast==8&&burst.pct==95);
  ok(PrivateNativeCombatInputGate.ClassSkill.ROGUE_INCISION.strike==inci&&PrivateNativeCombatInputGate.ClassSkill.HUNTER_AIM.strike==aim&&PrivateNativeCombatInputGate.ClassSkill.MAGE_BURST.strike==burst);
  System.out.println("PASS actual native class pace attribute positive ratios/serialization, hidden-slow refusal, strongest one-hit guard and saved class cooldown");
 }
}
