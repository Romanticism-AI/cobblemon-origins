package origins.partybond.root;
import static origins.partybond.root.NativeOddishPowder.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeOddishPowderTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.POWDER).state()==State.OFF&&!off.advance(1));
        ok(Skill.POWDER.cast==6&&Skill.POWDER.cd==160&&Skill.ABSORB.cast==5&&Skill.ABSORB.cd==100&&Skill.ACID.cast==7&&Skill.ACID.cd==140);
        ok(duePulse(40)&&duePulse(80)&&duePulse(120)&&!duePulse(0)&&!duePulse(121));
        ok(percent(Skill.ABSORB,false)==105&&percent(Skill.ACID,false)==110&&percent(Skill.ACID,true)==130);
        ok(absorbGrant(10,9,10,20)==.25f&&absorbGrant(10,0,10,20)<=.8&&absorbGrant(10,10,10,20)==0&&absorbGrant(10,0,19.875f,20)==.125f);
        var a=new V(0,1,0);ok(cone(a,new V(7,1,0),1,0)&&!cone(a,new V(7.01,1,0),1,0)&&cone(a,new V(4,1,2.3),1,0)&&!cone(a,new V(4,1,2.4),1,0));
        System.out.println("PASS F049 closed exact +40/80/120 powder, nonstacked 110/130 Acid, 105 Absorb and actual 25% loss heal capped4%, 6/5/7t");
    }
}
