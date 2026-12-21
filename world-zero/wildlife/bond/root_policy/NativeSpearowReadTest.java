package origins.partybond.root;
import static origins.partybond.root.NativeSpearowRead.*;
import static origins.partybond.root.PidgeyKeenEye.*;
final class NativeSpearowReadTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.TALON).state()==State.OFF&&!off.advance(1));
        ok(Skill.PECK.cast==4&&Skill.PECK.cd==80&&Skill.PECK.range==16&&Skill.WAKE.cast==5&&Skill.WAKE.cd==160&&Skill.TALON.cast==2&&Skill.TALON.cd==200&&Skill.SWEEP.cast==8&&Skill.SWEEP.cd==240&&Skill.RECLAIM.cast==9&&Skill.RECLAIM.cd==280&&Skill.RECLAIM.range==18);
        ok(percent(Skill.PECK,false)==100&&percent(Skill.WAKE,false)==75&&percent(Skill.SWEEP,true)==95&&percent(Skill.RECLAIM,false)==145&&percent(Skill.RECLAIM,true)==180);
        ok(slow(Skill.WAKE,Kind.NORMAL,false)==20&&duration(Skill.WAKE,Kind.NORMAL,false)==40&&slow(Skill.WAKE,Kind.ELITE,false)==10&&duration(Skill.WAKE,Kind.ELITE,false)==20&&slow(Skill.SWEEP,Kind.NORMAL,true)==15&&duration(Skill.SWEEP,Kind.NORMAL,true)==20&&slow(Skill.SWEEP,Kind.ELITE,true)==0&&slow(Skill.SWEEP,Kind.NORMAL,false)==0);
        var p=new V(0,1,0);var f=new V(1,0,0);ok(semicircle(p,new V(0,1,5),1,0)&&!semicircle(p,new V(-.001,1,4),1,0)&&!semicircle(p,new V(0,1,5.01),1,0));
        ok(wake(p,f,new Body(new V(2,.8,.99),new V(3,1.2,1.1)))!=null&&wake(p,f,new Body(new V(2,.8,1.01),new V(3,1.2,1.1)))==null&&wake(p,f,new Body(new V(9.001,.8,0),new V(10,1.2,.4)))==null);
        System.out.println("PASS F059 native closed Peck100/16, Wake75/9x2, Talon one 60t launch, Sweep95/r5, Reclaim145/180/18 exact stationary; exact slow lanes");
    }
}
