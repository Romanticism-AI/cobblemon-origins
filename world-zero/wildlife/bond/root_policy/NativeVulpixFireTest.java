package origins.partybond.root;
import java.util.List;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.NativeVulpixFire.*;
final class NativeVulpixFireTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
    for(var k:Skill.values())ok(off.cast(new Object(),0,Step.AIM,k).state()==State.OFF);
    ok(Skill.BRUSH.cast==7&&Skill.BRUSH.cd==140&&Skill.FOX.cast==12&&Skill.FOX.cd==340);
    var a=new V(0,0,0);ok(ordered(List.of(a,new V(1.4,0,0),new V(2.8,.3,0))));
    ok(!ordered(List.of(a,new V(1.4,0,0),new V(2.8,0,1))));
    ok(enters(a,new V(-1,0,0),new V(-.5,0,0),.65)&&!enters(a,new V(-.5,0,0),new V(.5,0,0),.65));
    ok(!enters(a,new V(-1,1,0),new V(-.5,1,0),.65));
    ok(NativeVulpixFireDebit.reduce(8)==6&&NativeVulpixFireDebit.reduce(10)==7.5f&&Float.isNaN(NativeVulpixFireDebit.reduce(Float.NaN)));
    System.out.println("PASS F086 OFF: ordered dry Brushfire spacing, exact entry, delayed native Foxfire and single 25% Flash Fire operand");
 }
}
