package origins.partybond.root;
import static origins.partybond.root.NativePonytaField.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativePonytaFieldTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null,null);
    for(var k:Skill.values())ok(off.cast(new Object(),0,Step.AIM,k).state()==State.OFF);
    var line=new Line(new V(-2,1,0),new V(2,1,0));ok(length(line)&&crosses(line,new V(0,1,-.4),new V(0,1,.4)));
    ok(!crosses(line,new V(2,1,-.4),new V(2,1,.4))&&!crosses(line,new V(2.1,1,-.4),new V(2.1,1,.4))&&!crosses(line,new V(0,2,-.4),new V(0,2,.4)));
    ok(!crosses(line,new V(0,1,-.4),new V(0,1,0))&&touchCompletes(line,new V(0,1,0),new V(0,1,.4),-1)&&!touchCompletes(line,new V(0,1,0),new V(0,1,-.4),-1));
    ok(Skill.GATE.cast==8&&Skill.GATE.cd==260&&Skill.HOOF.cast==8&&Skill.HOOF.cd==180);
    ok(inSpark(new V(0,0,0),new V(2.2,0,0))&&!inSpark(new V(0,0,0),new V(2.201,0,0)));
    ok(slow(Kind.NORMAL)==18&&duration(Kind.NORMAL)==30&&slow(Kind.ELITE)==8&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0);
    System.out.println("PASS F080 native field OFF: Hoof2.2/100%B/18/8 slow, Trail4/100t first true crossing, exact recovery/Stride custody");
 }
}
