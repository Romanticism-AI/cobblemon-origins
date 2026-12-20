package origins.qa.lifecycle;

import java.io.IOException;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3244;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;

/** Typed unregistered callback pair. Not a mod entry point. */
final class FabricPrivateLifecycle {
    private static final String HOSTED="865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6";
    private static final String LEVEL="ORIGINS-Private-Rehearsal";
    record Callbacks(ServerPlayConnectionEvents.Join join,ServerPlayConnectionEvents.Disconnect disconnect,
                     FabricArrivalClassSnapshot.Admission profileAdmission) {}
    private final MinecraftServer instance;
    private final Field playChannel;
    private final PrivateLifecycle state;
    private final Set<UUID> namedPrivateRoster;

    private FabricPrivateLifecycle(MinecraftServer instance,Field playChannel,PrivateLifecycle state,Set<UUID> roster) {
        this.instance=instance; this.playChannel=playChannel; this.state=state; this.namedPrivateRoster=roster;
    }
    /** No event registration. Provisioning is a future explicitly authorized restricted host task.
     * independentlyReviewedDeployment must attest this actual launched save and enabled packs are the
     * reviewed staged build and the pinned native stack has no auth-bypassing mods/proxies.
     * Merely supplying the reviewed archive does not certify the active save. */
    static Callbacks candidateOnly(boolean armed, MinecraftServer instance,Path exactHostedArchive,
                boolean independentlyReviewedDeployment,Set<UUID> testRoster,UUID run,byte[] pseudonymKey,
                PrivateLifecycle.Sink sink) throws IOException,ReflectiveOperationException {
        if(!armed) return new Callbacks((handler,sender,server)->{},(handler,server)->{},(server,world,player,handler,elapsedTick)->null);
        if(!independentlyReviewedDeployment || !runtimePrivate(instance) || instance.method_3788()!=0
                || testRoster==null || testRoster.isEmpty() || testRoster.size()>4
                || testRoster.contains(new UUID(0,0)) || !hostedArchive(exactHostedArchive)
                || !loaded("minecraft","1.21.1") || !loaded("fabricloader","0.20.1")
                || !loaded("fabric-api","0.116.19+1.21.1") || !loaded("cobblemon","1.8.4+1.21.1"))
            throw new IOException("unverified private lifecycle deployment");
        // Same exact pinned server-common field used for the reel ABI. No reflective writes.
        Field f=class_8609.class.getDeclaredField("field_45013");
        if(f.getType()!=class_2535.class || !f.trySetAccessible()) throw new IOException("no exact native play channel");
        var bridge=new FabricPrivateLifecycle(instance,f,new PrivateLifecycle(run,pseudonymKey,sink),
                                               Set.copyOf(testRoster));
        return new Callbacks((handler,sender,server)->bridge.join(handler,server),bridge::leave,bridge::profileAdmission);
    }
    private static boolean loaded(String id,String expected) {
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->m.getMetadata().getVersion().getFriendlyString().equals(expected)).orElse(false);
    }
    static boolean hostedArchive(Path p) throws IOException {
        if(p==null || !Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS) || Files.size(p)>96_000_000) return false;
        try(var stream=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)) {
            var hash=MessageDigest.getInstance("SHA-256");
            var bytes=new byte[32768];
            long size=0;
            for(int got;(got=stream.read(bytes))!=-1;) {
                size+=got;
                if(size>96_000_000) return false;
                hash.update(bytes,0,got);
            }
            return HOSTED.equals(HexFormat.of().formatHex(hash.digest()));
        } catch(NoSuchAlgorithmException e) { throw new IOException("SHA-256 unavailable"); }
    }
    private static boolean runtimePrivate(MinecraftServer server) {
        if(!(server instanceof class_3176 dedicated) || !server.method_18854() || !server.method_3860()
                || !server.method_3828() || server.method_3724() || !server.method_43500()) return false;
        var p=dedicated.method_16705();
        return p.field_16813 && p.field_39018 && p.field_16805 && !p.field_16818 && !p.field_16819
            && !p.field_16806 && !p.field_44985 && "127.0.0.1".equals(p.field_16829)
            && "127.0.0.1".equals(server.method_3819()) && LEVEL.equals(p.field_16820)
            && server.method_3760().method_14614();
    }
    private void join(class_3244 handler,MinecraftServer server) {
        if(server!=instance || handler==null) return;
        try {
            if(!runtimePrivate(server)) { state.invalidate(); return; }
            var channel=(class_2535)playChannel.get(handler);
            var actor=handler.method_32311();
            if(channel==null || actor==null || actor.field_13987!=handler) return;
            state.join(channel,actor.method_5667(),server.method_3780(),facts(server,actor,channel));
        } catch(ReflectiveOperationException | RuntimeException | LinkageError failed) { state.invalidate(); }
    }
    private PrivateLifecycle.Facts facts(MinecraftServer server,class_3222 actor,class_2535 channel) {
        var profile=actor.method_7334();
        if(profile==null || !actor.method_5667().equals(profile.getId())) return null;
        var peer=channel.method_10755();
        var mgr=server.method_3760();
        boolean loop=peer instanceof InetSocketAddress ip && ip.getAddress()!=null && ip.getAddress().isLoopbackAddress();
        return new PrivateLifecycle.Facts(true,true,true,true,loop,channel.method_10758(),channel.method_10771(),
                    channel.method_10756(),mgr.method_14587(profile),mgr.method_14569(profile),
                    namedPrivateRoster.contains(profile.getId()));
    }
    private ArrivalClassSnapshot.Session profileAdmission(MinecraftServer server,class_3218 world,
                                    class_3222 actor,class_3244 handler,int elapsedTick) {
        if(server!=instance || world==null || actor==null || handler==null || !runtimePrivate(server)
                || elapsedTick!=server.method_3780() || server!=world.method_8503() || actor.method_37908()!=world
                || actor.field_13987!=handler || handler.method_32311()!=actor) return null;
        try {
            var channel=(class_2535)playChannel.get(handler);
            var allowed=channel==null?null:facts(server,actor,channel);
            var seat=allowed==null || !allowed.eligible()?null:state.current(channel);
            return seat==null?null:new ArrivalClassSnapshot.Session(seat.actor(),seat.session());
        } catch(ReflectiveOperationException | RuntimeException | LinkageError failed) {
            state.invalidate(); return null;
        }
    }
    private void leave(class_3244 handler,MinecraftServer server) {
        if(server!=instance || handler==null) return;
        try {
            if(!runtimePrivate(server)) { state.invalidate(); return; }
            // The channel need not remain open/encrypted. Only an already admitted exact channel can leave.
            state.leave(playChannel.get(handler),server.method_3780());
        } catch(ReflectiveOperationException | RuntimeException | LinkageError failed) { state.invalidate(); }
    }
}
