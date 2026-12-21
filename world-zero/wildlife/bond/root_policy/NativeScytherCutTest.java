package origins.partybond.root;
import static origins.partybond.root.NativeScytherCut.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeScytherCutTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.INSTANT,Skill.CROSS).state()==State.OFF&&!off.advance(1));
        ok(Skill.CROSS.cast==0&&Skill.CROSS.cd==80&&Skill.COUNTER.cast==3&&Skill.COUNTER.cd==100&&Skill.CARVE.cast==10&&Skill.CARVE.cd==280);
        ok(percent(Skill.CROSS,0)==95&&percent(Skill.COUNTER,0)==100&&percent(Skill.CARVE,0)==120&&percent(Skill.CARVE,1)==140&&percent(Skill.CARVE,2)==160&&percent(Skill.CARVE,3)==0);
        var eye=new V(0,1,0);ok(cone(Skill.CROSS,eye,new V(1,1,2),0,1)&&!cone(Skill.COUNTER,eye,new V(1,1,2),0,1)&&cone(Skill.COUNTER,eye,new V(-1,1,2),0,1));
        ok(cone(Skill.CROSS,eye,new V(2,1,-1),1,0)&&!cone(Skill.CROSS,eye,new V(2,1,1),1,0)&&!cone(Skill.CROSS,eye,new V(2,1,1),0,1));
        ok(cone(Skill.CARVE,eye,new V(2,1,2),0,1)&&!cone(Skill.CARVE,eye,new V(2.3,1,2),0,1)&&!cone(Skill.CARVE,eye,new V(0,1,4.001),0,1));
        ok(amount(1000,111)<=1.11&&amount(1000,116)<=1.16&&amount(1000,160)<=1.6&&amount(1000,160)>1.5999);
        System.out.println("PASS F054 native closed 95/100 cuts, first actual opposite-hit Technician +16 same operation,120/140/160 Carve; exact torso-adjacent proposed bias and 95deg base, no approved bias/mount");
    }
}
