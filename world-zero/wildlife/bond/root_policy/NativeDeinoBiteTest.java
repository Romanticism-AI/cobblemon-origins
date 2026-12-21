package origins.partybond.root;
import static origins.partybond.root.NativeDeinoBite.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import origins.partybond.root.SolosisPressureBook.Key;
import java.util.UUID;
final class NativeDeinoBiteTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
    ok(off.cast(new Object(),1,Step.AIM,Skill.PROBE,false).state()==State.OFF&&Skill.PROBE.timing(false)==7&&Skill.PROBE.timing(true)==4&&Skill.CLAMP.timing(false)==11&&Skill.CLAMP.timing(true)==8);
    ok(nominal(Skill.PROBE,1000)==1100&&nominal(Skill.CLAMP,1000)==1450&&slow(Kind.NORMAL)==30&&duration(Kind.NORMAL)==40&&slow(Kind.ELITE)==15&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0);
    var a=new V(0,0,0);ok(frontal(Skill.PROBE,a,new V(0,0,2.8),0,1)&&!frontal(Skill.PROBE,a,new V(1,0,2),0,1)&&frontal(Skill.CLAMP,a,new V(1,0,2),0,1)&&!frontal(Skill.CLAMP,a,new V(0,0,-1),0,1));
    var k=new Key(UUID.randomUUID(),UUID.randomUUID(),new Object());var x=new Key(k.entity(),k.pokemon(),new Object());var window=new DeinoReadWindow();ok(window.arm(k,0)&&window.exact(k,99)&&window.alias(x)&&!window.consume(x,99)&&window.consume(k,99)&&!window.consume(k,99));
    ok(window.arm(k,100)&&!window.exact(k,200)&&!window.alias(x));
    System.out.println("PASS F068 native OFF Probe110/2.8/45deg, Clamp145/3/30-15 slow, exact Read target and 7/4,11/8 windup");
 }
}
