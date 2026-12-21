package origins.qa.lifecycle;
import java.util.IdentityHashMap;
/** OFF ephemeral native executor frame, exact identity, one approved packet object, no command text or dispatch. */
final class NativePlainCommandFence{
    record Frame(Object server,Object world,Object actor,Object handler,Object packet,Object session,Object witness,int tick,long worldTime){}
    private final IdentityHashMap<Object,Boolean> seen=new IdentityHashMap<>();
    private Frame active;private boolean closed;
    NativePlainCommandFence(boolean enabled){closed=!enabled;}
    Frame enter(Object s,Object w,Object a,Object h,Object p,Object session,int t,long worldTime){
        if(closed)return null;
        if(active!=null){close();return null;}
        if(s==null||w==null||a==null||h==null||p==null||session==null||t<0||worldTime<0||seen.size()>=65536||seen.containsKey(p))return null;
        seen.put(p,Boolean.TRUE);active=new Frame(s,w,a,h,p,session,new Object(),t,worldTime);return active;
    }
    Frame current(Object s,Object w,Object a,Object h,Object p,Object session,int t,long worldTime){
        var f=active;return !closed&&f!=null&&f.server==s&&f.world==w&&f.actor==a&&f.handler==h&&f.packet==p&&f.session==session&&f.tick==t&&f.worldTime==worldTime?f:null;
    }
    boolean finish(Frame frame){if(closed||frame==null||active!=frame){close();return false;}active=null;return true;}
    void close(){closed=true;active=null;seen.clear();}
}
