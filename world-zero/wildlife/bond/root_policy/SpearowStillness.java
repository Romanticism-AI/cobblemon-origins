package origins.partybond.root;
import java.util.IdentityHashMap;
import static origins.partybond.root.PidgeyKeenEye.V;
/** Exact independent contiguous stationary whole-tick receipts, native caller proves correction/ground. */
final class SpearowStillness{
    record Tick(Object cue,Object classifier,Object before,Object after,int t,V pre,V post,boolean stationary,boolean whole,boolean ground,boolean noExternal){}
    private Object cue;private V origin;private int start,last;private boolean valid;private final IdentityHashMap<Object,Boolean> seen=new IdentityHashMap<>();
    void begin(Object c,V p,int t){clear();if(c!=null&&p!=null&&p.valid()&&t>=0){cue=c;origin=p;start=last=t;valid=true;}}
    void clear(){cue=null;origin=null;start=last=-1;valid=false;}
    boolean advance(Tick q){if(!valid||q==null||q.cue!=cue||q.t!=last+1||q.classifier==null||q.before==null||q.after==null||q.before==q.after||q.classifier==q.before||q.classifier==q.after||seen.containsKey(q.before)||seen.containsKey(q.after)||seen.size()>=131072||!origin.equals(q.pre)||!origin.equals(q.post)||!q.stationary||!q.whole||!q.ground||!q.noExternal){clear();return false;}seen.put(q.before,Boolean.TRUE);seen.put(q.after,Boolean.TRUE);last=q.t;return true;}
    boolean exact(Object c,V now,int t){return valid&&cue==c&&origin.equals(now)&&last==t&&t-start==9;}
}
