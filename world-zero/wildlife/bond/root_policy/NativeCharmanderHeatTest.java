package origins.partybond.root;
import static origins.partybond.root.NativeCharmanderHeat.*;
import static origins.partybond.root.PidgeyKeenEye.*;
final class NativeCharmanderHeatTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
        for(var k:Skill.values())ok(off.cast(new Object(),1,Step.AIM,k,false).state()==State.OFF);
        ok(Skill.EMBER.timing(false)==5&&Skill.EMBER.timing(true)==8&&Skill.FIRELINE.timing(false)==7&&Skill.FIRELINE.timing(true)==10&&Skill.VENT.timing(true)==4&&Skill.TAILFLARE.timing(true)==11);
        ok(percent(Skill.EMBER,3)==96&&percent(Skill.FIRELINE,2)==103&&periodicPercent()==12);
        for(int i=0;i<=3;i++)ok(percent(Skill.VENT,i)==72+14*i&&percent(Skill.TAILFLARE,i)==(i==3?165:125));
        ok(Math.abs(directAmount(1000,165,3)-1.782)<1e-9&&Math.abs(directAmount(1000,114,3)-1.2312)<1e-9&&directAmount(1000,96,2)==.96);
        ok(slow(Kind.NORMAL)==15&&duration(Kind.NORMAL)==40&&slow(Kind.ELITE)==7&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0);
        var a=new V(0,0,0);ok(cone(a,new V(0,0,4),0,1)&&!cone(a,new V(0,0,4.001),0,1)&&!cone(a,new V(3,0,2),0,1));
        ok(fireline(a,new V(0,0,1),new Body(new V(.9,-.1,7.9),new V(1.1,.1,8.1)))!=null);
        ok(fireline(a,new V(0,0,1),new Body(new V(1.1,-.1,7.9),new V(1.2,.1,8.1)))==null);
        var d=new Dot(null,null,null,null,20,1,60);ok(d.due(20)&&!d.due(21)&&d.following(20).due(40)&&d.following(20).following(40).due(60)&&d.following(20).following(40).following(60)==null);
        System.out.println("PASS F065 exact native Heat closed, hot windup, direct Fire coefficients, Ember pulse timing, finite Fireline/Vent and Tailflare control");
    }
}
