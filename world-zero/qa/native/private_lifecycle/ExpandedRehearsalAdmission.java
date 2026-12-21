package origins.qa.lifecycle;
import java.util.UUID;

/** Explicit 55-region OFF rehearsal target. This contract never supplies actual host authority. */
final class ExpandedRehearsalAdmission {
    static final String LEVEL="ORIGINS-Expanded-Rehearsal-OFF";
    static final String ARCHIVE="1c190a4f54750fd196981ed30d1b5f14b3be9b90aa5348310edc8384b810c9d9";
    static final String GEOMETRY="bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c";
    static final String FIXED="098bf7818033954c0de463fa24739d3ee194020f50d3e85435adc1bbba15c299";
    static final String ROUTES="b4b6c6714ea7e73c4a5dc21ca7b0245d3a1cb8d6c5326dacec8a819ef8f52ae8";
    record Request(Object server,UUID run,UUID savedWorld,long tick){}
    record Review(Request request,String archive,String geometry,String runtime,String loadedPackset,
                  String fixedAudit,String routeAudit,int regions,int packs,
                  boolean exactLiveWorld,boolean exactLoadedPacks,boolean independentlyReviewedNativeStack,
                  boolean noAuthAlteringProxyOrMods,boolean approvedPrivateTestOnly){}
    @FunctionalInterface interface Authority { Review current(Request ask); }
    static boolean verified(Authority authority,Object server,UUID run,UUID world,long tick){
        if(authority==null||server==null||run==null||world==null||run.equals(world)
           ||run.equals(new UUID(0,0))||world.equals(new UUID(0,0))||tick<0)return false;
        var request=new Request(server,run,world,tick);
        try{
            var r=authority.current(request);
            return r!=null&&r.request==request&&ARCHIVE.equals(r.archive)&&GEOMETRY.equals(r.geometry)
                &&CurrentRehearsalAdmission.RUNTIME.equals(r.runtime)&&CurrentRehearsalAdmission.PACKSET.equals(r.loadedPackset)
                &&FIXED.equals(r.fixedAudit)&&ROUTES.equals(r.routeAudit)&&r.regions==55&&r.packs==18
                &&r.exactLiveWorld&&r.exactLoadedPacks&&r.independentlyReviewedNativeStack
                &&r.noAuthAlteringProxyOrMods&&r.approvedPrivateTestOnly;
        }catch(RuntimeException|LinkageError refused){return false;}
    }
}
