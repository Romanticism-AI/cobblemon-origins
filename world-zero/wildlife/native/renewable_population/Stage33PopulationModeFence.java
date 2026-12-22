package origins.nativeproof;
import java.util.IdentityHashMap;
/** Process-local exclusivity between incompatible old all-ordinary and new
 * isolated mode-capable host. No callbacks while holding this shared lock. */
final class Stage33PopulationModeFence {
    enum Mode{ORDINARY_V1,CAPTURE_V2}
    private static final IdentityHashMap<Object,Mode> ACTIVE=new IdentityHashMap<>();
    static synchronized boolean claim(Object server,Mode mode){
        if(server==null||mode==null||ACTIVE.containsKey(server))return false;
        ACTIVE.put(server,mode);return true;
    }
    static synchronized void release(Object server,Mode mode){ACTIVE.remove(server,mode);}
    private Stage33PopulationModeFence(){}
}
