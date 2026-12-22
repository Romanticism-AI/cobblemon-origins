package origins.partybond.root;
import static origins.partybond.root.TideSlidePolicy.*;
final class NativeDiglettBurrowTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 private static Ground ground(int obstruction,int unloaded){return new Ground(){
   public boolean loaded(int x,int z){return x!=unloaded;}
   public boolean drySupport(int x,int y,int z){return true;}
   public boolean dryAir(int x,int y,int z){return x!=obstruction;}
   public boolean collisionFree(Box b){return true;}
 };}
 public static void main(String[] args)throws Exception{
    var off=NativeDiglettBurrow.candidateOnly(false,null,null,null,null,null,null,null,null,null);ok(off.begin(new Object(),0)==NativeDiglettBurrow.Result.OFF);
    var a=new V(0,80,0);var body=new Box(-.3,80,-.3,.3,81.8,.3);var leash=new Box(-8,79,-8,8,90,8);
    var full=NativeDiglettBurrow.sweep(a,body,leash,new V(3.8,80,0),ground(999,999));ok(full!=null&&Math.abs(full.distance()-3.8)<1e-8);
    var clipped=NativeDiglettBurrow.sweep(a,body,leash,new V(3.8,80,0),ground(2,999));ok(clipped!=null&&clipped.arrival().x()<=1.7+1e-8);
    var noLoad=NativeDiglettBurrow.sweep(a,body,leash,new V(3.8,80,0),ground(999,2));ok(noLoad!=null&&noLoad.distance()<1);
    ok(NativeDiglettBurrow.sweep(a,body,leash,new V(3.9,80,0),ground(999,999))==null);
    ok(NativeDiglettBurrow.sweep(a,body,leash,new V(3.8,81,0),ground(999,999))==null);
    ok(NativeDiglettBurrow.sweep(a,body,new Box(-1,79,-1,1,90,1),new V(3.8,80,0),ground(999,999)).distance()<1);
    System.out.println("PASS F090 OFF straight dry swept surface route, obstruction/unloaded/leash shortfall, no elevation or overshoot");
 }
}
