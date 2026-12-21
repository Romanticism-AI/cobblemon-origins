package origins.partybond.root;
import static origins.partybond.root.NativeMachopFocusKick.*;
final class NativeMachopFocusKickTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.FOCUS).state()==State.OFF);
        ok(Skill.FOCUS.cast==5&&Skill.FOCUS.cd==160&&Skill.KICK.cast==5&&Skill.KICK.cd==140&&Skill.BREAKER.cast==7&&Skill.BREAKER.cd==280);
        ok(percent(Skill.KICK,Weight.NORMAL,GuardKind.NONE,false)==110&&percent(Skill.KICK,Weight.ELITE,GuardKind.NONE,false)==140
            &&percent(Skill.KICK,Weight.HEAVY,GuardKind.NONE,false)==140&&percent(Skill.KICK,Weight.BOSS,GuardKind.NONE,false)==125);
        ok(percent(Skill.KICK,Weight.NORMAL,GuardKind.ORDINARY,true)==135&&percent(Skill.KICK,Weight.NORMAL,GuardKind.SCRIPTED,true)==122);
        ok(percent(Skill.BREAKER,Weight.BOSS,GuardKind.SCRIPTED,true)==177&&closedOrdinary(Skill.BREAKER,Weight.NORMAL,GuardKind.ORDINARY)
            &&closedOrdinary(Skill.BREAKER,Weight.ELITE,GuardKind.ORDINARY)&&!closedOrdinary(Skill.BREAKER,Weight.BOSS,GuardKind.ORDINARY));
        System.out.println("PASS F046 native closed exact 110/140/125 weight tags, 165 breaker, +25/+12 Focus, ordinary guard mutation explicitly closed");
    }
}
