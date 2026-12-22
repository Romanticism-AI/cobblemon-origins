package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** Detached exact native-plan segment-to-AABB contact geometry. */
final class SouthernDashGeometry{
 private static double clip(double x,double lo,double hi){return Math.max(lo,Math.min(hi,x));}
 record Closest(V center,V at,double horizontalSquared){}
 // Exact closest point of planar segment against target AABB in x/z, including endpoints.
 static Closest closest(V start,V end,Body target){
    if(start==null||end==null||target==null||!start.valid()||!end.valid()||!target.includes(target.min()))return null;
    double dx=end.x()-start.x(),dz=end.z()-start.z();var lo=target.min();var hi=target.max();var breaks=new TreeSet<Double>();breaks.add(0d);breaks.add(1d);
    if(dx!=0)for(double x:new double[]{lo.x(),hi.x()}){double t=(x-start.x())/dx;if(t>0&&t<1)breaks.add(t);}
    if(dz!=0)for(double z:new double[]{lo.z(),hi.z()}){double t=(z-start.z())/dz;if(t>0&&t<1)breaks.add(t);}
    var ts=new ArrayList<>(breaks);double best=Double.POSITIVE_INFINITY,bestT=0;
    for(int i=0;i<ts.size()-1;i++){double l=ts.get(i),r=ts.get(i+1),mid=(l+r)/2,x=start.x()+mid*dx,z=start.z()+mid*dz;
      double bx=x<lo.x()?lo.x():x>hi.x()?hi.x():Double.NaN,bz=z<lo.z()?lo.z():z>hi.z()?hi.z():Double.NaN;
      double denom=(Double.isNaN(bx)?0:dx*dx)+(Double.isNaN(bz)?0:dz*dz),num=(Double.isNaN(bx)?0:dx*(bx-start.x()))+(Double.isNaN(bz)?0:dz*(bz-start.z()));
      double t=denom>0?clip(num/denom,l,r):l;double xx=start.x()+t*dx,zz=start.z()+t*dz,ax=xx-clip(xx,lo.x(),hi.x()),az=zz-clip(zz,lo.z(),hi.z()),d=ax*ax+az*az;if(d<best){best=d;bestT=t;}}
    var center=new V(start.x()+dx*bestT,start.y(),start.z()+dz*bestT);var at=new V(clip(center.x(),lo.x(),hi.x()),clip(center.y(),lo.y(),hi.y()),clip(center.z(),lo.z(),hi.z()));return new Closest(center,at,best);}
}
