package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeZoruaMirageTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  var slash=NativeZoruaMirage.Skill.NIGHT_SLASH;var swipe=NativeZoruaMirage.Skill.SHADOW_SWIPE;var reversal=NativeZoruaMirage.Skill.REVERSAL;
  ok(slash.cast==4&&slash.range==3&&NativeZoruaMirage.percent(slash,true,false)==140&&NativeZoruaMirage.percent(slash,false,true)==115);
  ok(swipe.pct==120&&NativeZoruaMirage.percent(reversal,false,true)==175&&NativeZoruaMirage.percent(reversal,true,false)==145);
  var at=new V(0,0,0);ok(NativeZoruaMirage.rear(new V(0,0,-1),at,0)&&!NativeZoruaMirage.rear(new V(0,0,1),at,0)&&!NativeZoruaMirage.rear(new V(0,0,0),at,0));
  ok(NativeZoruaMirage.wedge(at,new V(0,0,3),0,30)&&!NativeZoruaMirage.wedge(at,new V(2,0,2),0,30)&&NativeZoruaMirage.wedge(at,new V(2,0,2),0,60));
  ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F031_SHADOW_SWIPE,15,40)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F031_SHADOW_SWIPE,15,20));
  var pos=new TideSlidePolicy.V(0,80,0);var b=new TideSlidePolicy.Box(-.3,80,-.3,.3,81.8,.3);var leash=new TideSlidePolicy.Box(-8,79,-8,8,90,8);
  TideSlidePolicy.Ground g=new TideSlidePolicy.Ground(){public boolean loaded(int x,int z){return true;}public boolean drySupport(int x,int y,int z){return true;}public boolean dryAir(int x,int y,int z){return true;}public boolean collisionFree(TideSlidePolicy.Box q){return true;}};
  ok(NativeDiglettBurrow.zoruaSweep(pos,b,leash,new TideSlidePolicy.V(4,80,0),g).distance()==4&&NativeDiglettBurrow.sweep(pos,b,leash,new TideSlidePolicy.V(4,80,0),g)==null&&NativeDiglettBurrow.zoruaSweep(pos,b,leash,new TideSlidePolicy.V(4.1,80,0),g)==null);
  var dir=Files.createTempDirectory("origins-f031-");var p=dir.resolve("cooldown");var world=UUID.randomUUID();var owner=UUID.randomUUID();var root=UUID.randomUUID();long t=(1L<<33)+14;
  try{var l=ZoruaCooldownLedger.open(p,world,true);var r=l.reserve(owner,root,ZoruaCooldownLedger.Lane.ILLUSION,t);ok(r!=null&&l.retains(r,t));var restored=ZoruaCooldownLedger.open(p,world,false);ok(!restored.ready(owner,ZoruaCooldownLedger.Lane.ILLUSION,t+179)&&restored.ready(owner,ZoruaCooldownLedger.Lane.ILLUSION,t+180)&&restored.ready(owner,ZoruaCooldownLedger.Lane.FALSE_TRAIL,t));}
  finally{Files.deleteIfExists(p);Files.deleteIfExists(dir.resolve("cooldown.lock"));Files.deleteIfExists(dir);}
  System.out.println("PASS F031 five native coefficients, rear/wedge, exact slow, separately bounded four-block path and persisted Illusion ICD; no activation");
 }
}
