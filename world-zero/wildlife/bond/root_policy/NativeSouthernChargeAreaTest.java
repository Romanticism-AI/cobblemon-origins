package origins.partybond.root;
import static origins.partybond.root.NativeSouthernChargeArea.*;
import static origins.partybond.root.PidgeyKeenEye.*;
final class NativeSouthernChargeAreaTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null,null);
    for(var k:Skill.values())ok(off.cast(new Object(),0,Step.AIM,k).state()==State.OFF);
    ok(Skill.SALVO.cast==8&&Skill.SALVO.cd==180&&Skill.KICK.cast==11&&Skill.KICK.cd==320&&Skill.BUBBLE.cast==9&&Skill.BUBBLE.cd==220&&Skill.RUSH.cast==11&&Skill.RUSH.cd==340);
    ok(pct(Skill.SALVO,0)==90&&pct(Skill.KICK,0)==140&&pct(Skill.KICK,3)==206&&pct(Skill.BUBBLE,0)==80&&pct(Skill.RUSH,2)==201&&pct(Skill.RUSH,3)==0);
    var eye=new V(0,0,0);var d=new V(0,0,1);ok(cone(Skill.SALVO,eye,new V(0,0,5),0,1)&&!cone(Skill.SALVO,eye,new V(0,0,5.01),0,1)&&cone(Skill.KICK,eye,new V(0,0,2.9),0,1)&&!cone(Skill.KICK,eye,new V(0,0,2.91),0,1));
    ok(rush(eye,d,new Body(new V(.84,-.1,4.49),new V(.86,.1,4.51)))!=null&&rush(eye,d,new Body(new V(.86,-.1,4.49),new V(.9,.1,4.51)))==null&&rush(eye,d,new Body(new V(-.1,-.1,4.501),new V(.1,.1,4.6)))==null);
    ok(slow(Kind.NORMAL)==20&&duration(Kind.NORMAL)==30&&slow(Kind.ELITE)==8&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0);
    System.out.println("PASS F084/F088 native area OFF: Salvo90, Kick140/162/184/206, Bubble80+20/8 slow, Rush145/173/201 finite4.5x1.7");
 }
}
