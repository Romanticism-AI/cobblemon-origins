package origins.partybond.root;
import static origins.partybond.root.NativeSouthernDashStrike.Skill;
import static origins.partybond.root.SouthernDashGeometry.*;
import static origins.partybond.root.PidgeyKeenEye.*;
final class NativeSouthernDashStrikeTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] arg)throws Exception{

  var a=new V(0,1,0);var b=new V(0,1,4);
  var target=new Body(new V(.5,0,1.5),new V(1,2,2.5));var c=closest(a,b,target);
  ok(c!=null&&Math.abs(c.horizontalSquared()-.25)<1e-12&&c.center().z()==1.5&&c.at().x()==.5);
  var ahead=closest(a,b,new Body(new V(-.2,0,5),new V(.2,2,6)));ok(ahead!=null&&ahead.horizontalSquared()==1&&ahead.center().z()==4);
  var diagonal=closest(new V(0,1,0),new V(4,1,4),new Body(new V(2,0,0),new V(3,2,1)));ok(diagonal!=null&&Math.abs(diagonal.horizontalSquared()-.5)<1e-10);
  ok(Skill.WHEEL.cast==7&&Skill.WHEEL.range==4&&Skill.WHEEL.width==1.35&&Skill.WHEEL.pct==100&&Skill.BLAZE.cast==11&&Skill.BLAZE.range==6&&Skill.BLAZE.width==2&&Skill.BLAZE.pct==155&&Skill.CHARGE.cast==9&&Skill.CHARGE.range==3.5&&Skill.CHARGE.pct==105&&Skill.FEINT.cast==6&&Skill.FEINT.range==2.8&&Skill.FEINT.pct==95);
  System.out.println("PASS F080 Flame Wheel/Blaze Run and F084 Flame Charge OFF exact planar closest AABB/width/range");
 }
}
