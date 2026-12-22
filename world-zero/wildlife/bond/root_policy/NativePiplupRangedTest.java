package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativePiplupRangedTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  var bubble=NativePiplupRanged.Skill.BUBBLE;var peck=NativePiplupRanged.Skill.PECK;var breaker=NativePiplupRanged.Skill.BREAKER;var brine=NativePiplupRanged.Skill.BRINE;
  ok(bubble.cast==5&&bubble.range==14&&bubble.pct==105&&peck.cast==6&&peck.range==15&&breaker.cast==9&&breaker.pct==120&&brine.cast==10);
  ok(NativePiplupRanged.percent(peck,true,100,100)==145&&NativePiplupRanged.percent(peck,false,100,100)==125&&NativePiplupRanged.percent(brine,false,39.99f,100)==175&&NativePiplupRanged.percent(brine,true,40,100)==145);
  var n=NativePiplupRanged.Kind.NORMAL;var e=NativePiplupRanged.Kind.ELITE;var b=NativePiplupRanged.Kind.BOSS;
  ok(NativePiplupRanged.slow(n)==15&&NativePiplupRanged.duration(n)==40&&NativePiplupRanged.slow(e)==8&&NativePiplupRanged.duration(e)==20&&NativePiplupRanged.slow(b)==0);
  ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F017_BUBBLE_BEAM,15,40)&&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F017_BUBBLE_BEAM,8,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F017_BUBBLE_BEAM,15,20));
  var eye=new V(0,0,0);ok(NativePiplupRanged.cone(eye,new V(0,0,8),0)&&NativePiplupRanged.cone(eye,new V(3,0,6),0)&&!NativePiplupRanged.cone(eye,new V(4,0,6),0));
  var dir=Files.createTempDirectory("origins-f017-");var p=dir.resolve("cooldown");var world=UUID.randomUUID();var owner=UUID.randomUUID();var root=UUID.randomUUID();long t=(1L<<33)+14;
  try{var l=PiplupCooldownLedger.open(p,world,true);var r=l.reserve(owner,root,PiplupCooldownLedger.Lane.SLIDE,t);ok(r!=null&&l.retains(r,t));var restored=PiplupCooldownLedger.open(p,world,false);ok(!restored.ready(owner,PiplupCooldownLedger.Lane.SLIDE,t+259)&&restored.ready(owner,PiplupCooldownLedger.Lane.SLIDE,t+260)&&restored.ready(owner,PiplupCooldownLedger.Lane.SURE_FOOTED,t));}
  finally{Files.deleteIfExists(p);Files.deleteIfExists(dir.resolve("cooldown.lock"));Files.deleteIfExists(dir);}
  System.out.println("PASS F017 four native coefficients, Brine exact below40, scoped landing bonus, cone/slow, durable slide clock; no activation");
 }
}
