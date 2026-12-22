package origins.partybond.root;
import static origins.partybond.root.NativeGrowlitheArea.*;
import static origins.partybond.root.PidgeyKeenEye.*;
final class NativeGrowlitheAreaTest{
 private static void ok(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
    for(var k:Skill.values())ok(off.cast(new Object(),0,Step.AIM,k).state()==State.OFF);
    ok(Skill.TRAIL.cast==7&&Skill.TRAIL.cd==160&&Skill.VOLLEY.cast==10&&Skill.VOLLEY.cd==340&&pct(Skill.TRAIL,true)==90&&pct(Skill.VOLLEY,false)==130&&pct(Skill.VOLLEY,true)==150);
    var a=new V(0,0,0);var d=new V(0,0,1);
    ok(cone(a,new V(0,0,8),0,1)&&!cone(a,new V(0,0,8.001),0,1)&&!cone(a,new V(4,0,4),0,1));
    ok(volley(a,d,new Body(new V(1.49,-.01,11.99),new V(1.51,.01,12.01)))!=null);
    ok(volley(a,d,new Body(new V(1.51,-.01,11.99),new V(1.6,.01,12.01)))==null);
    ok(volley(a,d,new Body(new V(-.1,-.1,12.001),new V(.1,.1,12.1)))==null);
    System.out.println("PASS F073 native area OFF: Sweep85°/8/90%, Volley finite12x3/130/150%, shared actual Scent");
 }
}
