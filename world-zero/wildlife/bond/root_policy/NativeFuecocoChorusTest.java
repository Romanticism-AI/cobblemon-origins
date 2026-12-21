package origins.partybond.root;
import static origins.partybond.root.NativeFuecocoChorus.*;
import static origins.partybond.root.PidgeyKeenEye.*;
import static origins.partybond.root.FuecocoBeatWindow.Move;
final class NativeFuecocoChorusTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
    for(var k:Skill.values())ok(off.cast(new Object(),1,Step.AIM,k).state()==State.OFF);
    ok(Skill.SYLLABLE.cast==5&&Skill.SYLLABLE.cd==80&&Skill.ARC.cast==8&&Skill.ARC.cd==140&&Skill.REST.cast==6&&Skill.REST.cd==200&&Skill.CHORUS.cast==13&&Skill.CHORUS.cd==340);
    ok(percent(Skill.SYLLABLE,2)==110&&percent(Skill.ARC,2)==105&&percent(Skill.REST,2)==65&&percent(Skill.CHORUS,0)==125&&percent(Skill.CHORUS,1)==145&&percent(Skill.CHORUS,2)==165);
    var w=new FuecocoBeatWindow();ok(w.gain(Move.SYLLABLE,0)==1&&w.gain(Move.SYLLABLE,20)==1&&w.gain(Move.ARC,30)==2&&w.gain(Move.REST,150)==2&&w.advance(170)==0);
    ok(w.gain(Move.REST,170)==0&&w.gain(Move.ARC,171)==1&&w.consume(172)==1&&w.advance(172)==0);
    var a=new V(0,0,0);ok(cone(a,new V(0,0,6),0,1)&&!cone(a,new V(0,0,6.01),0,1)&&!cone(a,new V(2,0,2),0,1));
    ok(chorus(a,new V(0,0,1),new Body(new V(1.2,-.1,7.9),new V(1.3,.1,8.1)))!=null&&chorus(a,new V(0,0,1),new Body(new V(1.3,-.1,7.9),new V(1.4,.1,8.1)))==null);
    ok(slow(Kind.NORMAL)==25&&duration(Kind.NORMAL)==40&&slow(Kind.ELITE)==10&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0);
    System.out.println("PASS F071 native Fire casts closed exact alternation140t,max2, actual Chorus125/145/165 finite 8x2.5 and Rest control");
 }
}
