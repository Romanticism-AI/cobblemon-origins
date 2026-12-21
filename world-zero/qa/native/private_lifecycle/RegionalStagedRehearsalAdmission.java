package origins.qa.lifecycle;
import java.util.UUID;

/** Future explicitly authorized 29-pack regional private test deployment.
 * The reviewed source stage itself has all 29 disabled. Its archive, even
 * exact, never constitutes permission or proof of loaded native packs. */
final class RegionalStagedRehearsalAdmission {
    static final String LEVEL="ORIGINS-Staged-Physical-Starters-Cook-OFF";
    static final String ARCHIVE="30111886fb87eea54820a5fc4384c31924dbfa1663a88ba08013f749a0912b75";
    static final String GEOMETRY="02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7";
    static final String REVIEW="f3337de19f6841df17c07d0374fac279e5f13123aa2f74cc9aaadbbc56daa197";
    static final String PACKSET="f8661b0f02bc1c162aa2c1d9439e50bb7a9300570915e3895fbddd38a7b808bc";
    record Request(Object server,UUID run,UUID savedWorld,long tick){}
    record Review(Request request,String exactStagedArchive,String geometry,String reviewedPackArchive,String actualLoadedPackset,
                  int regions,int loadedPacks,boolean exactInstalledWorld,boolean actualLoadedPacksVerified,
                  boolean independentlyApprovedSpecificPrivateActivation,boolean nativeStackVerified,
                  boolean noAuthAlteringProxyOrMods,boolean observedFreshLoadGatesClosed){}
    @FunctionalInterface interface Authority{Review current(Request request);}
    static boolean verified(Authority authority,Object server,UUID run,UUID savedWorld,long tick){
        if(authority==null||server==null||run==null||savedWorld==null||run.equals(savedWorld)||tick<0
           ||run.equals(new UUID(0,0))||savedWorld.equals(new UUID(0,0)))return false;
        var q=new Request(server,run,savedWorld,tick);
        try{
            var r=authority.current(q);
            return r!=null&&r.request==q&&ARCHIVE.equals(r.exactStagedArchive)&&GEOMETRY.equals(r.geometry)
                &&REVIEW.equals(r.reviewedPackArchive)&&PACKSET.equals(r.actualLoadedPackset)&&r.regions==55&&r.loadedPacks==29
                &&r.exactInstalledWorld&&r.actualLoadedPacksVerified&&r.independentlyApprovedSpecificPrivateActivation
                &&r.nativeStackVerified&&r.noAuthAlteringProxyOrMods&&r.observedFreshLoadGatesClosed;
        }catch(RuntimeException|LinkageError refused){return false;}
    }
}
