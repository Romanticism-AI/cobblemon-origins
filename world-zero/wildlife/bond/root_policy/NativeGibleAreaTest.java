package origins.partybond.root;
import static origins.partybond.root.NativeGibleArea.*;
import static origins.partybond.root.PidgeyKeenEye.*;
final class NativeGibleAreaTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=NativeGibleArea.candidateOnly(false,null,null,null,null,null,null,null,null,null,null,null);
    for(var k:Skill.values())ok(off.cast(new Object(),0,Step.AIM,k).state()==State.OFF);
    var c=new V(0,80,0);ok(cone(c,new V(0,80,3.5),0,1)&&!cone(c,new V(0,80,3.51),0,1)&&!cone(c,new V(2,80,2),0,1));
    ok(cross(c,0,new Body(new V(-.2,79.9,1.5),new V(.2,81,1.9)))!=null);
    ok(cross(c,0,new Body(new V(1.5,79.9,-.2),new V(1.9,81,.2)))!=null);
    ok(cross(c,0,new Body(new V(1.2,79.9,1.2),new V(1.6,81,1.6)))==null);
    ok(cross(c,0,new Body(new V(-.2,79.9,2.01),new V(.2,81,2.3)))==null);
    ok(pct(Skill.DUST)==85&&pct(Skill.CROSS)==135&&slow(Kind.NORMAL)==25&&duration(Kind.NORMAL)==40&&slow(Kind.ELITE)==10&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0);
    System.out.println("PASS F072 OFF Dust75/3.5/85+B finite exact cross4×1 union135, no diagonal/cap escape");
 }
}
