package origins.partybond.root;
import static origins.partybond.root.NativeLarvitarScree.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeLarvitarScreeTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
    ok(off.cast(new Object(),0,Step.AIM,Skill.SCREE).state()==State.OFF);
    var a=new V(0,80,0);ok(radius(a,new V(0,80,3))&&!radius(a,new V(0,80,3.001))&&!radius(a,new V(2,82,2)));
    ok(Skill.SCREE.cast==7&&Skill.SCREE.cd==220&&pct(Skill.SCREE)==85&&slow(Kind.NORMAL)==25&&duration(Kind.NORMAL)==40&&slow(Kind.ELITE)==12&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0);
    System.out.println("PASS F076 OFF radius3 body contact Scree85, normal25/40t elite12/20t, boss damage only");
 }
}
