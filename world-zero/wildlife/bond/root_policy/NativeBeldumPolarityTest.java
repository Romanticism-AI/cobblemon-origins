package origins.partybond.root;
import static origins.partybond.root.NativeBeldumPolarity.*;
import static origins.partybond.root.BeldumPolarity.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.PidgeyKeenEye.Body;
final class NativeBeldumPolarityTest{
    static void ok(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=NativeBeldumPolarity.candidateOnly(false,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),0,Step.AIM,Skill.POSITIVE).state()==State.OFF&&off.due(new Object())==-1);
        ok(element(Skill.POSITIVE)==Element.PSYCHIC&&element(Skill.NEGATIVE)==Element.STEEL&&element(Skill.BREAK)==Element.PSYCHIC);
        ok(nominalMilli(1000,Skill.POSITIVE,null)==950&&nominalMilli(1000,Skill.NEGATIVE,null)==950&&nominalMilli(1000,Skill.BREAK,null)==950);
        ok(nominalMilli(1000,Skill.BREAK,Skill.POSITIVE)==1450&&nominalMilli(1000,Skill.BREAK,Skill.NEGATIVE)==1450
            &&nominalMilli(1000,Skill.POSITIVE,Skill.NEGATIVE)==0);
        for(int b:new int[]{1,1000,12345,1000000})for(Skill s:Skill.values())for(Skill m:new Skill[]{null,Skill.POSITIVE,Skill.NEGATIVE}){
            double exact=(double)nominalMilli(b,s,m)/1000;float actual=nominal(b,s,m);ok(actual<=exact&&exact-actual<=Math.ulp(actual));
        }
        var center=new V(0,1,0);
        var on=nearest(center,new Body(new V(3.5,0,-.3),new V(4.5,2,.3)));
        var out=nearest(center,new Body(new V(3.501,0,-.3),new V(4.5,2,.3)));
        ok(center.distance2(on)==12.25&&center.distance2(out)>12.25&&BREAK_RADIUS==3.5);
        ok(!receipt(null,null,true,null)&&Skill.POSITIVE.cast==5&&Skill.NEGATIVE.cast==5&&Skill.BREAK.cast==11
            &&Skill.POSITIVE.cd==100&&Skill.NEGATIVE.cd==100&&Skill.BREAK.cd==300&&MARK_LIFE==120);
        System.out.println("PASS typed native F034 OFF, exact Psychic/Steel 95/145%B, radius3.5 body contact, no foreign mark/receipt");
    }
}
