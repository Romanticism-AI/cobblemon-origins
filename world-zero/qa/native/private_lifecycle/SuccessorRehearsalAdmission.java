package origins.qa.lifecycle;
import java.util.UUID;

/** Three exact serial habitat additions on the 55-region OFF rehearsal.
 * V1 retains roof safety; the brighter V2 alternative is intentionally not admitted. */
final class SuccessorRehearsalAdmission {
    static final String LEVEL=ExpandedRehearsalAdmission.LEVEL;
    static final String ARCHIVE="d67a7924ec116208d0763af1972193473cb55b15b204f5917f9f71b8b0453ec7";
    static final String GEOMETRY="860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06";
    static final String FIXED="6d944f67cadff2be51db73fc87f8244526a50a27d539c0eb508a4d4017405835";
    static final String RELATIVE="1038199c911e2a2ee80fce7b65e5163a1901d5b9da81cafd866e21ea76bb30cf";
    static final String ROUTES="a547e9148e8258e2e423845ee6e73d98da7408e105936bc35aceb0f9bb08c7f2";
    record Request(Object server,UUID run,UUID savedWorld,long tick){}
    record Review(Request request,String archive,String geometry,String runtime,String loadedPackset,
                  String fixedAudit,String relativeAudit,String routeAudit,int regions,int packs,
                  boolean exactLiveWorld,boolean exactLoadedPacks,boolean independentlyReviewedNativeStack,
                  boolean noAuthAlteringProxyOrMods,boolean approvedPrivateTestOnly){}
    @FunctionalInterface interface Authority{Review current(Request q);}
    static boolean verified(Authority authority,Object server,UUID run,UUID world,long tick){
        if(authority==null||server==null||run==null||world==null||run.equals(world)
           ||run.equals(new UUID(0,0))||world.equals(new UUID(0,0))||tick<0)return false;
        var q=new Request(server,run,world,tick);
        try{
            var r=authority.current(q);
            return r!=null&&r.request==q&&ARCHIVE.equals(r.archive)&&GEOMETRY.equals(r.geometry)
                &&CurrentRehearsalAdmission.RUNTIME.equals(r.runtime)&&CurrentRehearsalAdmission.PACKSET.equals(r.loadedPackset)
                &&FIXED.equals(r.fixedAudit)&&RELATIVE.equals(r.relativeAudit)&&ROUTES.equals(r.routeAudit)
                &&r.regions==55&&r.packs==18&&r.exactLiveWorld&&r.exactLoadedPacks
                &&r.independentlyReviewedNativeStack&&r.noAuthAlteringProxyOrMods&&r.approvedPrivateTestOnly;
        }catch(RuntimeException|LinkageError refused){return false;}
    }
}
