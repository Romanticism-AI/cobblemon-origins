package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeStarlyFlocklineTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  var gust=NativeStarlyFlockline.Skill.GUST;var dive=NativeStarlyFlockline.Skill.DIVE;var horizon=NativeStarlyFlockline.Skill.HORIZON;
  ok(gust.cast==5&&gust.range==14&&NativeStarlyFlockline.percent(gust,64,true,false)==123&&NativeStarlyFlockline.percent(gust,63.99,true,false)==105);
  ok(NativeStarlyFlockline.percent(dive,36,false,true)==122&&NativeStarlyFlockline.percent(dive,36,true,false)==110);
  ok(NativeStarlyFlockline.percent(horizon,121,false,false)==170&&NativeStarlyFlockline.percent(horizon,120.99,false,false)==155);
  var eye=new V(0,0,0);ok(!NativeStarlyFlockline.crossfire(eye,new V(0,0,7),0));
  ok(NativeStarlyFlockline.crossfire(eye,new V(3,0,6),0)&&NativeStarlyFlockline.crossfire(eye,new V(-3,0,6),0)&&!NativeStarlyFlockline.crossfire(eye,new V(3,0,8),0));
  var lane=new DreepyDriftline.Lane(eye,new V(0,0,12),.8);
  ok(DreepyLaneContact.starlyDiveContact(lane,new V(.75,-.1,7),new V(.79,.1,8))!=null&&DreepyLaneContact.starlyDiveContact(lane,new V(.81,-.1,7),new V(.85,.1,8))==null);
  var dir=Files.createTempDirectory("origins-f027-");var p=dir.resolve("cooldown");var world=UUID.randomUUID();var owner=UUID.randomUUID();var root=UUID.randomUUID();long t=(1L<<33)+14;
  try{var l=StarlyCooldownLedger.open(p,world,true);var r=l.reserve(owner,root,StarlyCooldownLedger.Lane.KEEN_EYE,t);ok(r!=null&&l.retains(r,t));var restored=StarlyCooldownLedger.open(p,world,false);ok(!restored.ready(owner,StarlyCooldownLedger.Lane.KEEN_EYE,t+179)&&restored.ready(owner,StarlyCooldownLedger.Lane.KEEN_EYE,t+180)&&restored.ready(owner,StarlyCooldownLedger.Lane.GUST,t));}
  finally{Files.deleteIfExists(p);Files.deleteIfExists(dir.resolve("cooldown.lock"));Files.deleteIfExists(dir);}
  System.out.println("PASS F027 five coefficients, distance threshold, double cone separation, 1.6 lane, saved Keen Eye ICD; no activation");
 }
}
