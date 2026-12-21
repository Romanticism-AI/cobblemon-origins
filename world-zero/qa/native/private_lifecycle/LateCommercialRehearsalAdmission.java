package origins.qa.lifecycle;
import java.util.UUID;
import net.minecraft.server.MinecraftServer;

/** Independent 31-pack late geometry private deployment, always OFF by default.
 * Exact staged bytes have only vanilla enabled and confer no live authority. */
final class LateCommercialRehearsalAdmission{
    static final String LEVEL="ORIGINS-Staged-Late-Commercial-OFF";
    static final String ARCHIVE="94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260";
    static final String GEOMETRY="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
    static final String QUAL="90dc9e5bc8470a6878ead43d05e8a08739629d8edb2190bf2ddc1d647d1d4605";
    static final String COMMERCIAL="889cf7b41ff257d345987e5b48a8d8da131efeb90becf7ded21e005b0964a968";
    static final String PACKSET="26edf36ef479fcb516d81ae44f7254cb4aa05ce7cddc681fe93b3952ba4b2b9c";
    record Request(Object server,UUID run,UUID savedWorld,long tick){}
    record Review(Request request,String archive,String geometry,String qualification,String commercial,String actualPackset,
        int regions,int loadedPacks,boolean exactInstalledWorld,boolean actualLoadedPacksVerified,
        boolean independentlyApprovedSpecificPrivateActivation,boolean nativeStackVerified,
        boolean noAuthAlteringProxyOrMods,boolean observedFreshLoadGatesClosed){}
    @FunctionalInterface interface Authority{
        Review current(Request request);
        /** Real server-thread observation only from the typed native registry;
         * an unimplemented host or claimed boolean alone never qualifies. */
        default LateNativePackInventory.NativeRead actualNativeRegistry(Request request){return null;}
    }
    private static boolean requestValid(Authority authority,Object server,UUID run,UUID savedWorld,long tick){
        return authority!=null&&server!=null&&run!=null&&savedWorld!=null&&!run.equals(savedWorld)&&tick>=0
            &&!run.equals(new UUID(0,0))&&!savedWorld.equals(new UUID(0,0));
    }
    private static boolean valid(Review r,Request q){
        return r!=null&&r.request==q&&ARCHIVE.equals(r.archive)&&GEOMETRY.equals(r.geometry)
            &&QUAL.equals(r.qualification)&&COMMERCIAL.equals(r.commercial)&&PACKSET.equals(r.actualPackset)
            &&r.regions==55&&r.loadedPacks==31&&r.exactInstalledWorld&&r.actualLoadedPacksVerified
            &&r.independentlyApprovedSpecificPrivateActivation&&r.nativeStackVerified
            &&r.noAuthAlteringProxyOrMods&&r.observedFreshLoadGatesClosed;
    }
    /** Pure shape comparison for closed tests; never used for actual lifecycle activation. */
    static boolean verified(Authority authority,Object server,UUID run,UUID savedWorld,long tick){
        if(!requestValid(authority,server,run,savedWorld,tick))return false;
        var q=new Request(server,run,savedWorld,tick);
        try{return valid(authority.current(q),q);}catch(RuntimeException|LinkageError denied){return false;}
    }
    static boolean verifiedLive(Authority authority,MinecraftServer server,UUID run,UUID savedWorld,long tick){
        if(!requestValid(authority,server,run,savedWorld,tick))return false;
        var q=new Request(server,run,savedWorld,tick);
        try{
            var r=authority.current(q);if(!valid(r,q))return false;
            var nativeRead=authority.actualNativeRegistry(q);
            return nativeRead!=null&&nativeRead.exact(server,tick)&&GEOMETRY.equals(nativeRead.geometry())
                &&PACKSET.equals(nativeRead.packset());
        }catch(RuntimeException|LinkageError denied){return false;}
    }
}
