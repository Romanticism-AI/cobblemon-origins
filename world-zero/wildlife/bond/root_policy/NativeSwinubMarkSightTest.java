package origins.partybond.root;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class NativeSwinubMarkSightTest{
    public static void main(String[] args){
        var good=new Body(new V(9,64,10),new V(11,66,12));
        if(!new V(10,65,11).equals(NativeSwinubMarkSight.aim(good)))throw new AssertionError();
        for(var reject:java.util.List.of(new Body(new V(11,64,10),new V(11,66,12)),
                new Body(new V(0,64,0),new V(9,65,1)),new Body(new V(Double.NaN,64,10),new V(11,66,12)))){
            if(NativeSwinubMarkSight.aim(reject)!=null)throw new AssertionError();
        }
        if(NativeSwinubMarkSight.visible(null,null,null,1,null)!=null)throw new AssertionError();
        System.out.println("PASS typed Swinub body center, impossible geometry and closed native ray refusal");
    }
}
