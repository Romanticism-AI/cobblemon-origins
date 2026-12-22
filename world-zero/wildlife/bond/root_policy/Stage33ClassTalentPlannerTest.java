package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
import static origins.partybond.root.Stage33ClassTalentPlanner.*;
final class Stage33ClassTalentPlannerTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  byte[] raw=Files.readAllBytes(Path.of(args[0]));var planner=exact(raw);ok(planner.catalog().size()==90);
  var all=EnumSet.allOf(Fact.class);int active=0,historical=0;
  for(var n:planner.catalog()){
   var choices=new ArrayList<>(Collections.nCopies(9,0));choices.set(n.level()-2,n.branch());
   var found=evaluate(n.role(),choices,n.skill(),all);
   if(n.kind()==Kind.HISTORICAL){historical++;ok(found.isEmpty());}
   else{active++;ok(found.size()==1&&found.getFirst().equals(n));var missing=EnumSet.allOf(Fact.class);missing.remove(n.needs().iterator().next());ok(evaluate(n.role(),choices,n.skill(),missing).isEmpty());}
  }
  ok(active==80&&historical==10);
  var priest=List.of(1,1,0,0,1,0,0,1,1);var fact=NativeStage33PriestAid.facts(3,20,true);var p=evaluate(5,priest,Skill.AID,fact);
  ok(magnitude(p,Kind.HEAL_H)==16&&magnitude(p,Kind.GUARD_ALLY)==10&&magnitude(p,Kind.RINSE)==0);
  var early=evaluate(5,priest,Skill.AID,NativeStage33PriestAid.facts(3,20,false));ok(magnitude(early,Kind.HEAL_H)==12&&magnitude(early,Kind.GUARD_ALLY)==0);
  ok(healMilli(75,16,10000,5000)==5000&&healMilli(75,16,10000,20000)==9100&&healMilli(75,16,10000,20000,1200)==10192&&healMilli(75,16,10000,8000,1200)==8000&&healMilli(75,16,10000,20000,1201)==0&&recovery(10,16)==4&&windup(4,2)==3);
  ok(NativeStage33PriestAid.candidateOnly(false,null,null,null,null,null,null,null,null,null).cast(new Object(),0,NativeStage33PriestAid.Step.AIM).state()==NativeStage33PriestAid.State.OFF);
  raw[0]^=1;try{exact(raw);throw new AssertionError();}catch(IllegalArgumentException expected){}
  System.out.println("PASS exact90 talent branches, 80 class-effect descriptors/10 historical only, individual fact necessity and strongest per kind");
 }
}
