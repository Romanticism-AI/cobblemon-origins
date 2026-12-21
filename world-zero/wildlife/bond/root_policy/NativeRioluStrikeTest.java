package origins.partybond.root;
import static origins.partybond.root.NativeRioluStrike.*;
import static origins.partybond.root.PidgeyKeenEye.*;
final class NativeRioluStrikeTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.PALM).state()==State.OFF);
        ok(Skill.PALM.cast==3&&Skill.PALM.cd==80&&Skill.PALM.range==2.7&&Skill.WAVE.cast==5&&Skill.WAVE.cd==160&&Skill.HAMMER.cast==8&&Skill.HAMMER.cd==280);
        ok(percent(Skill.PALM)==114&&percent(Skill.WAVE)==101&&percent(Skill.HAMMER)==125&&percent(null)==0);
        var eye=new V(0,1,0);var forward=new V(1,0,0);
        ok(cone(eye,new V(4,1,0),1,0)&&!cone(eye,new V(4.01,1,0),1,0)&&cone(eye,new V(2,1,1.35),1,0)&&!cone(eye,new V(2,1,1.45),1,0));
        ok(wave(eye,forward,new Body(new V(2,.8,.6),new V(3,1.2,.9)))!=null&&wave(eye,forward,new Body(new V(2,.8,.63),new V(3,1.2,.9)))==null);
        ok(wave(eye,forward,new Body(new V(6.001,.8,0),new V(7,1.2,.3)))==null&&wave(eye,new V(2,0,0),new Body(eye,new V(1,2,1)))==null);
        System.out.println("PASS F051 native closed 114 Palm/2.7,101 Vacuum Wave finite 6x1.25,125 base Hammer/4/70deg; no unproved Aura or miss bonus");
    }
}
