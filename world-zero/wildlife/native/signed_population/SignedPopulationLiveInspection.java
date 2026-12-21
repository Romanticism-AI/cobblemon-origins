package origins.population.signed;

import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.nio.file.Path;
import java.util.UUID;
import net.fabricmc.fabric.api.networking.v1.PlayerLookup;
import net.minecraft.class_1934;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_7822;
import net.minecraft.class_7923;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;
import static origins.population.signed.SignedPopulationNativeInsertion.*;

/** Read-only typed live retained population snapshot. No mount, loading,
 * entity creation, mutation, durable save acknowledgement or payout. */
final class SignedPopulationLiveInspection {
    enum State { REFUSED, BED_UNLOADED_OR_CHANGED, ORIGINAL_NOT_LOADED_OR_ABSENT,
        ORIGINAL_IDENTITY_REJECTED, ORIGINAL_OFF_BED, ORIGINAL_AT_BED_NOT_VISIBLE, ORIGINAL_AT_BED_VISIBLE,
        ORIGINAL_HOVER_PENDING, ORIGINAL_HOVER_NOT_VISIBLE, ORIGINAL_HOVER_VISIBLE }

    record Review(UUID deployment,UUID retainedWorld,Path fence,SignedPopulationSite site,
                  UUID account,class_7822 signedSession,Object exactOptIn,long boundSavedTick,long savedTick,
                  int realm,int level,boolean issuedAdventure,boolean entrySafe){
        boolean same(Review x){
            return x!=null&&deployment.equals(x.deployment)&&retainedWorld.equals(x.retainedWorld)&&fence.equals(x.fence)
                &&site==x.site&&account.equals(x.account)&&signedSession==x.signedSession&&exactOptIn==x.exactOptIn
                &&boundSavedTick==x.boundSavedTick&&savedTick==x.savedTick&&realm==x.realm&&level==x.level
                &&issuedAdventure==x.issuedAdventure&&entrySafe==x.entrySafe;
        }
    }
    @FunctionalInterface interface PrivateHost {
        /** Independent exact retained-world save scope and authenticated issued participant.
         * The observed pair alone is not approval. No request or scoreboard is authority. */
        Review current(MinecraftServer server,class_3218 world,class_3222 actor,SignedPopulationSite site,long savedTick);
        default boolean approvedProposal(MinecraftServer server,class_3218 world,class_3222 actor,
                                         SignedPopulationSite site,long savedTick){return false;}
        default boolean approvedRattata(MinecraftServer server,class_3218 world,class_3222 actor,
                                         SignedPopulationSite site,long savedTick){return false;}
        default boolean approvedPidgey(MinecraftServer server,class_3218 world,class_3222 actor,
                                         SignedPopulationSite site,long savedTick){return false;}
        default boolean approvedHoothoot(MinecraftServer server,class_3218 world,class_3222 actor,
                                         SignedPopulationSite site,long savedTick){return false;}
        default boolean approvedChingling(MinecraftServer server,class_3218 world,class_3222 actor,
                                         SignedPopulationSite site,long savedTick){return false;}
        default boolean approvedCleffa(MinecraftServer server,class_3218 world,class_3222 actor,
                                         SignedPopulationSite site,long savedTick){return false;}
        default boolean approvedWeedle(MinecraftServer server,class_3218 world,class_3222 actor,
                                         SignedPopulationSite site,long savedTick){return false;}
        default boolean approvedCommercialHoverSpecies(MinecraftServer s,class_3218 w,class_3222 a,SignedPopulationSite site,long tick){return false;}
        default boolean approvedNewCommercialSpecies(MinecraftServer s,class_3218 w,class_3222 a,SignedPopulationSite site,long tick){return false;}
        default boolean approvedCommercialMap(MinecraftServer server,class_3218 world,class_3222 actor,
                                         SignedPopulationSite site,long savedTick){return false;}
        default boolean approvedCurrentMap(MinecraftServer server,class_3218 world,class_3222 actor,
                                         SignedPopulationSite site,long savedTick){return false;}
        default boolean approvedFinalMap(MinecraftServer server,class_3218 world,class_3222 actor,
                                         SignedPopulationSite site,long savedTick){return false;}
        default boolean approvedLaterMap(MinecraftServer server,class_3218 world,class_3222 actor,
                                         SignedPopulationSite site,long savedTick){return false;}
    }
    private static final ThreadLocal<Boolean> READING=new ThreadLocal<>();
    private SignedPopulationLiveInspection(){}
    static State inspectPrivate(boolean requested,MinecraftServer server,class_3218 world,class_3222 actor,
            SignedPopulationRetainedOriginal held,PrivateHost host){
        if(!requested||server==null||world==null||actor==null||held==null||host==null
                ||!server.method_18854()||Boolean.TRUE.equals(READING.get()))return State.REFUSED;
        READING.set(true);
        try{
            if(!privateRuntime(server,world)||!pins()||legacyPresent(world,held.site())||actor.field_13987==null)
                return State.REFUSED;
            var field=class_8609.class.getDeclaredField("field_45013");
            if(field.getType()!=class_2535.class||!field.trySetAccessible())return State.REFUSED;
            var handler=actor.field_13987;
            var connection=(class_2535)field.get(handler);
            var session=actor.method_45163();
            long now=world.method_8510();
            if(!exactActor(server,world,actor,handler,connection,session,field,held.site()))return State.REFUSED;
            if(held.site().proposalOnly()&&!proposalApproved(host,server,world,actor,held.site(),now)
                ||held.laterMap()&&!host.approvedLaterMap(server,world,actor,held.site(),now)
                ||held.finalMap()&&!host.approvedFinalMap(server,world,actor,held.site(),now)
                ||held.currentMap()&&!host.approvedCurrentMap(server,world,actor,held.site(),now)
                ||held.commercialMap()&&!host.approvedCommercialMap(server,world,actor,held.site(),now))return State.REFUSED;
            var r=host.current(server,world,actor,held.site(),now);
            if(!valid(r,held,actor,session,now))return State.REFUSED;
            var first=sample(world,actor,held,now);
            // Host check can fail/revoke during a synchronous callback. Recheck
            // exact session, original object, live world clock and assessment.
            if(held.site().proposalOnly()&&!proposalApproved(host,server,world,actor,held.site(),now)
                ||held.laterMap()&&!host.approvedLaterMap(server,world,actor,held.site(),now)
                ||held.finalMap()&&!host.approvedFinalMap(server,world,actor,held.site(),now)
                ||held.currentMap()&&!host.approvedCurrentMap(server,world,actor,held.site(),now)
                ||held.commercialMap()&&!host.approvedCommercialMap(server,world,actor,held.site(),now)
                ||!r.same(host.current(server,world,actor,held.site(),now))
                ||!valid(r,held,actor,session,now)||!privateRuntime(server,world)||legacyPresent(world,held.site())
                ||!exactActor(server,world,actor,handler,connection,session,field,held.site())
                ||world.method_8510()!=now)return State.REFUSED;
            var again=sample(world,actor,held,now);
            if(!first.same(again)||!valid(r,held,actor,session,now)||world.method_8510()!=now)return State.REFUSED;
            return again.state();
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return State.REFUSED;}
        finally{READING.remove();}
    }

    private static boolean proposalApproved(PrivateHost h,MinecraftServer s,class_3218 w,class_3222 a,SignedPopulationSite site,long t){
        return site.hoverProposal()?h.approvedCommercialHoverSpecies(s,w,a,site,t):site.newCommercialProposal()?h.approvedNewCommercialSpecies(s,w,a,site,t):site.rattataProposal()?h.approvedRattata(s,w,a,site,t):site.pidgeyProposal()?h.approvedPidgey(s,w,a,site,t):site.hoothootProposal()?h.approvedHoothoot(s,w,a,site,t):site.chinglingProposal()?h.approvedChingling(s,w,a,site,t):site.cleffaProposal()?h.approvedCleffa(s,w,a,site,t):site.weedleProposal()?h.approvedWeedle(s,w,a,site,t):h.approvedProposal(s,w,a,site,t);
    }
    private static boolean valid(Review r,SignedPopulationRetainedOriginal held,class_3222 a,class_7822 session,long now){
        return r!=null&&r.account()!=null&&r.account().equals(a.method_5667())&&r.signedSession()==session
            &&r.exactOptIn()!=null&&r.boundSavedTick()==held.boundSavedTick()&&r.savedTick()==now
            &&r.site()==held.site()&&r.realm()==held.site().realm&&r.level()>=held.site().minParticipantLevel()
            &&r.level()<=10&&r.issuedAdventure()&&!r.entrySafe()
            &&held.matchesScope(r.deployment(),r.retainedWorld(),r.site(),r.fence(),now);
    }
    private static boolean exactActor(MinecraftServer s,class_3218 w,class_3222 a,class_3244 h,class_2535 c,
            class_7822 signed,Field field,SignedPopulationSite site)throws IllegalAccessException{
        if(h==null||c==null||signed==null||signed.method_51466()||signed.comp_1085()==null
            ||signed.comp_1085().equals(new UUID(0,0))||a.field_13987!=h||field.get(h)!=c
            ||h.method_32311()!=a||a.method_45163()!=signed||a.method_37908()!=w||a.method_31481()||!a.method_5805()
            ||a.field_13974.method_14257()!=class_1934.field_9216||!c.method_10758()||!c.method_10771()||c.method_10756()
            ||!a.method_24828()||!standingAt(a,site.stand)||!tread(w,site.stand,site.footing(site.stand)))return false;
        var profile=a.method_7334();var mgr=s.method_3760();var peer=c.method_10755();
        return profile!=null&&a.method_5667().equals(profile.getId())&&mgr.method_14602(a.method_5667())==a
            &&mgr.method_14587(profile)&&!mgr.method_14569(profile)&&peer instanceof InetSocketAddress ip
            &&ip.getAddress()!=null&&ip.getAddress().isLoopbackAddress();
    }
    private record Sample(State state,Object entity,Object mon){
        boolean same(Sample x){return state==x.state&&entity==x.entity&&mon==x.mon;}
    }
    private static Sample sample(class_3218 w,class_3222 actor,SignedPopulationRetainedOriginal held,long now){
        var site=held.site();
        for(int x=site.bed.x()-site.bedRadius();x<=site.bed.x()+site.bedRadius();x++)for(int z=site.bed.z()-site.bedRadius();z<=site.bed.z()+site.bedRadius();z++){
            var p=new SignedPopulationSite.Feet(x,site.bed.y(),z);
            if(!tread(w,p,site.footing(p)))return new Sample(State.BED_UNLOADED_OR_CHANGED,null,null);
        }
        for(var p:site.retreat())if(!tread(w,p.cell(),p.material()))return new Sample(State.BED_UNLOADED_OR_CHANGED,null,null);
        for(var p:site.ray())if(!loaded(w,p)||!w.method_8320(new class_2338(p.x(),p.y(),p.z())).method_26215())
            return new Sample(State.BED_UNLOADED_OR_CHANGED,null,null);
        var cover=site.cover();
        if(!exactCover(w,cover)||!exactCover(w,site.secondaryCover())||!exactCover(w,site.tertiaryCover()))
            return new Sample(State.BED_UNLOADED_OR_CHANGED,null,null);
        var e=w.method_14190(held.entityLookup()); // loaded-only lookup; never load a chunk
        if(e==null)return new Sample(State.ORIGINAL_NOT_LOADED_OR_ABSENT,null,null);
        if(!(e instanceof PokemonEntity body))return new Sample(State.ORIGINAL_IDENTITY_REJECTED,e,null);
        var p=body.getPokemon();
        if(p==null||!held.matchesOriginal(body.method_5667(),p.getUuid(),now)||body.method_37908()!=w
                ||body.method_31481()||!body.method_5805()||body.isBattleClone()||p.isBattleClone()||body.getBattleId()!=null
                ||body.isBattling()||p.getCurrentHealth()<1||!p.isUncatchable()||p.getOwnerUUID()!=null
                ||p.getOriginalTrainer()!=null||p.getOriginalTrainerType()!=OriginalTrainerType.NONE
                ||p.getStoreCoordinates()==null||p.getStoreCoordinates().get()!=null||p.getSpecies()==null
                ||p.getSpecies().getResourceIdentifier()==null
                ||PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())!=p.getSpecies()
                ||!site.species.equals(p.getSpecies().getResourceIdentifier().toString())
                ||p.getForm()!=p.getSpecies().getStandardForm()||p.getLevel()!=site.level)
            return new Sample(State.ORIGINAL_IDENTITY_REJECTED,body,p);
        var box=body.method_5829();
        if(site.hoverProposal()){
            if(!body.canFly()||body.canWalk())return new Sample(State.ORIGINAL_IDENTITY_REJECTED,body,p);
            boolean genuine=body.isFlying()&&!body.method_24828()&&site.positionedHoverBox(box.field_1323,box.field_1322,box.field_1321,box.field_1320,box.field_1325,box.field_1324,true);
            if(!genuine){
                boolean initial=site.positionedHoverBox(box.field_1323,box.field_1322,box.field_1321,box.field_1320,box.field_1325,box.field_1324,false);
                return new Sample(initial?State.ORIGINAL_HOVER_PENDING:State.ORIGINAL_OFF_BED,body,p);
            }
            boolean seen=actor.method_6057(body)&&body.method_6057(actor)&&PlayerLookup.tracking(body).stream().anyMatch(a->a==actor);
            return new Sample(seen?State.ORIGINAL_HOVER_VISIBLE:State.ORIGINAL_HOVER_NOT_VISIBLE,body,p);
        }
        if((site.hoothootProposal()||site.pidgeyProposal()||site.rattataProposal())&&!site.bodyContained(box.field_1323,box.field_1322,box.field_1321,box.field_1320,box.field_1325,box.field_1324))
            return new Sample(State.ORIGINAL_OFF_BED,body,p);
        if(!body.method_24828()||Math.abs(body.method_23317()-site.bed.x()-.5)>.125
                ||Math.abs(body.method_23318()-site.bed.y())>.125
                ||Math.abs(body.method_23321()-site.bed.z()-.5)>.125)
            return new Sample(State.ORIGINAL_OFF_BED,body,p);
        boolean seen=actor.method_6057(body)&&body.method_6057(actor)&&PlayerLookup.tracking(body).stream().anyMatch(a->a==actor);
        return new Sample(seen?State.ORIGINAL_AT_BED_VISIBLE:State.ORIGINAL_AT_BED_NOT_VISIBLE,body,p);
    }
    private static boolean exactCover(class_3218 w,SignedPopulationSite.Block c){return c==null||loaded(w,c.cell())&&c.material().equals(block(w,c.cell()));}
    private static boolean loaded(class_3218 w,SignedPopulationSite.Feet p){
        return w.method_8398().method_12123(p.x()>>4,p.z()>>4);
    }
    private static String block(class_3218 w,SignedPopulationSite.Feet p){
        return class_7923.field_41175.method_10221(w.method_8320(new class_2338(p.x(),p.y(),p.z())).method_26204()).toString();
    }
    private static boolean tread(class_3218 w,SignedPopulationSite.Feet p,String floor){
        if(floor==null||!loaded(w,p)||!floor.equals(block(w,new SignedPopulationSite.Feet(p.x(),p.y()-1,p.z()))))return false;
        for(int y=0;y<3;y++)if(!w.method_8320(new class_2338(p.x(),p.y()+y,p.z())).method_26215())return false;
        return true;
    }
}
