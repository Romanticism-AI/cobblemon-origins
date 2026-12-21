package origins.partybond.root;
import static origins.partybond.root.ShinxPursuitGround.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class ShinxPursuitGroundTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    static Tick tick(Object m,int t,double from,double to,double prey,Kind k){return new Tick(m,new Object(),new Object(),new Object(),k==Kind.VOLUNTARY?new Object():null,t,new V(from,64,0),new V(to,64,0),new V(prey,64,0),k,true,true,true,true);}
    public static void main(String[] args){var route=new ShinxPursuitGround();var m=new Object();route.begin(m,new V(0,64,0),10);
        ok(route.advance(tick(m,11,0,0,3,Kind.STATIONARY))&&Boolean.FALSE.equals(route.qualifies(m,new V(0,64,0),new V(3,64,0),11)));
        ok(route.advance(tick(m,12,0,1,3,Kind.VOLUNTARY))&&route.advance(tick(m,13,1,2,4,Kind.VOLUNTARY))&&Boolean.TRUE.equals(route.qualifies(m,new V(2,64,0),new V(4,64,0),13)));
        ok(route.advance(tick(m,14,2,1,4,Kind.VOLUNTARY))&&Boolean.FALSE.equals(route.qualifies(m,new V(1,64,0),new V(4,64,0),14)));
        ok(!route.advance(tick(m,16,1,3,4,Kind.VOLUNTARY))&&route.qualifies(m,new V(3,64,0),new V(4,64,0),16)==null);
        route.begin(m,new V(0,64,0),20);var x=tick(m,21,0,1,4,Kind.VOLUNTARY);ok(route.advance(x)&&!route.advance(x));System.out.println("PASS F056 exact voluntary net toward, target motion alone zero, retreat subtract, missed/replayed callback unknown");}
}
