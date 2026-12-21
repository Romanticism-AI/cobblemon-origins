package origins.partybond.root;
import static origins.partybond.root.NativeGastlyFogLens.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeGastlyFogLensTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.LENS).state()==State.OFF);
        ok(Skill.LENS.cast==8&&Skill.LENS.cd==160&&Skill.SHADE.cast==6&&Skill.SHADE.cd==180&&Skill.FOLD.cast==11&&Skill.FOLD.cd==300);
        ok(percent(Skill.SHADE,false,true,0)==125&&percent(Skill.SHADE,true,true,0)==150&&percent(Skill.SHADE,true,false,0)==125);
        ok(percent(Skill.FOLD,true,false,0)==115&&percent(Skill.FOLD,true,false,1)==135&&percent(Skill.FOLD,true,false,2)==155&&percent(Skill.FOLD,false,false,0)==85);
        ok(percent(Skill.FOLD,true,false,3)==0);
        ok(crosses(new V(0,0,0),new V(10,0,0),new V(5,2.5,0))&&!crosses(new V(0,0,0),new V(10,0,0),new V(5,2.51,0)));
        ok(!crosses(new V(0,0,0),new V(10,0,0),new V(13,0,0))&&!crosses(new V(0,0,0),new V(0,0,0),new V(0,0,0)));
        System.out.println("PASS F043 native closed base Lens 8/6/11t, 160/180/300t independent, 125/150 shade, 115/135/155 +85 fallback, finite 2.5 trace");
    }
}
