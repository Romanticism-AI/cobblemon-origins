package origins.partybond.root;
import java.nio.file.Files;
import java.io.IOException;
import java.util.*;
import static origins.partybond.root.PidgeyKeenEye.*;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
/** Detached new selectable Guardian root native math, scheduler isolation and separate durable cooldown namespace. */
public final class CorrectedGuardianRootNativeTest{
 static int checks;
 static void ok(boolean x){checks++;if(!x)throw new AssertionError("check "+checks);}
 interface Try{void run()throws IOException;}
 static void refused(Try a)throws Exception{try{a.run();throw new AssertionError("unexpected authority admission");}catch(IOException expected){checks++;}}
 static void route(Skill k,Skill reserved){var scope=new Scope(new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),UUID.randomUUID(),UUID.randomUUID(),k.family,k.role,new Object());var exact=new Request(UUID.randomUUID(),new Object(),k,Direction.NONE);var old=new Request(UUID.randomUUID(),new Object(),reserved,Direction.NONE);ok(exact.valid(scope));ok(!old.valid(scope));}
 public static void main(String[] args)throws Exception{
  var t=NativeCorrectedTurtwigRazorLeaf.candidateOnly(false,null,null,null,null,null,null,null,null,null);
  ok(t.cast(new Object(),1,NativeCorrectedTurtwigRazorLeaf.Step.AIM).state()==NativeCorrectedTurtwigRazorLeaf.State.OFF);
  ok(NativeCorrectedTurtwigRazorLeaf.CAST==4&&NativeCorrectedTurtwigRazorLeaf.CD==100&&NativeCorrectedTurtwigRazorLeaf.nominal(1000)==880);
  var p=new V(0,1,0);var f=new V(1,0,0);
  ok(NativeCorrectedTurtwigRazorLeaf.contact(p,f,new Body(new V(2,.8,.69),new V(3,1.2,.8)))!=null);
  ok(NativeCorrectedTurtwigRazorLeaf.contact(p,f,new Body(new V(2,.8,.71),new V(3,1.2,.8)))==null);
  ok(NativeCorrectedTurtwigRazorLeaf.contact(p,f,new Body(new V(6.001,.8,0),new V(7,1.2,.4)))==null);
  var d=NativeCorrectedDwebbleRubbleFan.candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
  ok(d.cast(new Object(),1,NativeCorrectedDwebbleRubbleFan.Step.AIM).state()==NativeCorrectedDwebbleRubbleFan.State.OFF);
  ok(NativeCorrectedDwebbleRubbleFan.CAST==8&&NativeCorrectedDwebbleRubbleFan.CD==180&&NativeCorrectedDwebbleRubbleFan.nominal(1000)==1100);
  var origin=new V(0,0,0);ok(NativeCorrectedDwebbleRubbleFan.cone(origin,new V(0,0,4),0,1));ok(!NativeCorrectedDwebbleRubbleFan.cone(origin,new V(0,0,4.01),0,1));ok(!NativeCorrectedDwebbleRubbleFan.cone(origin,new V(3,0,1),0,1));
  var normal=NativeCorrectedDwebbleRubbleFan.Kind.NORMAL;var elite=NativeCorrectedDwebbleRubbleFan.Kind.ELITE;var boss=NativeCorrectedDwebbleRubbleFan.Kind.BOSS;
  ok(NativeCorrectedDwebbleRubbleFan.slow(normal)==25&&NativeCorrectedDwebbleRubbleFan.duration(normal)==40);
  ok(NativeCorrectedDwebbleRubbleFan.slow(elite)==10&&NativeCorrectedDwebbleRubbleFan.duration(elite)==20);ok(NativeCorrectedDwebbleRubbleFan.slow(boss)==0);
  route(Skill.CORRECTED_TURTWIG_RAZOR_LEAF,Skill.GUARDIAN_RAZOR_LEAF);route(Skill.CORRECTED_DWEBBLE_RUBBLE_FAN,Skill.GUARDIAN_RUBBLE_FAN);
  var dir=Files.createTempDirectory("origins-corrected-guardian-native-");try{
   var world=UUID.randomUUID();var owner=UUID.randomUUID();var mon=UUID.randomUUID();long now=(1L<<33)+7;
   var p1=dir.resolve("razor");var p2=dir.resolve("rubble");
   var l1=CorrectedTurtwigRazorCooldownLedger.open(p1,world,true);var l2=CorrectedDwebbleRubbleCooldownLedger.open(p2,world,true);
   var razor=CorrectedTurtwigRazorCooldownLedger.Lane.RAZOR;var rubble=CorrectedDwebbleRubbleCooldownLedger.Lane.FAN;
   ok(l1.reserve(owner,mon,razor,now).until()==now+100);ok(l2.reserve(owner,mon,rubble,now).until()==now+180);
   ok(!CorrectedTurtwigRazorCooldownLedger.open(p1,world,false).ready(owner,razor,now+99));
   ok(!CorrectedDwebbleRubbleCooldownLedger.open(p2,world,false).ready(owner,rubble,now+179));
   refused(()->TurtwigRazorCooldownLedger.open(p1,world,false));refused(()->DwebbleRubbleCooldownLedger.open(p2,world,false));
   refused(()->CorrectedTurtwigRazorCooldownLedger.open(p2,world,false));refused(()->CorrectedDwebbleRubbleCooldownLedger.open(p1,world,false));
   refused(()->CorrectedTurtwigRazorCooldownLedger.open(p1,UUID.randomUUID(),false));
   Files.delete(p1.resolveSibling("razor.lock"));refused(()->CorrectedTurtwigRazorCooldownLedger.open(p1,world,false));ok(!Files.exists(p1.resolveSibling("razor.lock")));
  }finally{try(var files=Files.list(dir)){for(var x:files.toList())Files.deleteIfExists(x);}Files.delete(dir);}
  System.out.println("PASS selected Guardian F061/F069 independent native candidates, saved-world cooldown and reserved-lane refusal checks="+checks+"; deployment OFF");
 }
}
