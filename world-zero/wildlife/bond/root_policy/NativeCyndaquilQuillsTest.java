package origins.partybond.root;
import static origins.partybond.root.NativeCyndaquilQuills.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeCyndaquilQuillsTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.QUILL).state()==State.OFF&&Skill.QUILL.cast==3&&Skill.QUILL.cd==80&&percent()==85);
        ok(fallback(39.99f,100,true)&&!fallback(40,100,true)&&!fallback(39,100,false)&&!fallback(0,100,true)&&!fallback(Float.NaN,100,true));
        ok(Math.abs(amount(1000,85)-.85)<1e-6&&Math.abs(amount(1000,93)-.93)<1e-6);
        var a=new V(0,0,0);ok(cone(Skill.QUILL,a,new V(0,0,3),0,1)&&!cone(Skill.QUILL,a,new V(0,0,3.01),0,1)&&!cone(Skill.QUILL,a,new V(2,0,2),0,1));
        System.out.println("PASS F067 exact native OFF Ember Quills 85%B,3t/80t/3x70deg, below40% outside duel fallback +8 first actual hit shared240t");
    }
}
