package origins.partybond.root;
import static origins.partybond.root.NativeTaillowTwinCut.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeTaillowTwinCutTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);ok(off.cast(new Object(),1,Step.AIM).state()==State.OFF&&CAST==7&&CD==280&&INTERVAL==5&&nominal(1000)==820&&nominal(1000,true,false)==885&&nominal(1000,true,true)==1155&&nominal(1000,false,true)==0);
        var p=new V(0,1,0);ok(cone(p,new V(3.2,1,0),1,0)&&!cone(p,new V(3.201,1,0),1,0)&&cone(p,new V(2,1,1.15),1,0)&&!cone(p,new V(2,1,1.2),1,0));
        System.out.println("PASS F060 native closed Twin Tail 7/280 and +5 second pulse, exact 82%B each /3.2/60deg, exact proposed Guts global8 + first direct25 B coefficient, no inferred lease or relic");}
}
