package origins.partybond.root;
import static origins.partybond.root.NativeTrapinchPit.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeTrapinchPitTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
    for(var k:Skill.values())ok(off.cast(new Object(),0,Step.AIM,k).state()==State.OFF);
    ok(Skill.PIT.cast==7&&Skill.PIT.cd==200&&Skill.JAW.cast==8&&Skill.JAW.cd==180&&Skill.TOMB.cast==11&&Skill.TOMB.cd==360);
    var c=new V(0,0,0);ok(enters(c,new V(3,0,0),new V(2.8,0,0),.5)&&!enters(c,new V(2.8,0,0),new V(2,0,0),.5)&&!enters(c,new V(3,2,0),new V(2,2,0),.5));
    ok(enters(c,new V(-4,0,0),new V(4,0,0),.5)&&!enters(c,new V(-4,0,3),new V(4,0,3),.5));
    ok(slow(Kind.NORMAL,false)==20&&duration(Kind.NORMAL,false)==30&&slow(Kind.ELITE,false)==9&&duration(Kind.ELITE,false)==20&&slow(Kind.BOSS,false)==0);
    ok(sandBonus(true,49)==30&&sandBonus(true,48.99)==0&&sandBonus(false,100)==0);
    ok(slow(Kind.NORMAL,true)==22&&duration(Kind.NORMAL,true)==40&&slow(Kind.ELITE,true)==10&&duration(Kind.ELITE,true)==20);
    System.out.println("PASS F085 native Pit OFF: first swept body entry, 2.4, armed12/120, 20/9 slow; Jaw100 and Tomb165+22/10, exact mark consumption");
 }
}
