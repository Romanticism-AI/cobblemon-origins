package origins.partybond.root;
import static origins.partybond.root.NativeSolosisPressure.*;
final class NativeSolosisPressureTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.PSYSHOCK).state()==State.OFF&&!off.advance(1));
        ok(Skill.PSYSHOCK.cast==5&&Skill.PSYSHOCK.cd==80&&Skill.PSYSHOCK.range==13&&Skill.SPLIT.cast==6&&Skill.SPLIT.cd==160&&Skill.SPLIT.range==12&&Skill.VISCOUS.cast==4&&Skill.VISCOUS.cd==200&&Skill.COLLAPSE.cast==9&&Skill.COLLAPSE.cd==300);
        ok(percent(Skill.PSYSHOCK,0)==100&&percent(Skill.SPLIT,2)==70&&percent(Skill.VISCOUS,2)==55&&percent(Skill.COLLAPSE,0)==95&&percent(Skill.COLLAPSE,1)==130&&percent(Skill.COLLAPSE,2)==165&&percent(Skill.COLLAPSE,3)==0);
        ok(slow(Kind.NORMAL)==25&&duration(Kind.NORMAL)==40&&slow(Kind.ELITE)==10&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0);
        System.out.println("PASS F058 native closed Psyshock100/13, Split70/12, Lens55/r3 slow25/10, Collapse95/130/165/r3 exact own preconsume");
    }
}
