package origins.partybond.root;
import static origins.partybond.root.NativeMagnemitePolarBridge.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeMagnemitePolarBridgeTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.PIN).state()==State.OFF);
        ok(Skill.PIN.cast==5&&Skill.PIN.cd==80&&Skill.SHOCK.cast==5&&Skill.SHOCK.cd==80&&Skill.BRIDGE.cast==10&&Skill.BRIDGE.cd==300);
        ok(percent(Skill.SHOCK,false,false)==105&&percent(Skill.SHOCK,true,true)==123&&percent(Skill.BRIDGE,true,false)==160&&percent(Skill.BRIDGE,false,false)==105);
        var a=new V(0,0,0);var b=new V(8,0,0);
        ok(separation(a,b)&&separation(a,new V(2,0,0))&&!separation(a,new V(1.99,0,0))&&!separation(a,new V(8.01,0,0)));
        ok(crosses(a,b,new V(4,0,0))&&!crosses(a,b,new V(4,.01,0))&&!crosses(a,b,new V(8.01,0,0)));
        var cut=clip(a,b,new V(4,0,0));ok(cut!=null&&cut.x()<4&&cut.x()>3.998&&clip(a,b,new V(4,.1,0))==null);
        System.out.println("PASS F047 closed exact 2/8 pole spacing, finite exact dual crossing, obstruction clipping, 5/5/10t, 80/80/300t, 105/123 shock and 160/105 bridge");
    }
}
