package origins.gustbreak;

import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.util.UUID;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_7923;
import net.minecraft.server.MinecraftServer;

/** Exact durable population identity + actual loaded native individual. No player/grant/permit. */
final class GustbreakNativeManagedLookup {
    /** Future independent retained-world authority, not an inferred world name/path/score. */
    @FunctionalInterface interface RetainedWorld {
        /** Return the same operator-reviewed world identity only while the actual native save is
         * the authorized retained world and exact reviewed region. No I/O or writes on tick. */
        Object current(MinecraftServer server,class_3218 world,UUID journalWorld,String reviewedRegion,long savedTick);
    }
    record Match(GustbreakPopulationJournal.BoundIdentity durable,PokemonEntity nativeEntity,Pokemon nativePokemon,
                 long observedSavedTick) {
        @Override public String toString(){return "[linked Gustbreak specimen only; no encounter owner]";}
    }
    private final GustbreakPopulationJournal journal;
    private final MinecraftServer server;
    private final class_3218 exactWorld;
    private final RetainedWorld verifiedWorld;
    private final Object worldBinding;
    private boolean reading;
    private GustbreakNativeManagedLookup(GustbreakPopulationJournal j,MinecraftServer s,class_3218 w,
                                        RetainedWorld verifier,Object proof){
        journal=j;server=s;exactWorld=w;verifiedWorld=verifier;worldBinding=proof;
    }

    static GustbreakNativeManagedLookup candidateOnly(boolean requested,GustbreakPopulationJournal j,MinecraftServer s,
                                          class_3218 w,RetainedWorld verifier){
        if(!requested||j==null||s==null||w==null||verifier==null||!j.available())return null;
        try{
            if(!privateWorld(s,w)||!release())return null;
            long tick=w.method_8510();
            if(tick<0)return null;
            var binding=verifier.current(s,w,j.world,GustbreakPopulation.REGION,tick);
            return binding==null||w.method_8510()!=tick?null:new GustbreakNativeManagedLookup(j,s,w,verifier,binding);
        }catch(RuntimeException|LinkageError unavailable){return null;}
    }

    /** No entity search/repair, fallback occupant, spawn correlation, or owner/seat issuance. */
    Match query(class_3218 world,GustbreakPopulation.Habitat site,PokemonEntity nativeCandidate){
        if(reading||world!=exactWorld||site==null||nativeCandidate==null||!server.method_18854()||!journal.available())
            return null;
        reading=true;
        try{
            if(!privateWorld(server,world))return null;
            long tick=world.method_8510();
            var first=journal.boundIdentity(site);
            if(first==null||tick<first.boundTick()||!first.entity().equals(nativeCandidate.method_5667())
                ||verifiedWorld.current(server,world,journal.world,GustbreakPopulation.REGION,tick)!=worldBinding)return null;
            var nativePokemon=nativeCandidate.getPokemon();
            var snapshot=inspect(world,site,nativeCandidate,nativePokemon,tick);
            if(!GustbreakManagedJoin.matches(first,snapshot)
                ||verifiedWorld.current(server,world,journal.world,GustbreakPopulation.REGION,tick)!=worldBinding
                ||world.method_8510()!=tick||!first.equals(journal.boundIdentity(site)))return null;
            if(!snapshot.equals(inspect(world,site,nativeCandidate,nativePokemon,tick))||world.method_8510()!=tick
                ||!first.equals(journal.boundIdentity(site)))return null;
            return new Match(first,nativeCandidate,nativePokemon,tick);
        }catch(RuntimeException|LinkageError unavailable){return null;}
        finally{reading=false;}
    }

    record PendingMatch(GustbreakPopulationJournal.PendingIdentity retained,
                        PokemonEntity original,Pokemon nativePokemon,long observedSavedTick) {
        @Override public String toString(){return "[Gustbreak pending witness matched; row remains quarantined]";}
    }

    /** A durable P plus independently retained same-JVM native add evidence can be diagnosed only.
     * It may not promote P, choose an owner, or restore authority after process restart. */
    PendingMatch queryPending(class_3218 actualWorld,GustbreakPopulation.Habitat site,PokemonEntity candidate,
                              GustbreakNativeInsertion.PositiveAdd observedAdd){
        if(reading||actualWorld!=exactWorld||site==null||candidate==null||observedAdd==null
            ||!server.method_18854()||!journal.available())return null;
        reading=true;
        try{
            if(!privateWorld(server,actualWorld))return null;
            long tick=actualWorld.method_8510();
            var pending=journal.pendingIdentity(site);
            var w=observedAdd.read();
            if(pending==null||w.entity()!=candidate||w.server()!=server||w.world()!=actualWorld
                ||tick<pending.savedTick()||!pending.world().equals(w.retainedWorld())
                ||verifiedWorld.current(server,actualWorld,journal.world,GustbreakPopulation.REGION,tick)!=worldBinding)return null;
            var specimen=candidate.getPokemon();
            if(w.pokemon()!=specimen)return null;
            var first=inspect(actualWorld,site,candidate,specimen,tick);
            if(!GustbreakPendingJoin.matches(pending,w,server,actualWorld,candidate,specimen,first)
                ||verifiedWorld.current(server,actualWorld,journal.world,GustbreakPopulation.REGION,tick)!=worldBinding
                ||actualWorld.method_8510()!=tick||!pending.equals(journal.pendingIdentity(site)))return null;
            if(!first.equals(inspect(actualWorld,site,candidate,specimen,tick))||actualWorld.method_8510()!=tick
                ||!pending.equals(journal.pendingIdentity(site)))return null;
            return new PendingMatch(pending,candidate,specimen,tick);
        }catch(RuntimeException|LinkageError unavailable){return null;}
        finally{reading=false;}
    }

    private GustbreakManagedJoin.NativeFrame inspect(class_3218 w,GustbreakPopulation.Habitat site,
                                        PokemonEntity entity,Pokemon specimen,long tick){
        if(specimen==null||entity.getPokemon()!=specimen||entity.method_37908()!=w
            ||w.method_14190(entity.method_5667())!=entity)return null;
        double x=entity.method_23317(),y=entity.method_23318(),z=entity.method_23321();
        double dx=x-(site.x+.5),dy=y-site.y,dz=z-(site.z+.5);
        if(!Double.isFinite(dx+dy+dz)||dx*dx+dy*dy+dz*dz>18*18
            ||!w.method_8398().method_12123(((int)Math.floor(x))>>4,((int)Math.floor(z))>>4))return null;
        var species=specimen.getSpecies();
        var id=species==null?null:species.getResourceIdentifier();
        if(id==null)return null;
        return new GustbreakManagedJoin.NativeFrame(journal.world,site,tick,entity.method_5667(),specimen.getUuid(),
            id.toString(),specimen.getLevel(),PokemonSpecies.getByIdentifier(id)==species
                &&specimen.getForm()==species.getStandardForm()&&!specimen.isBattleClone()&&!entity.isBattleClone(),
            bed(w,site),entity.method_5805()&&!entity.method_31481()&&specimen.getCurrentHealth()>0,
            specimen.getOwnerUUID()==null&&specimen.getStoreCoordinates().get()==null,
            specimen.getOriginalTrainer()==null&&specimen.getOriginalTrainerType()==OriginalTrainerType.NONE,
            entity.getBattleId()==null&&!entity.isBattling(),true);
    }

    private static boolean bed(class_3218 w,GustbreakPopulation.Habitat h){
        if(!w.method_8398().method_12123(h.x>>4,h.z>>4))return false;
        var block=w.method_8320(new class_2338(h.x,h.y-1,h.z)).method_26204();
        if(!("minecraft:"+h.support).equals(class_7923.field_41175.method_10221(block).toString()))return false;
        for(int t=0;t<3;t++)if(!w.method_8320(new class_2338(h.x,h.y+t,h.z)).method_26215())return false;
        return true;
    }
    private static boolean privateWorld(MinecraftServer s,class_3218 w){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()
            ||!s.method_43500()||s.method_30002()!=w||w.method_8503()!=s||!w.method_27983().equals(class_1937.field_25179))return false;
        var p=d.method_16705();
        return p.field_16813&&p.field_39018&&p.field_16805&&!p.field_16818&&!p.field_16819&&!p.field_16806
            &&!p.field_44985&&"127.0.0.1".equals(p.field_16829)&&"127.0.0.1".equals(s.method_3819())
            &&"ORIGINS-Private-Rehearsal".equals(p.field_16820)&&s.method_3760().method_14614();
    }
    private static boolean release(){
        return loaded("minecraft","1.21.1")&&loaded("fabricloader","0.20.1")
            &&loaded("fabric-api","0.116.19+1.21.1")&&loaded("cobblemon","1.8.4+1.21.1");
    }
    private static boolean loaded(String k,String v){
        return FabricLoader.getInstance().getModContainer(k)
            .map(m->v.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
}
