package origins.partybond.root;
import static origins.partybond.root.NativeLotadLilyReturn.*;
final class NativeLotadLilyReturnTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.LILY).state()==State.OFF);
        ok(Skill.LILY.cast==7&&Skill.LILY.cd==180&&Skill.RILL.cast==6&&Skill.RILL.cd==120&&Skill.RETURN.cast==8&&Skill.RETURN.cd==300);
        ok(nominal(1000,Skill.RILL,true)==850&&nominal(1000,Skill.RILL,false)==850&&nominal(1000,Skill.RETURN,true)==1050&&nominal(1000,Skill.RETURN,false)==750);
        System.out.println("PASS F045 closed Lily 7/6/8t 180/120/300t, 85% direct Rill, 105/75% Pond Return, no passive");
    }
}
