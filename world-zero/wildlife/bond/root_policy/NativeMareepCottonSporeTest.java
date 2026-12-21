package origins.partybond.root;
import static origins.partybond.root.NativeMareepCottonSpore.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeMareepCottonSporeTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM).state()==State.OFF&&CAST==6&&CD==120&&nominal(1000)==760);
        ok(slow(Kind.NORMAL)==20&&duration(Kind.NORMAL)==40&&slow(Kind.ELITE)==10&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0&&duration(Kind.IMMUNE)==0);
        var a=new V(0,1,0);ok(cone(a,new V(6,1,0),1,0)&&!cone(a,new V(6.001,1,0),1,0)&&cone(a,new V(4,1,2.5),1,0)&&!cone(a,new V(4,1,2.7),1,0));
        System.out.println("PASS F048 closed exact 76%B Grass, 6t/120t, 6-block 65-degree cone, normal/elite exact 20%40t/10%20t no boss control");
    }
}
