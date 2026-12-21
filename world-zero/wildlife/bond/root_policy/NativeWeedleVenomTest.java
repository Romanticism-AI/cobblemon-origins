package origins.partybond.root;
import static origins.partybond.root.NativeWeedleVenom.*;
import static origins.partybond.root.PidgeyKeenEye.*;
final class NativeWeedleVenomTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.STING).state()==State.OFF&&!off.advance(1));
        ok(Skill.STING.cast==3&&Skill.STING.cd==80&&Skill.STING.range==4&&Skill.SILK.cast==4&&Skill.SILK.cd==160&&Skill.SPLIT.cast==5&&Skill.SPLIT.cd==180&&Skill.SPLIT.range==5&&Skill.PINPOINT.cast==7&&Skill.PINPOINT.cd==300&&Skill.PINPOINT.range==3);
        ok(percent(Skill.STING,0)==92&&percent(Skill.SILK,0)==62&&percent(Skill.SPLIT,0)==88&&percent(Skill.PINPOINT,0)==110&&percent(Skill.PINPOINT,1)==135&&percent(Skill.PINPOINT,2)==160&&percent(Skill.PINPOINT,3)==185&&percent(Skill.PINPOINT,4)==0&&Skill.SILK.element==Element.BUG&&Skill.SPLIT.element==Element.POISON);
        ok(slow(Kind.NORMAL)==20&&duration(Kind.NORMAL)==40&&slow(Kind.ELITE)==10&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0);
        var p=new V(0,1,0);var f=new V(1,0,0);ok(silk(p,f,new Body(new V(2,.8,.74),new V(3,1.2,.8)))!=null&&silk(p,f,new Body(new V(2,.8,.76),new V(3,1.2,.8)))==null&&silk(p,f,new Body(new V(6.001,.8,0),new V(7,1.2,.4)))==null);
        var d=new Dot(null,null,null,null,120,1,160);ok(periodicPercent()==18&&d.validTime()&&d.due(120)&&!d.due(121)&&d.following(121)==null);var z=d.following(120);ok(z!=null&&z.due(140)&&!z.due(120));var last=z.following(140);ok(last!=null&&last.due(160)&&last.following(160)==null&&!new Dot(null,null,null,null,120,1,161).validTime());
        System.out.println("PASS F062 native closed Sting92/4, Silk62/6x1.5 slow20/10, Split88/5 three 18% periodic exact type, Pinpoint110/135/160/185 preconsume");
    }
}
