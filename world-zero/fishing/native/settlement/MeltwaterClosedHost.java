package origins.fishing;

import java.io.IOException;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.Objects;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicReference;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1268;
import net.minecraft.class_1271;
import net.minecraft.class_1657;
import net.minecraft.class_1799;
import net.minecraft.class_1937;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.server.MinecraftServer;

/** Closed adapter library, NOT a Fabric initializer. All routes are inert until an explicit private handoff. */
final class MeltwaterClosedHost {
    private static final String HOSTED="865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6";
    private static final String WET="a73dbeac51acbd04810eda49860e1a80cc31a76b2fec14563864d053630721aa";
    private static final String LEVEL="ORIGINS-Private-Rehearsal";
    private static final AtomicBoolean SPENT=new AtomicBoolean();
    private static final AtomicReference<MeltwaterClosedHost> ACTIVE=new AtomicReference<>();
    interface ReviewedDeployment {
        /** Private supervisor certifies the exact active save/pack/native composition, not merely files
         * on disk, and the reviewed getter-only mixin with no authentication proxy or bypass.
         * Called on the server thread; must be memory-only. No score or network packet can supply this. */
        boolean stillExact(MinecraftServer server,class_3218 world,UUID deployment);
    }
    interface ReviewedWorldClockDeployment extends ReviewedDeployment {
        /** Independent supervisor proof for this live world/data lineage and V2 journal.
         * Must also prove any retained V1 source is retired. No save or disk I/O on tick. */
        boolean closedClockCutoverStillExact(MinecraftServer server,class_3218 world,UUID deployment);
    }

    private final MinecraftServer server;
    private final class_3218 world;
    private final PrivateMeltwaterLeaseService service;
    private final ReviewedDeployment reviewed;
    private final ReviewedWorldClockDeployment clockReview;
    private final UUID deployment,roster;
    private final Field channelField;
    private final ClosedMeltwaterSession admission;
    private final AtomicBoolean installing=new AtomicBoolean();
    private MeltwaterReadyPublisher publisher;
    private UseItemCallback reel;
    private volatile boolean retired;

    private MeltwaterClosedHost(MinecraftServer server,class_3218 world,UUID deployment,UUID roster, Field field,
            PrivateMeltwaterLeaseService service,ReviewedDeployment reviewed,ReviewedWorldClockDeployment clockReview) {
        this.server=server; this.world=world; this.deployment=deployment; this.roster=roster;
        this.service=service; this.reviewed=reviewed; this.clockReview=clockReview; this.channelField=field;
        this.admission=new ClosedMeltwaterSession(deployment);
    }

    /** Supervisor only; prepare off-thread using an already provisioned private journal.
     * No live admission occurs here; even an exact manifest never counts as native JOIN. */
    static MeltwaterClosedHost prepare(boolean armed,MinecraftServer server,class_3218 world,UUID deployment,
            UUID intendedActor,Path hosted,Path wet,Path exactJournal,boolean posixAndRollbackAttested,
            ReviewedDeployment reviewed) throws IOException,ReflectiveOperationException {
        if(!armed) return null;
        return prepareClosed(server,world,deployment,intendedActor,hosted,wet,exactJournal,
            posixAndRollbackAttested,reviewed,null);
    }

    /** Uncalled opt-in boundary: never prepares a V2 journal from V1 implicitly. */
    static MeltwaterClosedHost prepareWorldClockCandidate(boolean armed,MinecraftServer server,class_3218 world,
            UUID deployment,UUID intendedActor,Path hosted,Path wet,Path exactV2,boolean posixAndRollbackAttested,
            ReviewedWorldClockDeployment reviewed) throws IOException,ReflectiveOperationException {
        if(!armed) return null;
        if(reviewed==null) throw new IOException("independent V2 cutover custody required");
        return prepareClosed(server,world,deployment,intendedActor,hosted,wet,exactV2,
            posixAndRollbackAttested,reviewed,reviewed);
    }

    private static MeltwaterClosedHost prepareClosed(MinecraftServer server,class_3218 world,UUID deployment,
            UUID intendedActor,Path hosted,Path wet,Path exactJournal,boolean posixAndRollbackAttested,
            ReviewedDeployment reviewed,ReviewedWorldClockDeployment clockReview) throws IOException,ReflectiveOperationException {
        if(server==null||world==null||server.method_18854()||!nonzero(deployment)||!nonzero(intendedActor)
            ||reviewed==null||!match(hosted,HOSTED,96_000_000)||!match(wet,WET,2_000_000))
            throw new IOException("private rehearsal inputs or supervisor thread not verified");
        var field=FabricFrostpineReel.exactConnectionField();
        var service=clockReview==null
            ?PrivateMeltwaterLeaseService.open(exactJournal,deployment,world,posixAndRollbackAttested)
            :PrivateMeltwaterLeaseService.openWorldClockCandidate(exactJournal,deployment,world,posixAndRollbackAttested);
        return new MeltwaterClosedHost(server,world,deployment,intendedActor,field,service,reviewed,clockReview);
    }

    /** Trusted host after exact world load, before an invited player connects. No commands or config activator. */
    boolean attach() throws ReflectiveOperationException {
        if(!server.method_18854()||retired||!exact()||server.method_3788()!=0
            ||!loaded("minecraft","1.21.1")||!loaded("fabricloader","0.20.1")
            ||!loaded("fabric-api","0.116.19+1.21.1")||!loaded("cobblemon","1.8.4+1.21.1")
            ||!installing.compareAndSet(false,true)||!SPENT.compareAndSet(false,true)) return false;
        try {
            publisher=clockReview==null
                ?MeltwaterReadyPublisher.candidateOnly(true,service,world,deployment,roster,this::current)
                :MeltwaterReadyPublisher.worldClockCandidateOnly(true,service,world,deployment,roster,this::current);
            var specimen=MeltwaterF005Spawn.candidateOnly(true,service,world);
            reel=FrostpineScopedSettlementCallback.managedSpawnCandidateOnly(true,publisher,specimen);
            // Fabric arrays are append-only. These method references never capture the session,
            // and become inert immediately when detach clears the single guarded slot.
            ServerPlayConnectionEvents.JOIN.register(MeltwaterClosedHost::joined);
            ServerPlayConnectionEvents.DISCONNECT.register(MeltwaterClosedHost::left);
            ServerTickEvents.END_WORLD_TICK.register(MeltwaterClosedHost::tick);
            UseItemCallback.EVENT.register(MeltwaterClosedHost::use);
            ServerLifecycleEvents.SERVER_STOPPING.register(MeltwaterClosedHost::stopping);
            if(ACTIVE.compareAndSet(null,this)) return true;
        } catch(RuntimeException | LinkageError | ReflectiveOperationException failure) {
            detach();
            throw failure;
        }
        detach();
        return false;
    }

    /** Server-thread logical unsubscribe. Clears strong session refs and signals the worker, never waits. */
    void detach() {
        if(!server.method_18854()||retired) return;
        retired=true;
        ACTIVE.compareAndSet(this,null);
        admission.retire();
        if(publisher!=null) publisher.disarm();
        publisher=null; reel=null;
        service.retire();
    }
    /** Supervisor off-thread after detach (or after an unused prep), never invoked by native events. */
    void closeWorker() throws IOException {
        if(server.method_18854()||ACTIVE.get()==this||(!retired&&!installing.compareAndSet(false,true)))
            throw new IOException("detach first; close only off tick");
        service.close();
    }

    private boolean exact() {
        try {
            if(!server.method_18854()||retired||world.method_8503()!=server||server.method_30002()!=world
                ||!class_1937.field_25179.equals(world.method_27983())||!secureListener(server)) return false;
            return reviewed.stillExact(server,world,deployment)
                &&(clockReview==null||clockReview.closedClockCutoverStillExact(server,world,deployment));
        } catch(RuntimeException | LinkageError unverified) { return false; }
    }
    static boolean secureListener(MinecraftServer server) {
        if(!(server instanceof class_3176 dedicated)||!server.method_3860()||!server.method_3828()
            ||server.method_3724()||!server.method_43500()) return false;
        var p=dedicated.method_16705();
        return p.field_16813&&p.field_39018&&p.field_16805&&!p.field_16818&&!p.field_16819
            &&!p.field_16806&&!p.field_44985&&"127.0.0.1".equals(p.field_16829)
            &&"127.0.0.1".equals(server.method_3819())&&LEVEL.equals(p.field_16820)
            &&server.method_3760().method_14614();
    }
    private class_2535 nativeChannel(class_3244 handler) throws IllegalAccessException {
        return handler==null?null:(class_2535)channelField.get(handler);
    }
    private boolean secureOwner(class_3222 p,class_3244 handler,class_2535 channel) {
        if(p==null||handler==null||channel==null||handler.method_32311()!=p||p.field_13987!=handler
            ||p.method_37908()!=world||!roster.equals(p.method_5667())||p.method_31481()
            ||!channel.method_10758()||!channel.method_10771()
            ||channel.method_10756()) return false;
        var profile=p.method_7334();
        var peer=channel.method_10755();
        var mgr=server.method_3760();
        return profile!=null&&roster.equals(profile.getId())&&mgr.method_14587(profile)&&!mgr.method_14569(profile)
            &&peer instanceof InetSocketAddress ip&&ip.getAddress()!=null&&ip.getAddress().isLoopbackAddress();
    }
    private UUID current(class_3218 exactWorld,class_3222 player) {
        if(exactWorld!=world||!exact()||player==null) return null;
        try {
            var h=player.field_13987;
            var c=nativeChannel(h);
            return admission.current(player,h,c,server.method_3760().method_14602(roster)==player&&secureOwner(player,h,c));
        } catch(IllegalAccessException | RuntimeException | LinkageError refused) { return null; }
    }
    private static void joined(class_3244 h,net.fabricmc.fabric.api.networking.v1.PacketSender ignored,MinecraftServer s) {
        var x=ACTIVE.get(); if(x==null||x.server!=s||!x.exact()||h==null) return;
        try {
            var p=h.method_32311(); var c=x.nativeChannel(h);
            x.admission.observeJoin(p,h,c,x.secureOwner(p,h,c),s.method_3780());
        } catch(IllegalAccessException | RuntimeException | LinkageError refused) { x.detach(); }
    }
    private static void left(class_3244 h,MinecraftServer s) {
        var x=ACTIVE.get(); if(x==null||x.server!=s||!s.method_18854()||h==null) return;
        try {
            if(x.admission.leave(h,x.nativeChannel(h))) x.publisher.disconnected(h.method_32311());
        } catch(IllegalAccessException | RuntimeException | LinkageError refused) { x.detach(); }
    }
    private static void tick(class_3218 w) {
        var x=ACTIVE.get(); if(x==null||x.world!=w||!x.server.method_18854()) return;
        if(!x.exact()) { x.detach(); return; }
        try {
            // Pinned JOIN fires before native player-list/UUID map insertion; later actual
            // manager membership on this native tick is required before READY can publish.
            var p=x.server.method_3760().method_14602(x.roster);
            var h=p==null?null:p.field_13987;
            var c=x.nativeChannel(h);
            x.admission.advance(p,h,c,x.secureOwner(p,h,c),x.server.method_3780());
            x.publisher.endTick(w);
        } catch(IllegalAccessException | RuntimeException | LinkageError refused) { x.detach(); }
    }
    private static class_1271<class_1799> use(class_1657 a,class_1937 w,class_1268 hand) {
        var x=ACTIVE.get();
        if(x==null||x.world!=w||!x.server.method_18854()||!(a instanceof class_3222 player))
            return class_1271.method_22430(a.method_5998(hand));
        if(!x.exact()) x.detach();
        else if(x.current(x.world,player)!=null) return x.reel.interact(a,w,hand);
        return class_1271.method_22430(a.method_5998(hand));
    }
    private static void stopping(MinecraftServer s) {
        var x=ACTIVE.get(); if(x!=null&&x.server==s) x.detach();
    }
    private static boolean nonzero(UUID v) { return v!=null&&(v.getMostSignificantBits()!=0||v.getLeastSignificantBits()!=0); }
    private static boolean loaded(String id,String version) {
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->version.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static boolean match(Path p,String sha,int max) throws IOException {
        if(p==null||!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||Files.size(p)>max) return false;
        try(var in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)) {
            var h=MessageDigest.getInstance("SHA-256"); byte[] bytes=new byte[32768]; int n,total=0;
            while((n=in.read(bytes))!=-1) { if((total+=n)>max) return false; h.update(bytes,0,n); }
            return sha.equals(HexFormat.of().formatHex(h.digest()));
        } catch(NoSuchAlgorithmException unavailable) { throw new IOException(unavailable); }
    }
}
