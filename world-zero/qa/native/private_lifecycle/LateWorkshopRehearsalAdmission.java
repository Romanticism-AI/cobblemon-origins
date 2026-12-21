package origins.qa.lifecycle;
import java.util.UUID;
import net.minecraft.server.MinecraftServer;

/** Distinct 32-pack menu-enabled source review. Geometry equals the 31
 * predecessor but the actual loaded pack set and operator permit do not. */
final class LateWorkshopRehearsalAdmission{
    static final String LEVEL="ORIGINS-Staged-Late-Workshop-OFF";
    static final String ARCHIVE="e2b46f3b9dc5d2e8dbeb7d29fe436f98dabca6c8b23387e917730ae298469913";
    static final String GEOMETRY=LateCommercialRehearsalAdmission.GEOMETRY;
    static final String INPUT="c6cba140e9bb7e4cbb237df9727f05f2d16eb287dd1ae06b04be3f142267c1a6";
    static final String PACKSET="7fcafc0a9dcf674bb65f8423778afc3bd721287241658e31006b860596d5a985";
    record Request(Object server,UUID run,UUID savedWorld,long tick){}
    record Review(Request request,String archive,String geometry,String input,String packset,int regions,int loaded,
        boolean exactInstalled,boolean independentlyApproved,boolean nativeModsVerified,boolean defaultGatesObserved){}
    @FunctionalInterface interface Authority{
        Review current(Request q);
        default LateNativePackInventory.NativeRead nativeRegistry(Request q){return null;}
    }
    static boolean shape(Review r,Request q){
        return r!=null&&q!=null&&r.request==q&&ARCHIVE.equals(r.archive)&&GEOMETRY.equals(r.geometry)&&INPUT.equals(r.input)
            &&PACKSET.equals(r.packset)&&r.regions==55&&r.loaded==32&&r.exactInstalled&&r.independentlyApproved&&r.nativeModsVerified&&r.defaultGatesObserved;
    }
    static boolean verifiedLive(Authority a,MinecraftServer s,UUID run,UUID world,long tick){
        if(a==null||s==null||run==null||world==null||run.equals(world)||run.equals(new UUID(0,0))||world.equals(new UUID(0,0))||tick<0)return false;
        var q=new Request(s,run,world,tick);
        try{
            if(!shape(a.current(q),q))return false;
            var r=a.nativeRegistry(q);
            return r!=null&&r.workshop()&&r.exact(s,tick)&&GEOMETRY.equals(r.geometry())&&PACKSET.equals(r.packset());
        }catch(RuntimeException|LinkageError denied){return false;}
    }
}
