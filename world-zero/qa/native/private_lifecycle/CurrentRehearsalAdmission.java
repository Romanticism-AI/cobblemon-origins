package origins.qa.lifecycle;

import java.util.UUID;

/** Explicit current-build custody contract; neither verifies a login nor mints host authority. */
final class CurrentRehearsalAdmission {
    static final String ARCHIVE="cbe3e092444c7a75544a20d1519de581206b88ec5c4f48fae67b274b7398ef44";
    static final String GEOMETRY="7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95";
    static final String RUNTIME="d1be49b99360a0a124b176f58436a1b18efe9abccacf3e48d7531e1a8313fa6d";
    static final String PACKSET="ca997ac5e6672db3ca9680dc681b396bdbe6bf5e48eefe3b2c046a31e6eb67c2";
    record Request(Object server, UUID run, UUID world, long serverTick) {}
    record Review(Request request,String archive,String geometry,String runtime,String loadedPackset,
                  int regions,int packs,boolean independentlyVerifiedWorld,boolean approvedStack,
                  boolean exactLoadedPacks,boolean noAuthAlteringProxyOrMods,boolean privateScope) {}
    @FunctionalInterface interface Authority { Review current(Request request); }
    private static boolean uuid(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    static boolean verified(Authority authority,Object server,UUID run,UUID world,long tick){
        if(authority==null||server==null||!uuid(run)||!uuid(world)||run.equals(world)||tick<0)return false;
        var q=new Request(server,run,world,tick);
        try{
            var r=authority.current(q);
            return r!=null&&r.request==q&&ARCHIVE.equals(r.archive)&&GEOMETRY.equals(r.geometry)
                &&RUNTIME.equals(r.runtime)&&PACKSET.equals(r.loadedPackset)&&r.regions==42&&r.packs==18
                &&r.independentlyVerifiedWorld&&r.approvedStack&&r.exactLoadedPacks
                &&r.noAuthAlteringProxyOrMods&&r.privateScope;
        }catch(RuntimeException|LinkageError refused){return false;}
    }
}
