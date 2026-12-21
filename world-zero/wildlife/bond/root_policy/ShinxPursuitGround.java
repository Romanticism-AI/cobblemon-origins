package origins.partybond.root;
import java.util.IdentityHashMap;
import static origins.partybond.root.PidgeyKeenEye.V;
/** Closed continuous owner displacement record; target motion alone contributes exactly zero. Native adapter owns callback identity and actual correction readback. */
final class ShinxPursuitGround{
    enum Kind{VOLUNTARY,STATIONARY,UNKNOWN}
    record Tick(Object mark,Object classifier,Object before,Object after,Object input,int t,V pre,V post,V prey,Kind kind,boolean whole,boolean ground,boolean noExternal,boolean collision){}
    private final IdentityHashMap<Object,Boolean> callbacks=new IdentityHashMap<>(),inputs=new IdentityHashMap<>();
    private Object mark;private V origin,last;private int since,clock;private double net;private boolean valid;
    void begin(Object m,V p,int t){clear();if(m!=null&&p!=null&&p.valid()&&t>=0){mark=m;origin=last=p;since=clock=t;valid=true;}}
    void clear(){mark=null;origin=last=null;since=clock=-1;net=0;valid=false;}
    private boolean fail(){valid=false;return false;}
    boolean advance(Tick t){
        if(!valid||t==null||t.mark!=mark||t.t!=clock+1||t.pre==null||t.post==null||t.prey==null||!t.pre.valid()||!t.post.valid()||!t.prey.valid()||!last.equals(t.pre)
            ||t.classifier==null||t.before==null||t.after==null||t.before==t.after||t.classifier==t.before||t.classifier==t.after||callbacks.containsKey(t.before)||callbacks.containsKey(t.after)||callbacks.size()>=131072
            ||!t.whole||!t.ground||!t.noExternal||!t.collision)return fail();
        if(t.kind==Kind.VOLUNTARY){if(t.input==null||t.input==t.classifier||t.input==t.before||t.input==t.after||inputs.containsKey(t.input)||inputs.size()>=65536)return fail();
            double a=Math.hypot(t.pre.x()-t.prey.x(),t.pre.z()-t.prey.z()),b=Math.hypot(t.post.x()-t.prey.x(),t.post.z()-t.prey.z());net+=a-b;if(!Double.isFinite(net))return fail();inputs.put(t.input,Boolean.TRUE);}
        else if(t.kind!=Kind.STATIONARY||t.input!=null||!t.pre.equals(t.post))return fail();
        callbacks.put(t.before,Boolean.TRUE);callbacks.put(t.after,Boolean.TRUE);last=t.post;clock=t.t;return true;
    }
    /** null = unknown, not permission to grant or silently underpay the potential bonus. */
    Boolean qualifies(Object m,V current,V prey,int t){if(!valid||m!=mark||current==null||prey==null||!current.valid()||!prey.valid()||t!=clock||!current.equals(last)||t<since||t-since>80)return null;
        double a=Math.hypot(origin.x()-prey.x(),origin.z()-prey.z()),b=Math.hypot(current.x()-prey.x(),current.z()-prey.z());return net>=2&&a-b>=2;}
}
