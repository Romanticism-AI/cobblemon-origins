package origins.partybond.root;
import static origins.partybond.root.NativeJoltikClingThread.*;
final class NativeJoltikClingThreadTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.THREAD).state()==State.OFF&&!off.advance(1));
        ok(Skill.THREAD.cast==4&&Skill.THREAD.cd==180&&Skill.VOLT.cast==6&&Skill.VOLT.cd==260);
        ok(range(Skill.THREAD,false)==8&&range(Skill.VOLT,true)==5&&range(Skill.VOLT,false)==2.7&&pct(Skill.VOLT,true)==155&&pct(Skill.VOLT,false)==115);
        System.out.println("PASS F044 closed 4/6t 180/260t, 8/5/2.7 range, 155/115%B electric, no force");
    }
}
