package origins.partybond.root;
import static origins.partybond.root.NativeSandileCrossing.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeSandileCrossingTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
    ok(off.cast(new Object(),0,Step.AIM,Skill.CROSS).state()==State.OFF);
    var a=new V(0,80,0);ok(cone(a,new V(0,80,3.2),0,1)&&!cone(a,new V(0,80,3.21),0,1)&&cone(a,new V(2,80,2),0,1)&&!cone(a,new V(2,80,1),0,1));
    ok(NativeSandileMoxie.coefficient(NativeSandileMoxie.Move.CROSSING,true,false)==145&&NativeSandileMoxie.coefficient(NativeSandileMoxie.Move.CROSSING,true,true)==180);
    System.out.println("PASS F082 OFF Crossing Bite 95°/3.2, first Moxie 145/180 independent of Assurance ally bonus");
 }
}
