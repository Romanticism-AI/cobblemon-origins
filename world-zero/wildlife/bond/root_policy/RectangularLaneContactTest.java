package origins.partybond.root;
import static origins.partybond.root.RectangularLaneContact.*;
import static origins.partybond.root.PidgeyKeenEye.*;
final class RectangularLaneContactTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    static Body box(double x,double z,double X,double Z){return new Body(new V(x,0,z),new V(X,1,Z));}
    public static void main(String[] args){var eye=new V(0,1,0);ok(rockFurrow(eye,1,0,box(4.9,.99,5.1,1.1))!=null&&rockFurrow(eye,1,0,box(5.001,0,5.1,.2))==null&&rockFurrow(eye,1,0,box(2,1.001,3,1.1))==null&&rockFurrow(eye,1,0,box(-.2,-.1,-.01,.1))==null);
        double n=Math.sqrt(.5);ok(rockFurrow(eye,n,n,box(2.8,2.8,3,3))!=null&&rockFurrow(eye,n,n,box(3.7,3.7,3.8,3.8))==null&&rockFurrow(eye,n,n,box(0,3,1,4))==null&&rockFurrow(eye,2,0,box(1,0,2,1))==null);
        System.out.println("PASS F063 exact oriented rectangle5x2 AABB clipping, square corner, flat front/back and diagonal, no capsule approximation");}
}
