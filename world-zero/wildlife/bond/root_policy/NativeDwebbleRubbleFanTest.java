package origins.partybond.root;
import static origins.partybond.root.NativeDwebbleRubbleFan.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeDwebbleRubbleFanTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
    ok(off.cast(new Object(),1,Step.AIM).state()==State.OFF&&CAST==8&&CD==180&&nominal(1000)==1100);
    ok(slow(Kind.NORMAL)==25&&duration(Kind.NORMAL)==40&&slow(Kind.ELITE)==10&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0);
    var a=new V(0,0,0);ok(cone(a,new V(0,0,4),0,1)&&!cone(a,new V(0,0,4.01),0,1)&&cone(a,new V(2,0,2),0,1)&&!cone(a,new V(3,0,1),0,1));
    System.out.println("PASS F069 reserved Guardian OFF Rubble Fan110% Rock, 8t/180t/95deg4, exact shared slow25/10, no mitigation/selection");
 }
}
