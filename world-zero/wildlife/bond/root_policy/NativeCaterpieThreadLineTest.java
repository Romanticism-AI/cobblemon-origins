package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.NativeCaterpieThreadLine.*;
import static origins.partybond.root.CaterpieThreadLine.*;
final class NativeCaterpieThreadLineTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=NativeCaterpieThreadLine.candidateOnly(false,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),0,Step.AIM,Skill.STRING).status()==State.OFF&&off.due(new Object())==-1);
        ok(nominalMilli(1000,Skill.STRING,MarkKind.THREADED)==750&&nominalMilli(1000,Skill.REEL,MarkKind.THREADED)==1450
            &&nominalMilli(1000,Skill.REEL,MarkKind.BRACED)==1650);
        ok(reviewedControl(Skill.STRING,Kind.NORMAL,MarkKind.THREADED,22,40)&&reviewedControl(Skill.STRING,Kind.ELIGIBLE_ELITE,MarkKind.THREADED,10,20)
            &&reviewedControl(Skill.REEL,Kind.NORMAL,MarkKind.THREADED,35,30)&&reviewedControl(Skill.STRING,Kind.BOSS,MarkKind.BRACED,0,0)
            &&!reviewedControl(Skill.STRING,Kind.BOSS,MarkKind.BRACED,22,40)&&!reviewedControl(Skill.REEL,Kind.ELIGIBLE_ELITE,MarkKind.THREADED,35,30));
        var owner=UUID.randomUUID();Object cue=new Object();var cd=new Cooldown(new Object(),cue,owner,Skill.STRING,5,125);
        ok(cd.valid(cue,owner,Skill.STRING,5)&&!cd.valid(cue,owner,Skill.REEL,5));
        var bank=NativeCaterpieCooldownCustody.candidateOnly(false,null,null,null,null,null);
        ok(!bank.ready(null,Skill.STRING,0)&&bank.reserve(null,null,Skill.STRING,0,120)==null&&!bank.retains(cd,6));
        ok(!receipt(null,null,null,1,true,null,Control.APPLIED,0));
        System.out.println("PASS typed native F037 OFF: exact 75/145/165%B, 22/10/35% source-specific slow, boss no control, absent cooldown/receipt denied");
    }
}
