package origins.partybond.root;
import static origins.partybond.root.NativeShroomishStunSpore.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeShroomishStunSporeTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM).state()==State.OFF&&CAST==5&&CD==200&&nominal(1000)==600);
        ok(slow(Kind.NORMAL)==30&&duration(Kind.NORMAL)==40&&slow(Kind.ELITE)==15&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0&&duration(Kind.IMMUNE)==0);
        var a=new V(0,1,0);ok(cone(a,new V(5,1,0),1,0)&&!cone(a,new V(5.001,1,0),1,0)&&cone(a,new V(3,1,2.0),1,0)&&!cone(a,new V(3,1,2.2),1,0));
        System.out.println("PASS F057 closed exact 60%B Grass, 5t/200t, 5-block 70-degree cone, normal/elite exact 30%40t/15%20t no boss control");
    }
}
