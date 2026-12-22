package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeSwinubScentlineTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  var scent=NativeSwinubScentline.Skill.SCENT;var probe=NativeSwinubScentline.Skill.PROBE;var spear=NativeSwinubScentline.Skill.SPEAR;var trail=NativeSwinubScentline.Skill.TRAIL;
  ok(scent.cast==5&&scent.range==12&&scent.pct==70&&spear.cast==10&&NativeSwinubScentline.percent(spear,true,true)==170&&NativeSwinubScentline.percent(spear,false,true)==150);
  ok(NativeSwinubScentline.percent(probe,true,true)==117&&NativeSwinubScentline.percent(probe,false,true)==105&&NativeSwinubScentline.percent(probe,true,false)==105&&trail.pct==95);
  var n=NativeSwinubScentline.Kind.NORMAL;var e=NativeSwinubScentline.Kind.ELITE;var b=NativeSwinubScentline.Kind.BOSS;
  ok(NativeSwinubScentline.slow(n)==20&&NativeSwinubScentline.duration(n)==40&&NativeSwinubScentline.slow(e)==8&&NativeSwinubScentline.duration(e)==20&&NativeSwinubScentline.slow(b)==0);
  var eye=new V(0,0,0);ok(NativeSwinubScentline.cone(eye,new V(0,0,6),0)&&!NativeSwinubScentline.cone(eye,new V(4,0,4),0)&&!NativeSwinubScentline.cone(eye,new V(0,0,-4),0));
  var lane=new DreepyDriftline.Lane(eye,new V(0,0,9),.7);
  ok(DreepyLaneContact.swinubProbeContact(lane,new V(.65,-.1,7),new V(.69,.1,8))!=null&&DreepyLaneContact.swinubProbeContact(lane,new V(.71,-.1,7),new V(.75,.1,8))==null);
  var cut=new DreepyDriftline.Lane(eye,new V(0,0,4),.75);
  ok(DreepyLaneContact.swinubTrailContact(cut,new V(.7,-.1,3),new V(.74,.1,4))!=null&&DreepyLaneContact.swinubTrailContact(cut,new V(.76,-.1,3),new V(.8,.1,4))==null);
  var dir=Files.createTempDirectory("origins-f028-");var p=dir.resolve("cooldown");var world=UUID.randomUUID();var owner=UUID.randomUUID();var root=UUID.randomUUID();long t=(1L<<33)+14;
  try{var l=SwinubCooldownLedger.open(p,world,true);var r=l.reserve(owner,root,SwinubCooldownLedger.Lane.SNOW_CLOAK,t);ok(r!=null&&l.retains(r,t));var restored=SwinubCooldownLedger.open(p,world,false);ok(!restored.ready(owner,SwinubCooldownLedger.Lane.SNOW_CLOAK,t+199)&&restored.ready(owner,SwinubCooldownLedger.Lane.SNOW_CLOAK,t+200)&&restored.ready(owner,SwinubCooldownLedger.Lane.SCENT,t));}
  finally{Files.deleteIfExists(p);Files.deleteIfExists(dir.resolve("cooldown.lock"));Files.deleteIfExists(dir);}
  System.out.println("PASS F028 five coefficients, marked target bonus, bounded slow, 1.4 probe/1.5 trail, saved Snow Cloak ICD; no activation");
 }
}
