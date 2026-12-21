package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.BagonForwardSweep.*;
import static origins.partybond.root.TideSlidePolicy.*;
final class BagonForwardSweepTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    static Body target(double x,boolean h){return new Body(UUID.randomUUID(),h?UUID.randomUUID():null,new Object(),new Box(x,64,-.3,x+.4,65.8,.3),h);}
    static Ground ground(double barrier,boolean loaded){return new Ground(){public boolean loaded(int x,int z){return loaded;}public boolean drySupport(int x,int y,int z){return true;}public boolean dryAir(int x,int y,int z){return true;}public boolean collisionFree(Box b){return b.x1()<=barrier;}};}
    public static void main(String[] args){var f=new BagonForwardSweep.Frame(new V(0,64,0),new Box(-.3,64,-.3,.3,65.8,.3),new Box(-5,60,-5,10,70,5),1,0);
        var e=target(2,true);var p=sweep(f,List.of(e),ground(9,true));ok(p!=null&&p.end()==End.FIRST_HOSTILE&&p.first()==e&&Math.abs(p.traveled()-1.69)<1e-6);
        var b=target(1,false);var q=sweep(f,List.of(e,b),ground(9,true));ok(q.end()==End.BLOCKED_BODY&&q.first()==null&&q.traveled()<1);
        var c=sweep(f,List.of(e),ground(1,true));ok(c.end()==End.BLOCKED_PATH&&c.first()==null&&c.traveled()<.701);
        ok(sweep(f,List.of(),ground(9,true)).end()==End.CLEAR&&sweep(f,List.of(e),ground(9,false))==null&&sweep(f,List.of(e,e),ground(9,true))==null);
        ok(sweep(f,List.of(target(2,true),target(2,true)),ground(9,true))==null);
        System.out.println("PASS F064 forward swept body first hostile, nonhostile safe stop, terrain path clipped, no unloaded/duplicate/ambiguous collision");}
}
