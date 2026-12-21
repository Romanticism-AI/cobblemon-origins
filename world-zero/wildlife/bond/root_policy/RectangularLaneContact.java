package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** Exact horizontal oriented rectangular footprint vs native AABB, near native body Y. No rounded capsule corners. */
final class RectangularLaneContact{
    private record P(double x,double z){}
    private interface Half{double value(P p);}
    private static List<P> clip(List<P> poly,Half h){var out=new ArrayList<P>();if(poly.isEmpty())return out;P a=poly.getLast();double da=h.value(a);
        for(var b:poly){double db=h.value(b);if((da>=0)!=(db>=0)){double t=da/(da-db);out.add(new P(a.x+(b.x-a.x)*t,a.z+(b.z-a.z)*t));}if(db>=0)out.add(b);a=b;da=db;}return out;}
    static V rockFurrow(V eye,double fx,double fz,Body b){return contact(eye,fx,fz,5,1,b);}
    private static V contact(V eye,double fx,double fz,double len,double half,Body b){
        if(eye==null||!eye.valid()||b==null||b.min()==null||b.max()==null||!b.min().valid()||!b.max().valid()||!Double.isFinite(fx)||!Double.isFinite(fz)||Math.abs(Math.hypot(fx,fz)-1)>1e-6)return null;
        var lo=b.min();var hi=b.max();if(lo.x()>=hi.x()||lo.y()>=hi.y()||lo.z()>=hi.z())return null;
        var poly=List.of(new P(lo.x()-eye.x(),lo.z()-eye.z()),new P(hi.x()-eye.x(),lo.z()-eye.z()),new P(hi.x()-eye.x(),hi.z()-eye.z()),new P(lo.x()-eye.x(),hi.z()-eye.z()));
        poly=clip(poly,p->p.x*fx+p.z*fz);poly=clip(poly,p->len-p.x*fx-p.z*fz);poly=clip(poly,p->half-p.x*fz+p.z*fx);poly=clip(poly,p->half+p.x*fz-p.z*fx);if(poly.isEmpty())return null;
        P best=null;double dist=Double.POSITIVE_INFINITY;
        if(lo.x()<=eye.x()&&eye.x()<=hi.x()&&lo.z()<=eye.z()&&eye.z()<=hi.z())best=new P(0,0);
        else{P a=poly.getLast();for(var q:poly){double dx=q.x-a.x,dz=q.z-a.z,len2=dx*dx+dz*dz;double t=len2==0?0:Math.max(0,Math.min(1,-(a.x*dx+a.z*dz)/len2));
            P p=new P(a.x+t*dx,a.z+t*dz);double n=p.x*p.x+p.z*p.z;if(n<dist){dist=n;best=p;}a=q;}}
        return best==null?null:new V(eye.x()+best.x,Math.max(lo.y(),Math.min(hi.y(),eye.y())),eye.z()+best.z);
    }
}
