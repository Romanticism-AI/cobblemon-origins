package origins.partybond.root;
import static origins.partybond.root.NativeRookideeStrike.*;
import static origins.partybond.root.PidgeyKeenEye.*;
final class NativeRookideeStrikeTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.INSTANT,Skill.PECK).state()==State.OFF);
        ok(Skill.PECK.cast==0&&Skill.PECK.cd==80&&Skill.PECK.range==2.8&&Skill.RUSH.cast==9&&Skill.RUSH.cd==280&&Skill.TRIP.cast==7&&Skill.TRIP.cd==160);
        ok(percent(Skill.PECK)==110&&percent(Skill.RUSH)==147&&percent(Skill.TRIP)==126&&Skill.PECK.element==Element.FLYING&&Skill.RUSH.element==Element.FLYING&&Skill.TRIP.element==Element.DARK);
        var eye=new V(0,1,0);var forward=new V(1,0,0);
        ok(cone(eye,new V(3.5,1,0),1,0)&&!cone(eye,new V(3.501,1,0),1,0)&&cone(eye,new V(2,1,1.65),1,0)&&!cone(eye,new V(2,1,1.7),1,0));
        ok(rush(eye,forward,new Body(new V(2,.8,.83),new V(3,1.2,.9)))!=null&&rush(eye,forward,new Body(new V(2,.8,.86),new V(3,1.2,.9)))==null);
        ok(rush(eye,forward,new Body(new V(5.001,.8,0),new V(7,1.2,.3)))==null&&rush(eye,new V(2,0,0),new Body(eye,new V(1,2,1)))==null);
        System.out.println("PASS F052 native closed instant 110 Peck/2.8,147 Feather Rush finite 5x1.7,126 Power Trip/3.5/80deg; Flying/Dark, no unproved Hone/Vault/direct attack bonus");
    }
}
