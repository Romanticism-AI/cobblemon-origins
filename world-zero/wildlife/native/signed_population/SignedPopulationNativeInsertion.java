package origins.population.signed;

import origins.gustbreak.GustbreakInsertionCorrelation;

import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import java.util.concurrent.atomic.AtomicReferenceArray;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1297;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_238;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_7822;
import net.minecraft.class_7923;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;

/** Explicit private one-shot for independently signed beds; no initializer or repeated spawn loop. */
final class SignedPopulationNativeInsertion {
    private static final AtomicReference<SignedPopulationNativeInsertion> ACTIVE=new AtomicReference<>();
    private enum Listeners { NEW, INSTALLED, POISONED }
    private static Listeners listeners=Listeners.NEW;
    private static boolean preparing;
    enum Result { NOT_READY, FENCED, QUEUED_B }
    interface PrivateIssuer {
        // Both witnesses must be independently verified by the future private operator.
        // No legacy datapack, tag, score, request packet or static file can authorize this.
        Object retained(MinecraftServer s,class_3218 w,SignedPopulationJournal.Key exact,
                        SignedPopulationIdentityFence.Scope sameRetainedFence,long savedTick);
        Demand current(class_3218 w,class_3222 actor,SignedPopulationSite h,long savedTick);
        /** No existing issuer silently promotes a newly proposed wildlife site. */
        default boolean approvedProposal(MinecraftServer s,class_3218 w,SignedPopulationJournal.Key exact,
                        SignedPopulationIdentityFence.Scope sameRetainedFence,long savedTick){return false;}
        default boolean approvedRattata(MinecraftServer s,class_3218 w,SignedPopulationJournal.Key exact,
                        SignedPopulationIdentityFence.Scope sameRetainedFence,long savedTick){return false;}
        default boolean approvedPidgey(MinecraftServer s,class_3218 w,SignedPopulationJournal.Key exact,
                        SignedPopulationIdentityFence.Scope sameRetainedFence,long savedTick){return false;}
        default boolean approvedHoothoot(MinecraftServer s,class_3218 w,SignedPopulationJournal.Key exact,
                        SignedPopulationIdentityFence.Scope sameRetainedFence,long savedTick){return false;}
        default boolean approvedChingling(MinecraftServer s,class_3218 w,SignedPopulationJournal.Key exact,
                        SignedPopulationIdentityFence.Scope sameRetainedFence,long savedTick){return false;}
        default boolean approvedCleffa(MinecraftServer s,class_3218 w,SignedPopulationJournal.Key exact,
                        SignedPopulationIdentityFence.Scope sameRetainedFence,long savedTick){return false;}
        default boolean approvedWeedle(MinecraftServer s,class_3218 w,SignedPopulationJournal.Key exact,
                        SignedPopulationIdentityFence.Scope sameRetainedFence,long savedTick){return false;}
        default boolean approvedCommercialHoverSpecies(MinecraftServer s,class_3218 w,SignedPopulationJournal.Key exact,
                        SignedPopulationIdentityFence.Scope sameRetainedFence,long savedTick){return false;}
        default boolean approvedNewCommercialSpecies(MinecraftServer s,class_3218 w,SignedPopulationJournal.Key exact,
                        SignedPopulationIdentityFence.Scope sameRetainedFence,long savedTick){return false;}
        default boolean approvedCommercialMap(MinecraftServer s,class_3218 w,SignedPopulationJournal.Key exact,
                        SignedPopulationIdentityFence.Scope sameRetainedFence,long savedTick){return false;}
        default boolean approvedCurrentMap(MinecraftServer s,class_3218 w,SignedPopulationJournal.Key exact,
                        SignedPopulationIdentityFence.Scope sameRetainedFence,long savedTick){return false;}
        default boolean approvedFinalMap(MinecraftServer s,class_3218 w,SignedPopulationJournal.Key exact,
                        SignedPopulationIdentityFence.Scope sameRetainedFence,long savedTick){return false;}
        default boolean approvedLaterMap(MinecraftServer s,class_3218 w,SignedPopulationJournal.Key exact,
                        SignedPopulationIdentityFence.Scope sameRetainedFence,long savedTick){return false;}
    }
    record Demand(UUID actualPlayer,class_7822 actualSession,Object optIn,int realm,int level,
                  long savedTick,boolean livingAdventure,boolean entrySafe) {}
    private record Borrowed(class_3222 actor,class_3244 handler,class_2535 channel,class_7822 signed,
                    SignedPopulationSite site,PokemonEntity entity,Pokemon pokemon,Object optIn,
                    SignedPopulationQueue.Ticket ticket){}
    private final MinecraftServer server;
    private final class_3218 world;
    private final SignedPopulationQueue queue;
    private final PrivateIssuer issuer;
    private final Object review;
    private final Field transport;
    private final GustbreakInsertionCorrelation correlation=new GustbreakInsertionCorrelation();
    private volatile Borrowed request;
    private volatile boolean revoked;
    private boolean inspecting, managedPreparationSpent;

    private SignedPopulationNativeInsertion(MinecraftServer s,class_3218 w,SignedPopulationQueue j,PrivateIssuer i,
                    Object r,Field f){server=s;world=w;queue=j;issuer=i;review=r;transport=f;}

    static synchronized SignedPopulationNativeInsertion arm(boolean requested,MinecraftServer s,class_3218 w,
                    SignedPopulationQueue j,PrivateIssuer i){
        if(!requested||s==null||w==null||j==null||i==null||!j.available()||!s.method_18854()
            ||preparing||ACTIVE.get()!=null||listeners==Listeners.POISONED)return null;
        preparing=true;
        try{
            if(!privateRuntime(s,w)||!pins()||legacyPresent(w,j.key.site()))return null;
            var f=class_8609.class.getDeclaredField("field_45013");
            if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
            long t=w.method_8510();
            var verified=t<0||j.key.site().proposalOnly()&&!proposalApproved(i,s,w,j.key,j.identityScope,t)
                    ||j.key.laterMap()&&!i.approvedLaterMap(s,w,j.key,j.identityScope,t)
                    ||j.key.finalMap()&&!i.approvedFinalMap(s,w,j.key,j.identityScope,t)
                    ||j.key.currentMap()&&!i.approvedCurrentMap(s,w,j.key,j.identityScope,t)
                    ||j.key.commercialMap()&&!i.approvedCommercialMap(s,w,j.key,j.identityScope,t)
                    ?null:i.retained(s,w,j.key,j.identityScope,t);
            if(verified==null||w.method_8510()!=t||!j.attachOnce())return null;
            var instance=new SignedPopulationNativeInsertion(s,w,j,i,verified,f);
            boolean owns=false;
            try{
                if(listeners==Listeners.NEW){
                    listeners=Listeners.POISONED;
                    register();
                    listeners=Listeners.INSTALLED;
                }
                owns=instance.current(t)&&ACTIVE.compareAndSet(null,instance);
                return owns?instance:null;
            }finally{if(!owns)instance.close();}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return null;}
        finally{preparing=false;}
    }
    private static void register(){
        ServerEntityEvents.ENTITY_LOAD.register(SignedPopulationNativeInsertion::nativeLoaded);
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{
            var a=ACTIVE.get();if(a!=null&&a.server.method_18854())a.correlation.unloaded(w,e);
        });
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{
            var a=ACTIVE.get();var x=a==null?null:a.request;
            if(x!=null&&a.server==s&&x.handler()==h)a.close();
        });
        ServerLifecycleEvents.SERVER_STOPPING.register(s->{
            var a=ACTIVE.get();if(a!=null&&a.server==s)a.close();
        });
    }
    void close(){
        revoked=true;
        var x=request;
        if(x!=null)queue.fence(x.ticket());
        ACTIVE.compareAndSet(this,null);
        queue.requestClose();
    }

    /** Explicit managed factory preflight; no entity creation, add, filesystem or new authority. */
    SignedPopulationSite claimManagedPreparation(class_3218 exactWorld,class_3222 who){
        return claimManagedPreparation(exactWorld,who,false);
    }
    SignedPopulationSite claimManagedHoverPreparation(class_3218 exactWorld,class_3222 who){
        return claimManagedPreparation(exactWorld,who,true);
    }
    private SignedPopulationSite claimManagedPreparation(class_3218 exactWorld,class_3222 who,boolean hover){
        if(revoked||inspecting||managedPreparationSpent||exactWorld!=world||who==null||request!=null
                ||!server.method_18854()||ACTIVE.get()!=this)return null;
        inspecting=true;
        try{
            long now=world.method_8510();
            var handler=who.field_13987;
            if(handler==null||!current(now))return null;
            var channel=(class_2535)transport.get(handler);
            var site=queue.key.site();
            if(site.hoverProposal()!=hover)return null;
            if(seat(who,handler,channel,who.method_45163(),site,now)==null)return null;
            for(int x=site.bed.x()-site.bedRadius();x<=site.bed.x()+site.bedRadius();x++)for(int z=site.bed.z()-site.bedRadius();z<=site.bed.z()+site.bedRadius();z++)
                if(!tread(new SignedPopulationSite.Feet(x,site.bed.y(),z)))return null;
            if(revoked||world.method_8510()!=now||ACTIVE.get()!=this)return null;
            managedPreparationSpent=true;
            return site;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return null;}
        finally{inspecting=false;}
    }
    SignedPopulationQueue.Phase retainedStatus(SignedPopulationQueue.Ticket ticket){return queue.status(ticket);}
    boolean retainedWorkerStopped(){return queue.workerStopped();}
    boolean managedLive(){return !revoked&&ACTIVE.get()==this;}
    /** Recheck the already borrowed seat during the bounded disk preparation window. */
    boolean managedStillCurrent(SignedPopulationQueue.Ticket ticket){
        var x=request;
        if(!managedLive()||inspecting||!server.method_18854()||x==null||x.ticket()!=ticket)return false;
        inspecting=true;
        try{
            long now=world.method_8510();
            return current(now)&&seat(x.actor(),x.handler(),x.channel(),x.signed(),x.site(),now)==x.optIn()
                &&original(x.site(),x.entity(),x.pokemon(),false)&&landingClear(x.site(),x.entity())
                &&managedLive()&&world.method_8510()==now;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return false;}
        finally{inspecting=false;}
    }

    /** Explicit private operator request for a supplied already prepared original, never a search or creation. */
    SignedPopulationQueue.Ticket offer(class_3222 who,SignedPopulationSite site,PokemonEntity fresh,int delay){
        if(revoked||inspecting||!server.method_18854()||ACTIVE.get()!=this||request!=null
            ||who==null||site==null||site!=queue.key.site()||fresh==null||delay<6||delay>24)return null;
        inspecting=true;
        try{
            long now=world.method_8510();
            var handler=who.field_13987;
            if(handler==null)return null;
            var channel=(class_2535)transport.get(handler);
            var signed=who.method_45163();
            var specimen=fresh.getPokemon();
            if(!current(now))return null;
            var optIn=seat(who,handler,channel,signed,site,now);
            if(optIn==null||!original(site,fresh,specimen,false)||!landingClear(site,fresh)
                ||world.method_8510()!=now||revoked)return null;
            var ticket=queue.submit(now,now+delay,fresh.method_5667(),specimen.getUuid());
            if(ticket==null)return null;
            request=new Borrowed(who,handler,channel,signed,site,fresh,specimen,optIn,ticket);
            if(revoked||ACTIVE.get()!=this){queue.fence(ticket);return null;}
            return ticket;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return null;}
        finally{inspecting=false;}
    }

    /** The private host may call this explicitly at the selected saved tick. No scheduled tick handler. */
    Result attempt(SignedPopulationQueue.Ticket ticket){
        var x=request;
        if(revoked||inspecting||!server.method_18854()||ACTIVE.get()!=this||x==null||x.ticket()!=ticket)return Result.FENCED;
        long now=world.method_8510();
        if(now<ticket.original.savedTick())return Result.NOT_READY;
        if(now>ticket.original.savedTick()||!queue.claim(ticket,now)){queue.fence(ticket);request=null;return Result.FENCED;}
        inspecting=true;
        GustbreakInsertionCorrelation.Expected frame=null;
        try{
            if(!current(now)||seat(x.actor(),x.handler(),x.channel(),x.signed(),x.site(),now)!=x.optIn()
                ||!original(x.site(),x.entity(),x.pokemon(),false)||!landingClear(x.site(),x.entity())
                ||!ticket.original.entity().equals(x.entity().method_5667())||!ticket.original.pokemon().equals(x.pokemon().getUuid())
                ||world.method_8510()!=now||revoked||ACTIVE.get()!=this)return Result.FENCED;
            frame=new GustbreakInsertionCorrelation.Expected(world,x.entity(),x.pokemon(),ticket.original.entity(),ticket.original.pokemon(),now);
            if(!correlation.begin(frame))return Result.FENCED;
            boolean inserted=world.method_18768(x.entity()); // exactly one native add, never reissued
            boolean nativeOriginal=!revoked&&ACTIVE.get()==this&&world.method_8510()==now
                &&original(x.site(),x.entity(),x.pokemon(),true)&&current(now)
                &&seat(x.actor(),x.handler(),x.channel(),x.signed(),x.site(),now)==x.optIn()
                &&original(x.site(),x.entity(),x.pokemon(),true)&&world.method_8510()==now;
            if(!correlation.finish(frame,inserted,nativeOriginal))return Result.FENCED;
            return queue.commit(ticket,now,ticket.original.entity(),ticket.original.pokemon())?Result.QUEUED_B:Result.FENCED;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return Result.FENCED;}
        finally{
            if(frame!=null)correlation.finish(frame,false,false);
            queue.fence(ticket); // preserves B already queued; otherwise keeps durable P quarantined
            request=null;inspecting=false;
        }
    }
    private static void nativeLoaded(class_1297 e,class_3218 w){
        var a=ACTIVE.get();
        if(a==null||!a.server.method_18854()||!a.inspecting||a.request==null)return;
        if(!(e instanceof PokemonEntity p))return;
        try{
            var mon=p.getPokemon();
            a.correlation.loaded(w,p,mon,p.method_5667(),mon==null?null:mon.getUuid(),w.method_8510());
        }catch(RuntimeException|LinkageError denied){
            a.correlation.unloaded(w,e); // poison only the exact active candidate; never disrupt Minecraft's add
        }
    }
    private static boolean proposalApproved(PrivateIssuer i,MinecraftServer s,class_3218 w,SignedPopulationJournal.Key key,
            SignedPopulationIdentityFence.Scope fence,long time){
        return key.site().hoverProposal()?i.approvedCommercialHoverSpecies(s,w,key,fence,time):key.site().newCommercialProposal()?i.approvedNewCommercialSpecies(s,w,key,fence,time):key.site().rattataProposal()?i.approvedRattata(s,w,key,fence,time):key.site().pidgeyProposal()?i.approvedPidgey(s,w,key,fence,time):key.site().hoothootProposal()?i.approvedHoothoot(s,w,key,fence,time):key.site().chinglingProposal()?i.approvedChingling(s,w,key,fence,time):key.site().cleffaProposal()?i.approvedCleffa(s,w,key,fence,time):key.site().weedleProposal()?i.approvedWeedle(s,w,key,fence,time):i.approvedProposal(s,w,key,fence,time);
    }
    private boolean current(long now){
        return !revoked&&privateRuntime(server,world)&&queue.available()&&world.method_8510()==now
            &&!legacyPresent(world,queue.key.site())
            &&(!queue.key.site().proposalOnly()||proposalApproved(issuer,server,world,queue.key,queue.identityScope,now))
            &&(!queue.key.laterMap()||issuer.approvedLaterMap(server,world,queue.key,queue.identityScope,now))
            &&(!queue.key.finalMap()||issuer.approvedFinalMap(server,world,queue.key,queue.identityScope,now))
            &&(!queue.key.currentMap()||issuer.approvedCurrentMap(server,world,queue.key,queue.identityScope,now))
            &&(!queue.key.commercialMap()||issuer.approvedCommercialMap(server,world,queue.key,queue.identityScope,now))
            &&issuer.retained(server,world,queue.key,queue.identityScope,now)==review;
    }
    private Object seat(class_3222 a,class_3244 h,class_2535 c,class_7822 signed,SignedPopulationSite site,long tick)
            throws ReflectiveOperationException {
        if(c==null||signed==null||signed.method_51466()||!real(signed.comp_1085())||a.field_13987!=h
            ||h.method_32311()!=a||a.method_45163()!=signed||a.method_37908()!=world||a.method_31481()||!a.method_5805()
            ||a.field_13974.method_14257()!=class_1934.field_9216||transport.get(h)!=c||!c.method_10758()
            ||!c.method_10771()||c.method_10756())return null;
        var p=a.method_7334();var manager=server.method_3760();var addr=c.method_10755();
        if(p==null||!a.method_5667().equals(p.getId())||manager.method_14602(a.method_5667())!=a
            ||!manager.method_14587(p)||manager.method_14569(p)
            ||!(addr instanceof InetSocketAddress ip)||ip.getAddress()==null||!ip.getAddress().isLoopbackAddress())
            return null;
        var stand=site.stand;
        if(!a.method_24828()||!tread(stand)||!groundedEnvelope(site)||!standingAt(a,stand))return null;
        var d=issuer.current(world,a,site,tick);
        return d!=null&&a.method_5667().equals(d.actualPlayer())&&d.actualSession()==signed&&d.optIn()!=null
            &&d.realm()==site.realm&&d.level()>=site.minParticipantLevel()&&d.level()<=10&&d.savedTick()==tick&&d.livingAdventure()&&!d.entrySafe()
            &&a.field_13987==h&&a.method_45163()==signed&&standingAt(a,stand)&&tread(stand)
            &&groundedEnvelope(site)?d.optIn():null;
    }
    static boolean standingAt(class_3222 a,SignedPopulationSite.Feet f){
        double x=a.method_23317()-f.x()-.5,y=a.method_23318()-f.y(),z=a.method_23321()-f.z()-.5;
        return Math.abs(x)<=.45&&Math.abs(y)<=.12&&Math.abs(z)<=.45;
    }
    static boolean legacyPresent(class_3218 w,SignedPopulationSite site){
        var board=w.method_8428();
        // Absence, not a writable positive score, protects the old manifest's separate one-shot budget.
        // A dormant or previously used legacy pack may not coexist in this exact private candidate.
        return site.legacyPresent(name->board.method_1170(name)!=null);
    }
    private boolean original(SignedPopulationSite h,PokemonEntity e,Pokemon p,boolean added){
        if(e==null||p==null||e.getPokemon()!=p||e.method_37908()!=world||!real(e.method_5667())||!real(p.getUuid())
            ||(added?world.method_14190(e.method_5667())!=e:world.method_14190(e.method_5667())!=null)
            ||p.getSpecies()==null||p.getSpecies().getResourceIdentifier()==null
            ||PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())!=p.getSpecies()
            ||!h.species.equals(p.getSpecies().getResourceIdentifier().toString())||p.getForm()!=p.getSpecies().getStandardForm()
            ||p.getLevel()!=h.level||p.getCurrentHealth()<1||!e.method_5805()||e.method_31481()||e.isBattleClone()
            ||p.isBattleClone()||e.getBattleId()!=null||e.isBattling()||!p.isUncatchable()
            ||p.getOwnerUUID()!=null||p.getStoreCoordinates().get()!=null||p.getOriginalTrainer()!=null
            ||p.getOriginalTrainerType()!=OriginalTrainerType.NONE)return false;
        if(h.hoverProposal()&&(!e.canFly()||e.canWalk()))return false;
        return Math.abs(e.method_23317()-(h.bed.x()+.5))<=.125&&Math.abs(e.method_23318()-h.bed.y())<=.125
            &&Math.abs(e.method_23321()-(h.bed.z()+.5))<=.125;
    }
    private boolean groundedEnvelope(SignedPopulationSite site){
        for(var p:site.retreat())if(!tread(p.cell(),p.material()))return false;
        for(var p:site.ray())if(!loaded(p)||!world.method_8320(new class_2338(p.x(),p.y(),p.z())).method_26215())return false;
        var cover=site.cover();
        return exactCover(cover)&&exactCover(site.secondaryCover())&&exactCover(site.tertiaryCover());
    }
    private boolean exactCover(SignedPopulationSite.Block cover){
        return cover==null||(loaded(cover.cell())&&cover.material().equals(blockAt(cover.cell())));
    }
    private boolean loaded(SignedPopulationSite.Feet f){return world.method_8398().method_12123(f.x()>>4,f.z()>>4);}
    private String blockAt(SignedPopulationSite.Feet f){
        var b=world.method_8320(new class_2338(f.x(),f.y(),f.z())).method_26204();
        return class_7923.field_41175.method_10221(b).toString();
    }
    private boolean tread(SignedPopulationSite.Feet f){return tread(f,queue.key.site().footing(f));}
    private boolean tread(SignedPopulationSite.Feet f,String material){
        int x=f.x(),y=f.y(),z=f.z();
        if(material==null||!loaded(f)||!material.equals(blockAt(new SignedPopulationSite.Feet(x,y-1,z))))return false;
        for(int h=y;h<y+3;h++)if(!world.method_8320(new class_2338(x,h,z)).method_26215())return false;
        return true;
    }
    private boolean landingClear(SignedPopulationSite h,PokemonEntity original){
        int x=h.bed.x(),y=h.bed.y(),z=h.bed.z();
        for(int cx=(x-8)>>4;cx<=(x+8)>>4;cx++)for(int cz=(z-8)>>4;cz<=(z+8)>>4;cz++)
            if(!world.method_8398().method_12123(cx,cz))return false;
        for(int i=x-h.bedRadius();i<=x+h.bedRadius();i++)for(int j=z-h.bedRadius();j<=z+h.bedRadius();j++)
            if(!tread(new SignedPopulationSite.Feet(i,y,j)))return false;
        var b=original.method_5829();
        if(!h.bodyContained(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324))return false;
        var pokemon=new class_238(x-8,y-8,z-8,x+9,y+9,z+9);
        var landing=new class_238(x-1.5,y-.1,z-1.5,x+2.5,y+3,z+2.5);
        var players=new class_238(x-4,y-4,z-4,x+5,y+5,z+5);
        return world.method_8333(original,pokemon,e->e instanceof PokemonEntity&&e.method_5805()).isEmpty()
            &&world.method_8333(original,landing,e->e instanceof class_1309&&e.method_5805()).isEmpty()
            &&world.method_8333(original,players,e->e instanceof class_3222&&e.method_5805()).isEmpty();
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    static boolean privateRuntime(MinecraftServer s,class_3218 w){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()
            ||!s.method_43500()||s.method_30002()!=w||w.method_8503()!=s||!w.method_27983().equals(class_1937.field_25179))return false;
        var p=d.method_16705();
        return p.field_16813&&p.field_39018&&p.field_16805&&!p.field_16818&&!p.field_16819&&!p.field_16806
            &&!p.field_44985&&"127.0.0.1".equals(p.field_16829)&&"127.0.0.1".equals(s.method_3819())
            &&"ORIGINS-Private-Rehearsal".equals(p.field_16820)&&s.method_3760().method_14614();
    }
    static boolean pins(){
        return mod("minecraft","1.21.1")&&mod("fabricloader","0.20.1")&&mod("fabric-api","0.116.19+1.21.1")
            &&mod("cobblemon","1.8.4+1.21.1");
    }
    private static boolean mod(String k,String v){
        return FabricLoader.getInstance().getModContainer(k)
            .map(m->v.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
}
