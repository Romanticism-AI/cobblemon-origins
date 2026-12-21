package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.TideSlidePolicy.*;
/** OFF bounded forward sweep plan over exact dry-support/body collision, not an actual position write. */
final class BagonForwardSweep{
    static final double MAX=3,CONTACT_CLEARANCE=.01;
    enum End{FIRST_HOSTILE,BLOCKED_BODY,BLOCKED_PATH,CLEAR}
    record Body(UUID entity,UUID pokemon,Object actor,Box box,boolean hostile){
        boolean valid(){return entity!=null&&!entity.equals(new UUID(0,0))&&actor!=null&&box!=null&&box.valid()&&(!hostile||pokemon!=null&&!pokemon.equals(new UUID(0,0)));}}
    record Frame(V feet,Box body,Box leash,double fx,double fz){
        boolean valid(){return feet!=null&&feet.valid()&&body!=null&&body.valid()&&body.inside(leash)&&Math.abs(feet.x()-(body.x0()+body.x1())/2)<EPS&&Math.abs(feet.z()-(body.z0()+body.z1())/2)<EPS&&Math.abs(feet.y()-body.y0())<EPS&&Math.abs(feet.y()-Math.rint(feet.y()))<EPS
            &&body.x1()-body.x0()<=.75&&body.z1()-body.z0()<=.75&&body.y1()-body.y0()>=1.7&&body.y1()-body.y0()<=2.1&&Double.isFinite(fx)&&Double.isFinite(fz)&&Math.abs(Math.hypot(fx,fz)-1)<EPS;}}
    record Plan(V arrival,double traveled,End end,Body first,Box swept){}
    static Double entry(Box actor,Box target,double fx,double fz){
        if(actor==null||target==null||!actor.valid()||!target.valid()||actor.y1()<=target.y0()||actor.y0()>=target.y1()||!Double.isFinite(fx)||!Double.isFinite(fz)||Math.abs(Math.hypot(fx,fz)-1)>EPS)return null;
        double lo=Double.NEGATIVE_INFINITY,hi=Double.POSITIVE_INFINITY;double[] a0={actor.x0(),actor.z0()},a1={actor.x1(),actor.z1()},b0={target.x0(),target.z0()},b1={target.x1(),target.z1()},d={fx,fz};
        for(int i=0;i<2;i++){if(Math.abs(d[i])<1e-12){if(a1[i]<=b0[i]||a0[i]>=b1[i])return null;continue;}double p=(b0[i]-a1[i])/d[i],q=(b1[i]-a0[i])/d[i];lo=Math.max(lo,Math.min(p,q));hi=Math.min(hi,Math.max(p,q));}
        double start=Math.max(0,lo);return hi>start&&start<=MAX?start:null;
    }
    private static boolean known(Box b,Ground g){int x0=(int)Math.floor(b.x0()),x1=(int)Math.floor(Math.nextDown(b.x1())),z0=(int)Math.floor(b.z0()),z1=(int)Math.floor(Math.nextDown(b.z1()));
        if(x1-x0>5||z1-z0>5)return false;for(int x=x0-1;x<=x1+1;x++)for(int z=z0-1;z<=z1+1;z++)if(!g.loaded(x,z))return false;return true;}
    private static boolean safe(Frame f,double d,Ground g){var box=f.body.union(f.body.offset(d*f.fx,d*f.fz));if(!box.inside(f.leash)||!known(box,g))return false;int x0=(int)Math.floor(box.x0()),x1=(int)Math.floor(Math.nextDown(box.x1())),z0=(int)Math.floor(box.z0()),z1=(int)Math.floor(Math.nextDown(box.z1())),y0=(int)Math.rint(box.y0()),y1=(int)Math.floor(Math.nextDown(box.y1()));
        if(y0<=-64||y1-y0>2)return false;for(int x=x0;x<=x1;x++)for(int z=z0;z<=z1;z++){if(!g.drySupport(x,y0-1,z))return false;for(int y=y0;y<=y1;y++)if(!g.dryAir(x,y,z))return false;}return g.collisionFree(box);}
    static Plan sweep(Frame f,List<Body> bodies,Ground g){
        if(f==null||!f.valid()||bodies==null||bodies.size()>128||g==null||!known(f.body.union(f.body.offset(MAX*f.fx,MAX*f.fz)),g)||!safe(f,0,g))return null;
        var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();var objects=new IdentityHashMap<Object,Boolean>();Body first=null;double nearest=MAX+1;
        for(var b:bodies){if(b==null||!b.valid()||!ids.add(b.entity)||objects.put(b.actor,Boolean.TRUE)!=null||b.pokemon!=null&&!mons.add(b.pokemon))return null;var hit=entry(f.body,b.box,f.fx,f.fz);if(hit==null)continue;
            if(Math.abs(hit-nearest)<1e-7)return null;if(hit<nearest){nearest=hit;first=b;}}
        double want=first==null?MAX:Math.max(0,nearest-CONTACT_CLEARANCE);End end;double d;
        if(safe(f,want,g)){d=want;end=first==null?End.CLEAR:first.hostile?End.FIRST_HOSTILE:End.BLOCKED_BODY;}
        else{double lo=0,hi=want;for(int i=0;i<30;i++){double m=(lo+hi)/2;if(safe(f,m,g))lo=m;else hi=m;}d=Math.max(0,lo-1e-6);if(!safe(f,d,g))return null;end=End.BLOCKED_PATH;first=null;}
        var arrived=new V(f.feet.x()+d*f.fx,f.feet.y(),f.feet.z()+d*f.fz);return arrived.valid()?new Plan(arrived,d,end,end==End.FIRST_HOSTILE?first:null,f.body.union(f.body.offset(d*f.fx,d*f.fz))):null;
    }
}
