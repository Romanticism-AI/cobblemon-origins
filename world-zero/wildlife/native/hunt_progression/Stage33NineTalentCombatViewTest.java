package origins.huntxp;
import java.nio.file.*;
import java.util.*;
import origins.nativeproof.FiftyOriginMarker;
final class Stage33NineTalentCombatViewTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 static UUID u(int n){return new UUID(0,n);}
 public static void main(String[] args)throws Exception{
  var book=new Stage33NineTalentBudget.Book(Files.readAllBytes(Path.of(args[0])));
  var base=FiftyHuntXpNativeTest.m(1,4,3,0,"EARNED");var after=new ArrayList<>(Stage33NineTalentBudget.EMPTY);after.set(0,1);
  var mark=new Stage33NineTalentBudget.Mark(new Stage33NineTalentBudget.Scope(base.owner(),base.world(),base.deployment(),u(3),u(10),base.stage(),base.geometry(),Stage33NineTalentBudget.TREE),
    new Stage33NineTalentBudget.Choice(base.role(),base.xp(),base.level(),base.revision(),Stage33NineTalentBudget.profileSha(base),1,101,2,1,Stage33NineTalentBudget.EMPTY,after));
  ok(Stage33NineTalentCombatView.lineage(base,mark,true,book));ok(!Stage33NineTalentCombatView.lineage(base,mark,false,book));
  var later=FiftyHuntXpNativeTest.m(4,6,5,1,"EARNED");ok(Stage33NineTalentCombatView.lineage(later,mark,true,book));
  ok(Stage33NineTalentCombatView.lineage(later,null,true,book));ok(!Stage33NineTalentCombatView.lineage(later,null,false,book));
  var raw=new Stage33NineTalentBudget.Mark(mark.scope(),new Stage33NineTalentBudget.Choice(base.role(),base.xp(),base.level(),base.revision(),"a".repeat(64),1,101,2,1,Stage33NineTalentBudget.EMPTY,after));
  ok(!Stage33NineTalentCombatView.lineage(base,raw,true,book));
  var spent=new FiftyHuntXpPersistentProfile(base.owner(),base.world(),base.deployment(),base.session(),base.claim(),base.terminal(),base.slot(),base.generation(),base.geometry(),base.stage(),base.packset(),base.policy(),base.realm(),base.role(),base.xp(),base.level(),1,List.of(1,0,0,0),base.milestones(),base.revision(),base.previousXp(),base.previousLevel(),1,base.outcome());
  ok(spent.valid()&&!Stage33NineTalentCombatView.lineage(spent,mark,true,book));
  var home=new FiftyOriginMarker(u(20),u(1),u(2),u(21),FiftyHuntXpPersistentProfile.GEOMETRY,FiftyHuntXpPersistentProfile.POLICY,FiftyHuntXpPersistentProfile.STAGE,FiftyHuntXpPersistentProfile.PACKSET,"HOME",1,0,0,1,0,List.of(0,0,0,0),1,100,"none","a".repeat(64));
  var first=new FiftyOriginMarker(home.owner(),home.deployment(),home.world(),home.session(),home.archive(),home.policy(),home.stage(),home.packset(),"CLASS",1,5,0,1,0,List.of(0,0,0,0),2,101,home.digest(),"b".repeat(64));
  var mouth=new FiftyOriginMarker(home.owner(),home.deployment(),home.world(),home.session(),home.archive(),home.policy(),home.stage(),home.packset(),"MOUTH",1,5,1,2,1,List.of(0,0,0,0),3,102,first.digest(),"c".repeat(64));
  var field=new FiftyOriginMarker(home.owner(),home.deployment(),home.world(),home.session(),home.archive(),home.policy(),home.stage(),home.packset(),"FIELD",1,5,2,2,1,List.of(0,0,0,0),4,103,mouth.digest(),"d".repeat(64));
  var paid=new FiftyOriginMarker(home.owner(),home.deployment(),home.world(),home.session(),home.archive(),home.policy(),home.stage(),home.packset(),"PAID",1,5,3,3,2,List.of(0,0,0,0),5,104,field.digest(),"e".repeat(64));
  ok(first.follows(home)&&mouth.follows(first)&&field.follows(mouth)&&paid.follows(field));
  ok(!Stage33OriginCombatView.originLineage(home,true,true,true)&&Stage33OriginCombatView.originLineage(first,true,true,true)&&Stage33OriginCombatView.originLineage(mouth,true,true,true)&&Stage33OriginCombatView.originLineage(field,true,true,true)&&Stage33OriginCombatView.originLineage(paid,true,true,true)&&!Stage33OriginCombatView.originLineage(paid,true,false,true));
  ok(!Stage33OriginCombatView.originLineage(mouth,false,true,true)&&!Stage33OriginCombatView.originLineage(mouth,true,false,true)&&!Stage33OriginCombatView.originLineage(mouth,true,true,false));
  ok(Stage33OriginCombatView.observe(null,null,null,null,null,null,null)==null);
  ok(Stage33NineTalentCombatView.observe(null,null,null,null,null,null,null,null,null)==null);
  System.out.println("PASS nine-choice current combat view detached earned advancement, historical choice retention, no legacy double-budget or false same revision");
 }
}
