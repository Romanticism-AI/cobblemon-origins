package origins.nativeproof;
import java.util.*;
/** Process-local cross-host physical slot/original fence. V1 remains exclusive;
 * only two explicit same-scope V2 roles may coexist. No callbacks under lock. */
final class Stage33PopulationModeFence {
    enum Mode{ORDINARY_V1,CAPTURE_V2} // legacy detached exclusive fixture; actual V2 uses claimV2
    enum Role{ORDINARY_PVW,CAPTURE_ONLY}
    record V2Seat(FiftyRegionalAdmission.Scope scope,Role mode,String slot,long generation,UUID entity,UUID pokemon,
                  UUID captureActor,UUID captureSession,UUID reservation){
        boolean valid(){
            if(scope==null||!scope.exact()||mode==null||FiftyStage33Roster.exact(slot)==null||generation<=0||generation>=(1L<<62)
                ||!FiftyRegionalAdmission.real(entity)||!FiftyRegionalAdmission.real(pokemon)||entity.equals(pokemon))return false;
            if(mode==Role.ORDINARY_PVW)return captureActor==null&&captureSession==null&&reservation==null;
            return FiftyRegionalAdmission.real(captureActor)&&FiftyRegionalAdmission.real(captureSession)&&FiftyRegionalAdmission.real(reservation)
                &&new HashSet<>(List.of(entity,pokemon,captureActor,captureSession,reservation)).size()==5;
        }
        List<UUID> aliases(){return mode==Role.CAPTURE_ONLY?List.of(entity,pokemon,captureActor,captureSession,reservation):List.of(entity,pokemon);}
    }
    private static final IdentityHashMap<Object,Mode> LEGACY=new IdentityHashMap<>();
    private static final IdentityHashMap<Object,Cohort> V2=new IdentityHashMap<>();
    private static final class Cohort{
        final FiftyRegionalAdmission.Scope scope;final EnumSet<Role> roles=EnumSet.noneOf(Role.class);
        final Map<String,V2Seat> held=new HashMap<>();
        Cohort(FiftyRegionalAdmission.Scope s){scope=s;}
    }
    static synchronized boolean claim(Object server,Mode mode){
        if(server==null||mode==null||LEGACY.containsKey(server)||V2.containsKey(server))return false;
        LEGACY.put(server,mode);return true;
    }
    static synchronized void release(Object server,Mode mode){LEGACY.remove(server,mode);}
    static synchronized boolean v2Active(Object server){return V2.containsKey(server);}
    static synchronized boolean claimV2(Object server,FiftyRegionalAdmission.Scope scope,Role role){
        if(server==null||scope==null||!scope.exact()||role==null||LEGACY.containsKey(server))return false;
        var c=V2.get(server);
        if(c==null){c=new Cohort(scope);V2.put(server,c);}
        if(!scope.equals(c.scope)||!c.roles.add(role))return false;
        // A stopped/uncertain role with surviving rows must not be remounted.
        if(c.held.values().stream().anyMatch(x->x.mode==role)){c.roles.remove(role);return false;}
        return true;
    }
    static synchronized boolean reserveV2(Object server,V2Seat x){
        var c=V2.get(server);
        if(c==null||x==null||!x.valid()||!c.scope.equals(x.scope)||!c.roles.contains(x.mode)||c.held.size()>=50||c.held.containsKey(x.slot))return false;
        for(var old:c.held.values())if(!Collections.disjoint(old.aliases(),x.aliases()))return false;
        c.held.put(x.slot,x);return true;
    }
    static synchronized boolean exactV2(Object server,V2Seat x){
        var c=V2.get(server);return c!=null&&x!=null&&x.equals(c.held.get(x.slot))&&c.roles.contains(x.mode);
    }
    static synchronized boolean retireV2(Object server,V2Seat x){
        var c=V2.get(server);return c!=null&&x!=null&&c.roles.contains(x.mode)&&c.held.remove(x.slot,x);
    }
    static synchronized boolean releaseV2(Object server,Role role,boolean serverStopping){
        var c=V2.get(server);if(c==null||!c.roles.contains(role))return false;
        if(!serverStopping&&c.held.values().stream().anyMatch(x->x.mode==role))return false;
        c.roles.remove(role);
        // On true server stop no new same server can run. Keep any stopped
        // role's uncertain aliases until the second role also stops.
        if(c.roles.isEmpty())V2.remove(server);
        return true;
    }
    private Stage33PopulationModeFence(){}
}
