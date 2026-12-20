package origins.partybond.root;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7822;
import net.minecraft.server.MinecraftServer;

/** Candidate captures only an audit proposal. It cannot mint/restore NativeHunterDamageIngress.Permit. */
final class NativeHunterGrantCapture {
    /** From a future independently approved native encounter host, not packets/scoreboard/species/nearby mobs.
     * Proposed affinity is a request and is not proof of an actual active Normal/Flying mapping. */
    record Encounter(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity entity,Pokemon specimen,
                     Object exactNativeSession,UUID deployment,UUID boot,UUID encounterId,UUID request,UUID realm,
                     UUID proposedPidgey,HunterGrantAudit.Requested requested,int tick,int expires) {
        boolean same(Encounter y){
            return y!=null&&server==y.server&&world==y.world&&actor==y.actor&&entity==y.entity&&specimen==y.specimen
                &&exactNativeSession==y.exactNativeSession&&equals(y);
        }
    }
    @FunctionalInterface interface IndependentEncounter {
        /** Stable, exact private runtime evidence for this encounter and boot, no I/O or writes.
         * It does not attest active affinity, which is still unavailable. No implementation is shipped. */
        Encounter current(PrivateHunterDamageHost.Admitted admitted);
    }
    static final class Prepared {
        private final HunterGrantAudit.Proposal proposal;
        private final Thread serverThread;
        private Prepared(HunterGrantAudit.Proposal row){proposal=row;serverThread=Thread.currentThread();}
        HunterGrantAuditStore.Change persist(HunterGrantAuditStore store){
            if(store==null||Thread.currentThread()==serverThread)return HunterGrantAuditStore.Change.REFUSED;
            return store.record(proposal);
        }
        HunterGrantAuditStore.Change retire(HunterGrantAuditStore store){
            if(store==null||Thread.currentThread()==serverThread)return HunterGrantAuditStore.Change.REFUSED;
            return store.retire(proposal);
        }
        HunterGrantAuditStore.Status inspect(HunterGrantAuditStore store){
            if(store==null||Thread.currentThread()==serverThread)return HunterGrantAuditStore.Status.REFUSED;
            return store.inspect(proposal);
        }
        @Override public String toString(){return "[typed Hunter audit candidate, not authority]";}
    }
    private final MinecraftServer server;
    private final PrivateHunterSessionObserver observer;
    private final NativeRootBondEligibility roots;
    private final IndependentEncounter encounter;
    private boolean checking;

    private NativeHunterGrantCapture(MinecraftServer s,PrivateHunterSessionObserver o,
                NativeRootBondEligibility r,IndependentEncounter e){
        server=s;observer=o;roots=r;encounter=e;
    }
    static NativeHunterGrantCapture candidateOnly(boolean requested,MinecraftServer s,
            PrivateHunterSessionObserver o,Path exactRootManifest,IndependentEncounter e)throws IOException{
        if(!requested)return null;
        if(s==null||!s.method_18854()||o==null||e==null||exactRootManifest==null)
            throw new IOException("independently admitted native Hunter encounter source required");
        return new NativeHunterGrantCapture(s,o,
            NativeRootBondEligibility.candidateOnly(true,s,exactRootManifest,o::nativeSession),e);
    }
    Prepared capture(class_3218 w,class_3222 actor,PokemonEntity target,int tick){
        if(!server.method_18854()||checking||server.method_3780()!=tick)return null;
        checking=true;
        try{
            var a=observer.current(server,w,actor,target,tick);
            if(a==null||!(a.nativeSession() instanceof class_7822 signed))return null;
            var frame=encounter.current(a);
            if(frame==null||frame.server()!=server||frame.world()!=w||frame.actor()!=actor
                ||frame.entity()!=target||frame.specimen()!=a.exactPokemon()||frame.exactNativeSession()!=signed
                ||!a.deployment().equals(frame.deployment())||frame.tick()!=tick)return null;
            var p=roots.observe(w,actor,tick,frame.proposedPidgey());
            if(p==null||p.role()!=RootBondPolicy.PlayerClass.HUNTER||p.decision().reason()!=RootBondPolicy.Reason.BASE_ELIGIBLE
                ||!"F004".equals(p.decision().family())||p.ownership()==null||p.ownership().session()!=signed)return null;
            var recheck=observer.current(server,w,actor,target,tick);
            if(!a.sameLease(recheck)||!frame.same(encounter.current(recheck)))return null;
            var finalRoot=roots.observe(w,actor,tick,frame.proposedPidgey());
            if(finalRoot==null||finalRoot.role()!=p.role()||!p.decision().equals(finalRoot.decision())
                ||!p.ownership().same(finalRoot.ownership())
                ||!a.sameLease(observer.current(server,w,actor,target,tick)))return null;
            var row=new HunterGrantAudit.Proposal(a.deployment(),frame.boot(),signed.comp_1085(),actor.method_5667(),
                frame.proposedPidgey(),target.method_5667(),a.exactPokemon().getUuid(),frame.encounterId(),frame.request(),
                frame.realm(),tick,frame.expires(),frame.requested());
            return row.valid()?new Prepared(row):null;
        }catch(RuntimeException|LinkageError denied){return null;}
        finally{checking=false;}
    }
}
