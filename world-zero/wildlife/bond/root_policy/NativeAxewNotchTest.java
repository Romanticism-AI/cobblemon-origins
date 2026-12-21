package origins.partybond.root;
import static origins.partybond.root.NativeAxewNotch.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeAxewNotchTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);ok(off.cast(new Object(),1,Step.AIM,Skill.CLAW).state()==State.OFF&&!off.advance(1));
        ok(Skill.CLAW.cast==5&&Skill.CLAW.cd==80&&Skill.CLAW.range==3.2&&Skill.FURROW.cast==7&&Skill.FURROW.cd==160&&Skill.CLEAVE.cast==11&&Skill.CLEAVE.cd==300&&Skill.CLEAVE.range==3.6);
        ok(percent(Skill.CLAW,0)==105&&percent(Skill.FURROW,2)==82&&percent(Skill.CLEAVE,0)==130&&percent(Skill.CLEAVE,1)==152&&percent(Skill.CLEAVE,2)==174&&percent(Skill.CLEAVE,3)==0);
        ok(slow(Kind.NORMAL)==18&&duration(Kind.NORMAL)==40&&slow(Kind.ELITE)==8&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0);
        var p=new V(0,1,0);ok(cleave(p,new V(3.6,1,0),1,0)&&!cleave(p,new V(3.601,1,0),1,0)&&cleave(p,new V(2,1,2.8),1,0)&&!cleave(p,new V(2,1,2.9),1,0));
        System.out.println("PASS F063 native closed Claw105/3.2, Furrow82 true rectangle5x2 slow18/8, Cleave130/152/174 /3.6/110deg preconsume");}
}
