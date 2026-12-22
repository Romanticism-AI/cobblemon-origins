package origins.partybond.root;
import static origins.partybond.root.NativeDiglettArea.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeDiglettAreaTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);for(var k:Skill.values())ok(off.cast(new Object(),0,Step.AIM,k).state()==State.OFF);
    var a=new V(0,80,0);ok(crescent(a,new V(0,80,3.2),0,1)&&!crescent(a,new V(0,80,-1),0,1)&&!crescent(a,new V(0,80,3.21),0,1));
    ok(rift(a,0,new Body(new V(-.2,79.9,5.1),new V(.2,81,5.4)))!=null&&rift(a,0,new Body(new V(-.2,79.9,5.51),new V(.2,81,5.9)))==null);
    ok(pct(Skill.RIFT,true)==110&&pct(Skill.AFTER,true)==153&&pct(Skill.AFTER,false)==130);
    System.out.println("PASS F090 OFF Rift5.5×1 and Aftercut3.2 hemisphere, exact fallback coefficients110/153/130");
 }
}
