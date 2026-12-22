package origins.partybond.root;
import java.util.ArrayList;
import java.util.Collections;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.DreepyDriftline.Lane;

/** Exact finite cylindrical lane versus the actual native target AABB, without centre-only or rounded-cap shortcuts. */
final class DreepyLaneContact{
    private static double dot(double[] a,double[] b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
    private static double clamp(double x,double lo,double hi){return Math.max(lo,Math.min(hi,x));}
    private static double[] arr(V p){return new double[]{p.x(),p.y(),p.z()};}
    private static double[] box(double[] a,double[] d,double t,double[] lo,double[] hi){
        return new double[]{clamp(a[0]+d[0]*t,lo[0],hi[0]),clamp(a[1]+d[1]*t,lo[1],hi[1]),clamp(a[2]+d[2]*t,lo[2],hi[2])};}
    private static double[] subtract(double[] p,double[] q){return new double[]{p[0]-q[0],p[1]-q[1],p[2]-q[2]};}
    private static double radial(double[] point,double[] origin,double[] direction,double t){
        var x=subtract(point,origin);for(int i=0;i<3;i++)x[i]-=direction[i]*t;return dot(x,x);}
    private static double[] cap(double[] a,double[] d,double t,double[] lo,double[] hi,double n2){
        // Closest box point to an axial endpoint constrained to its perpendicular flat cap:
        // p(lambda) = clamp(endpoint + lambda*d, box). Monotonic dot admits bisection.
        double[] origin=new double[]{a[0]+t*d[0],a[1]+t*d[1],a[2]+t*d[2]};
        double min=0,max=0;double first=0,last=0;
        for(int k=0;k<3;k++){
            min+=d[k]*(d[k]>=0?lo[k]-origin[k]:hi[k]-origin[k]);max+=d[k]*(d[k]>=0?hi[k]-origin[k]:lo[k]-origin[k]);
            if(d[k]!=0){
                double u=(lo[k]-origin[k])/d[k],v=(hi[k]-origin[k])/d[k];first=Math.min(first,Math.min(u,v));last=Math.max(last,Math.max(u,v));
            }
        }
        if(min>0||max<0)return null;
        for(int i=0;i<100;i++){
            double k=first+(last-first)/2;double[] p=box(origin,d,k,lo,hi);
            if(dot(subtract(p,origin),d)<0)first=k;else last=k;
        }
        double[] p=box(origin,d,first+(last-first)/2,lo,hi);
        return Math.abs(dot(subtract(p,a),d)-t*n2)<=Math.max(1,n2)*1e-12?p:null;
    }
    static V contact(Lane lane,V minimum,V maximum){return contact(lane,minimum,maximum,.625);}
    static V fuecocoChorusContact(Lane lane,V minimum,V maximum){return lane!=null&&lane.halfWidth()==1.25?contact(lane,minimum,maximum,1.25):null;}
    static V poliwagRushContact(Lane lane,V minimum,V maximum){return lane!=null&&lane.halfWidth()==.85?contact(lane,minimum,maximum,.85):null;}
    static V growlitheVolleyContact(Lane lane,V minimum,V maximum){return lane!=null&&lane.halfWidth()==1.5?contact(lane,minimum,maximum,1.5):null;}
    static V charmanderFirelineContact(Lane lane,V minimum,V maximum){return lane!=null&&lane.halfWidth()==1?contact(lane,minimum,maximum,1):null;}
    static V weedleSilkContact(Lane lane,V minimum,V maximum){return lane!=null&&lane.halfWidth()==.75?contact(lane,minimum,maximum,.75):null;}
    static V turtwigRazorLeafContact(Lane lane,V minimum,V maximum){return lane!=null&&lane.halfWidth()==.7?contact(lane,minimum,maximum,.7):null;}
    static V starlyDiveContact(Lane lane,V minimum,V maximum){return lane!=null&&lane.halfWidth()==.8?contact(lane,minimum,maximum,.8):null;}
    static V swinubProbeContact(Lane lane,V minimum,V maximum){return lane!=null&&lane.halfWidth()==.7?contact(lane,minimum,maximum,.7):null;}
    static V swinubTrailContact(Lane lane,V minimum,V maximum){return lane!=null&&lane.halfWidth()==.75?contact(lane,minimum,maximum,.75):null;}
    static V spearowWakeContact(Lane lane,V minimum,V maximum){return lane!=null&&lane.halfWidth()==1?contact(lane,minimum,maximum,1):null;}
    static V featherRushContact(Lane lane,V minimum,V maximum){return lane!=null&&lane.halfWidth()==.85?contact(lane,minimum,maximum,.85):null;}
    static V fluxBridgeContact(Lane lane,V minimum,V maximum){return lane!=null&&lane.halfWidth()==1.3?contact(lane,minimum,maximum,1.3):null;}
    private static V contact(Lane lane,V minimum,V maximum,double reviewedMax){
        if(lane==null||lane.from()==null||lane.to()==null||minimum==null||maximum==null||!lane.from().valid()||!lane.to().valid()
            ||!minimum.valid()||!maximum.valid()||!Double.isFinite(lane.halfWidth())||lane.halfWidth()<0||lane.halfWidth()>reviewedMax)return null;
        var a=arr(lane.from());var d=subtract(arr(lane.to()),a);var lo=arr(minimum);var hi=arr(maximum);
        for(int k=0;k<3;k++)if(lo[k]>hi[k])return null;
        double n2=dot(d,d);if(n2<1e-12||!Double.isFinite(n2))return null;
        // Minimize segment to AABB distance on each interval of constant clamp status.
        var knots=new ArrayList<Double>();knots.add(0d);knots.add(1d);
        for(int k=0;k<3;k++)if(d[k]!=0)for(double x:new double[]{lo[k],hi[k]}){double t=(x-a[k])/d[k];if(t>0&&t<1)knots.add(t);}
        Collections.sort(knots);
        double best=Double.POSITIVE_INFINITY;double[] selected=null;
        for(int i=1;i<knots.size();i++){
            double left=knots.get(i-1),right=knots.get(i),mid=(left+right)/2,slope=0,intercept=0;
            for(int k=0;k<3;k++){
                double x=a[k]+mid*d[k],boundary=x<lo[k]?lo[k]:x>hi[k]?hi[k]:Double.NaN;
                if(!Double.isNaN(boundary)){slope+=d[k]*d[k];intercept+=d[k]*(a[k]-boundary);}
            }
            double optimum=slope>0?clamp(-intercept/slope,left,right):mid;
            for(double t:new double[]{left,optimum,right}){
                var p=box(a,d,t,lo,hi);double projection=dot(subtract(p,a),d)/n2;
                if(projection<0||projection>1)continue;
                double squared=radial(p,a,d,projection);
                if(squared<best){best=squared;selected=p;}
            }
        }
        // End caps are planes, not hemispheres; recover points at their intersection with the box.
        for(double t:new double[]{0,1}){
            var p=cap(a,d,t,lo,hi,n2);if(p==null)continue;
            double projection=dot(subtract(p,a),d)/n2;
            if(projection<0||projection>1)continue; // never emit an out-of-lane proof due to floating point
            double squared=radial(p,a,d,projection);
            if(squared<best){best=squared;selected=p;}
        }
        return selected!=null&&best<=lane.halfWidth()*lane.halfWidth()+1e-12?new V(selected[0],selected[1],selected[2]):null;
    }
}
