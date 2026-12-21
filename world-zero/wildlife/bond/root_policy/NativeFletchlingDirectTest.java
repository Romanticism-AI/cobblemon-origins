package origins.partybond.root;
import static origins.partybond.root.NativeFletchlingDirect.*;
final class NativeFletchlingDirectTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.PECK).state()==State.OFF);
        ok(Skill.PECK.cast==4&&Skill.PECK.cd==100&&Skill.PECK.range==11&&Skill.PASS.cast==8&&Skill.PASS.cd==300&&Skill.PASS.range==12);
        ok(nominalMilli(1000,Skill.PECK,Tier.BASE)==1100&&nominalMilli(1000,Skill.PECK,Tier.GALE_PECK)==1250);
        ok(nominalMilli(1000,Skill.PASS,Tier.BASE)==1250&&nominalMilli(1000,Skill.PASS,Tier.MATCHED_PASS)==1650&&nominalMilli(1000,Skill.PASS,Tier.GALE_PECK)==0);
        Object evaluator=new Object(),actor=new Object(),life=new Object(),room=new Object();
        var r=new FletchlingGaleWings.Route(evaluator,actor,life,room,60,100,100,3,true,true,false);
        ok(qualifies(r,r,60,100,3,actor,life,room)&&!qualifies(r,r,61,100,3,actor,life,room)&&!qualifies(r,r,60,100,3.01,actor,life,room));
        ok(!qualifies(r,r,60,100,3,new Object(),life,room)&&!qualifies(r,r,60,101,3,actor,life,room));
        var external=new FletchlingGaleWings.Route(evaluator,actor,life,room,60,100,100,3,true,true,true);
        ok(!qualifies(external,external,60,100,3,actor,life,room));
        System.out.println("PASS F042 native direct OFF, 110/125% Gale Peck and 125/165% Closing Pass, exact two-read ground gate, no cross-tier");
    }
}
