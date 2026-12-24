package origins.partybond.root;
import java.util.UUID;
final class CorrectedClassGuardChoiceTest{
 private static int checks;
 private static void ok(boolean b){if(!b)throw new AssertionError("guard choice "+checks);checks++;}
 private static Stage33ClassGuardBank.Head c(int pct,boolean front,boolean ground){return new Stage33ClassGuardBank.Head(null,new Object(),pct,40,front,ground);}
 private static Stage33GuardianGuardBank.Head g(Stage33GuardianGuardBank.Kind k){return new Stage33GuardianGuardBank.Head(null,k,new Object(),40,Stage33GuardianTalentPlan.base());}
 public static void main(String[] a){
  ok(CorrectedClassGuardChoice.select(null,null,true,true,false)==CorrectedClassGuardChoice.Choice.NONE);
  ok(CorrectedClassGuardChoice.select(c(12,false,false),g(Stage33GuardianGuardBank.Kind.BRACE),true,true,false)==CorrectedClassGuardChoice.Choice.GUARDIAN);
  ok(CorrectedClassGuardChoice.select(c(12,false,false),g(Stage33GuardianGuardBank.Kind.LINE),false,true,false)==CorrectedClassGuardChoice.Choice.CLASS);
  ok(CorrectedClassGuardChoice.select(c(12,true,false),g(Stage33GuardianGuardBank.Kind.LINE),false,true,false)==CorrectedClassGuardChoice.Choice.NONE);
  ok(CorrectedClassGuardChoice.select(c(8,false,true),g(Stage33GuardianGuardBank.Kind.LINK),true,false,false)==CorrectedClassGuardChoice.Choice.GUARDIAN);
  ok(CorrectedClassGuardChoice.select(c(5,false,true),g(Stage33GuardianGuardBank.Kind.BRACE),true,false,true)==CorrectedClassGuardChoice.Choice.NONE);
  ok(CorrectedClassGuardChoice.select(c(10,false,false),g(Stage33GuardianGuardBank.Kind.BRACE),true,true,true)==CorrectedClassGuardChoice.Choice.CLASS);
  ok(CorrectedClassGuardChoice.select(c(30,false,false),null,true,true,false)==CorrectedClassGuardChoice.Choice.NONE);
  var world=new Object();var actor=new Object();var session=new Object();var life=new Object();var owner=UUID.randomUUID();
  var seat=new Stage33ClassGuardBank.Seat(owner,owner,world,actor,session,life,actor,session,life,new Object(),new Object(),null,null,null);
  var guardianSeat=new Stage33GuardianGuardBank.Seat(seat,new Object());
  var ordinary=new Stage33ClassGuardBank(true,world,new Stage33ClassGuardBank.Authority(){public boolean current(Stage33ClassGuardBank.Seat s,int t){return s==seat;} public boolean exclusive(Stage33ClassGuardBank.Seat s,int t){return s==seat;}});
  var guardian=new Stage33GuardianGuardBank(true,world,new Stage33GuardianGuardBank.Authority(){public boolean exact(Stage33GuardianGuardBank.Seat s,int t){return s==guardianSeat;}public boolean exclusive(Stage33GuardianGuardBank.Seat s,int t){return s==guardianSeat;}});
  ok(ordinary.install(seat,new Object(),30,0)==Stage33ClassGuardBank.Install.REFUSED); // F025 never aliases generic class bank
  ok(ordinary.install(seat,new Object(),12,0)==Stage33ClassGuardBank.Install.APPLIED);
  var first=ordinary.exact(seat,0);var second=guardian.install(guardianSeat,Stage33GuardianGuardBank.Kind.LINE,new Object(),0);
  ok(first!=null&&second!=null&&CorrectedClassGuardChoice.select(first,second,true,true,false)==CorrectedClassGuardChoice.Choice.GUARDIAN);
  var gHit=new Stage33GuardianGuardBank.Attack(UUID.randomUUID(),new Object(),guardianSeat,1);var gDebit=guardian.debit(gHit,20);
  ok(gDebit!=null&&gDebit.remainder()==15&&guardian.finish(gDebit,gHit)&&ordinary.exact(seat,1)==first&&guardian.current(guardianSeat,1)==second);
  ok(CorrectedClassGuardChoice.select(first,second,false,true,false)==CorrectedClassGuardChoice.Choice.CLASS);
  var cHit=new Stage33ClassGuardBank.Attack(UUID.randomUUID(),new Object(),seat,2);var cDebit=ordinary.debit(cHit,20);
  ok(cDebit!=null&&Math.abs(cDebit.remainder()-17.6)<1e-5&&ordinary.finish(cDebit,cHit)&&ordinary.exact(seat,2)==null&&guardian.current(guardianSeat,2)==second);
  System.out.println("Existing class/Guardian guard arbitration checks="+checks+"; detached actual two-bank one-use arbitration, no native actor");
 }
}
