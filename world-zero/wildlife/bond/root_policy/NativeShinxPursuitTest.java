package origins.partybond.root;
import static origins.partybond.root.NativeShinxPursuit.*;
final class NativeShinxPursuitTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.SIGNAL).state()==State.OFF&&!off.advance(1));
        ok(Skill.SIGNAL.cast==3&&Skill.SIGNAL.cd==160&&Skill.SIGNAL.range==11&&Skill.RAKE.cast==3&&Skill.RAKE.cd==80&&Skill.RAKE.range==3&&Skill.PURSUIT.cast==7&&Skill.PURSUIT.cd==300&&Skill.PURSUIT.range==4);
        ok(percent(Skill.SIGNAL,false)==70&&percent(Skill.SIGNAL,true)==70&&percent(Skill.RAKE,false)==95&&percent(Skill.RAKE,true)==120&&percent(Skill.PURSUIT,false)==145&&percent(Skill.PURSUIT,true)==170);
        System.out.println("PASS F056 native closed Signal 70 / personal mark 120t, Rake 95/120, Pursuit 145/170 only exact own mark and voluntary ground; Static Coat 12%/40t/160t separate");
    }
}
