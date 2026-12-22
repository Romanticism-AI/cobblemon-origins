package origins.partybond.root;
import java.util.*;
import java.nio.file.*;
final class Stage33GuardianNativeTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 static Stage33GuardianGuardBank.Seat seat(Object w,UUID donor,UUID recipient,Object p){
  var ds=new Object();var life=new Object();var other=recipient.equals(donor)?p:new Object();
  return new Stage33GuardianGuardBank.Seat(new Stage33ClassGuardBank.Seat(recipient,donor,w,other,other==p?ds:new Object(),other==p?life:new Object(),p,ds,life,new Object(),new Object(),new Object(),new Object(),new Object()),new Object());
 }
 public static void main(String[] args)throws Exception{
  var w=new Object();var own=UUID.randomUUID();var ally=UUID.randomUUID();var p=new Object();
  var bank=new Stage33GuardianGuardBank(true,w,new Stage33GuardianGuardBank.Authority(){public boolean exact(Stage33GuardianGuardBank.Seat s,int t){return true;}public boolean exclusive(Stage33GuardianGuardBank.Seat s,int t){return true;}});
  var self=seat(w,own,own,p);var link=seat(w,own,ally,p);
  ok(!bank.canInstall(self,Stage33GuardianGuardBank.Kind.LINK,0)&&!bank.canInstall(link,Stage33GuardianGuardBank.Kind.BRACE,0));
  var h=bank.install(self,Stage33GuardianGuardBank.Kind.BRACE,new Object(),0);ok(h!=null&&h.expires()==36&&!bank.canInstall(link,Stage33GuardianGuardBank.Kind.SHELTER,0));
  var a=new Stage33GuardianGuardBank.Attack(UUID.randomUUID(),new Object(),self,1);var debit=bank.debit(a,100);ok(debit!=null&&debit.remainder()==80&&bank.finish(debit,a)&&bank.current(self,1)==h&&bank.debit(a,100)==null);
  var b=new Stage33GuardianGuardBank.Attack(UUID.randomUUID(),new Object(),self,2);var d2=bank.debit(b,50);ok(d2!=null&&d2.remainder()==40&&bank.finish(d2,b)&&bank.current(self,2)==h);
  for(int i=3;i<36;i++)ok(bank.advance(i)&&bank.current(self,i)==h);
  ok(bank.advance(36)&&bank.current(self,36)==null);
  var l=bank.install(link,Stage33GuardianGuardBank.Kind.SHELTER,new Object(),36);ok(l!=null&&l.expires()==76&&Stage33GuardianGuardBank.reduce(100,l.kind())==85);
  var c=new Stage33GuardianGuardBank.Attack(UUID.randomUUID(),new Object(),link,37);var d3=bank.debit(c,100);ok(d3!=null&&bank.advance(38)&&bank.current(link,38)==null&&!bank.finish(d3,c));
  ok(Stage33GuardianGuardBank.Kind.LINE.frontal&&Stage33GuardianGuardBank.reduce(100,Stage33GuardianGuardBank.Kind.LINE)==75);
  for(var skill:NativeStage33GuardianAction.Skill.values())ok(skill.cast>=4&&skill.level>=1&&skill.level<=9);
  ok(NativeStage33GuardianAction.Skill.CHALLENGE.level==2&&NativeStage33GuardianAction.Skill.CHALLENGE.range==4&&PrivateNativeCombatInputGate.ClassSkill.GUARDIAN_CHALLENGE.guardian==NativeStage33GuardianAction.Skill.CHALLENGE);
  var plan=Stage33GuardianTalentPlan.project(10,List.of(1,2,1,1,1,2,1,1,1),NativeStage33GuardianAction.Skill.BRACE);
  ok(plan!=null&&plan.first()==500&&plan.guard()==8&&plan.recovery()==0&&plan.lease()==0);
  ok(Stage33GuardianTalentPlan.project(3,List.of(0,1,0,0,0,0,0,0,0),NativeStage33GuardianAction.Skill.LINK)==null);
  var fresh=new Stage33GuardianGuardBank(true,w,new Stage33GuardianGuardBank.Authority(){public boolean exact(Stage33GuardianGuardBank.Seat s,int t){return true;}public boolean exclusive(Stage33GuardianGuardBank.Seat s,int t){return true;}});
  var freshHead=fresh.install(self,Stage33GuardianGuardBank.Kind.BRACE,new Object(),plan,0);ok(freshHead!=null&&freshHead.expires()==44);
  var one=new Stage33GuardianGuardBank.Attack(UUID.randomUUID(),new Object(),self,1);var first=fresh.debit(one,100);ok(first!=null&&first.remainder()==75&&fresh.finish(first,one));
  var two=new Stage33GuardianGuardBank.Attack(UUID.randomUUID(),new Object(),self,2);var next=fresh.debit(two,100);ok(next!=null&&next.remainder()==80&&fresh.finish(next,two));
  var linkPlan=Stage33GuardianTalentPlan.project(10,List.of(1,2,1,1,1,2,1,1,1),NativeStage33GuardianAction.Skill.LINK);ok(linkPlan!=null&&linkPlan.first()==400&&linkPlan.guard()==8&&linkPlan.recovery()==2);
  var challenge=Stage33GuardianTalentPlan.project(10,List.of(2,1,2,2,1,1,1,2,2),NativeStage33GuardianAction.Skill.CHALLENGE);ok(challenge!=null&&challenge.lease()==8&&challenge.recovery()==3);
  var dir=Files.createTempDirectory("origins-guardian-cooldown");var file=dir.resolve("saved");var world=UUID.randomUUID();long tick=(1L<<33)+17;
  try{var ledger=Stage33ClassCooldownLedger.open(file,world,true);var r=ledger.reserve(own,Stage33ClassCooldownLedger.Lane.GUARDIAN_BRACE,tick);ok(r!=null&&ledger.retains(r,tick));ok(ledger.reserveGuardianRecovery(own,18,tick)==null&&ledger.reserveGuardianRecovery(own,21,tick)==null);
   var rec=ledger.reserveGuardianRecovery(own,19,tick);ok(rec!=null&&rec.until()==tick+19);var cut=ledger.settleGuardianRecovery(rec,3,tick);ok(cut!=null&&cut.until()==tick+16&&ledger.settleGuardianRecovery(rec,3,tick)==null&&ledger.settleGuardianRecovery(cut,2,tick)==null);var reopen=Stage33ClassCooldownLedger.open(file,world,false);ok(!reopen.ready(own,Stage33ClassCooldownLedger.Lane.GUARDIAN_RECOVERY,tick+15)&&reopen.ready(own,Stage33ClassCooldownLedger.Lane.GUARDIAN_RECOVERY,tick+16));ok(!reopen.ready(own,Stage33ClassCooldownLedger.Lane.GUARDIAN_BRACE,tick+159)&&reopen.ready(own,Stage33ClassCooldownLedger.Lane.GUARDIAN_BRACE,tick+160));}
  finally{Files.deleteIfExists(file);Files.deleteIfExists(dir.resolve("saved.lock"));Files.deleteIfExists(dir);}
  System.out.println("PASS corrected Guardian duration, distinct repeated hits, same-seat custody, expiry and durable class cooldown; no activation");
 }
}
