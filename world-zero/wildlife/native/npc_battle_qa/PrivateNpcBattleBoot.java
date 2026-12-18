package origins.nativeproof;

import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.storage.party.NPCPartyStore;
import com.cobblemon.mod.common.entity.npc.NPCEntity;
import net.fabricmc.api.DedicatedServerModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.server.MinecraftServer;
import java.nio.file.Files;
import java.nio.file.Path;

public final class PrivateNpcBattleBoot implements DedicatedServerModInitializer {
    private static final System.Logger LOG=System.getLogger("origins.npc_battle_qa");
    private static final String LEASE="origins-private-npc-engine-negative-v1";
    private MinecraftServer server;
    private NPCEntity first, second;
    private PrivateNpcBattleNegative.Run battle;
    private int ticks;
    private final boolean nativeChoiceBarrier=Boolean.getBoolean("origins.npc.deferNativeChoice");
    private boolean done;

    @Override public void onInitializeServer() {
        if (!LEASE.equals(System.getProperty("origins.npc.lease"))) return;
        if (!Path.of("").toAbsolutePath().normalize().getFileName().toString().startsWith("origins-npc-negative-")
            || !Files.isRegularFile(Path.of(".npc-proof-disposable"))
            || !Files.notExists(Path.of("private-npc-world"))) {
            throw new IllegalStateException("fresh private fixture directory required");
        }
        ServerLifecycleEvents.SERVER_STARTED.register(s -> server=s);
        ServerTickEvents.END_SERVER_TICK.register(this::tick);
        ServerLifecycleEvents.SERVER_STOPPING.register(s -> {
            if (s==server && !done) finish("ABORT(server stopping)");
        });
    }

    private boolean empty() { return server.method_3760().method_14571().isEmpty(); }
    private void tick(MinecraftServer s) {
        if (s!=server || done) return;
        try {
            if(!empty()) throw new IllegalStateException("nonempty player roster");
            if (++ticks==20) {
                first=spawn(-2,"charmander level=25");
                second=spawn(2,"bulbasaur level=15");
                battle=PrivateNpcBattleNegative.start(new PrivateNpcBattleNegative.FixtureHost() {
                    public boolean isolatedFixture() { return !done && server==s; }
                    public boolean serverThread() { return s.method_18854(); }
                    public boolean playerRosterEmpty() { return empty(); }
                    public boolean exactDisposableNpc(NPCEntity e) {
                        return (e==first || e==second) &&
                            s.method_30002().method_14190(e.method_5667())==e;
                    }
                },first,second,nativeChoiceBarrier);
                LOG.log(System.Logger.Level.INFO,"ORIGINS_NPC_NEGATIVE_STARTED stock native NPCs only");
            }
            if (battle!=null) {
                if(nativeChoiceBarrier){
                    int count=battle.releaseNativeChoiceBarrier();
                    if(count>0)LOG.log(System.Logger.Level.INFO,"ORIGINS_NPC_STOCK_CHOICE_DELIVERY "+count+" tick="+ticks);
                }
                if(Boolean.getBoolean("origins.npc.traceProgress")&&NpcBattleProgress.checkpoint(ticks)) {
                    LOG.log(System.Logger.Level.INFO,"ORIGINS_NPC_PROGRESS "+battle.privateProgress(ticks));
                }
                var result=battle.result();
                if (result.isPresent()) { finish("PASS "+result.orElseThrow()); return; }
            }
            if (ticks>=1200) finish("TIMEOUT(no qualified native end)");
        } catch (Exception e) {
            LOG.log(System.Logger.Level.ERROR,"ORIGINS_NPC_NEGATIVE_ERROR",e);
            finish("FAIL");
        }
    }

    private NPCEntity spawn(int offset,String stock) {
        var world=server.method_30002();
        var origin=world.method_43126();
        var npc=new NPCEntity(world);
        try {
            npc.method_23327(origin.method_10263()+0.5+offset, origin.method_10264(), origin.method_10260()+0.5);
            var mon=PokemonProperties.Companion.parse(stock).create();
            if (mon.getMoveSet().getMoves().isEmpty() || mon.getCurrentHealth()<=0) {
                throw new IllegalStateException("stock species does not have a valid healthy battle set");
            }
            var party=new NPCPartyStore(npc);
            party.set(0,mon);
            party.initialize();
            npc.setParty(party);
            if (party.getNpc()!=npc || npc.getParty()!=party || party.occupied()!=1) {
                throw new IllegalStateException("stock party is not bound to the exact native NPC");
            }
            if (!world.method_8649(npc)) throw new IllegalStateException("real server entity refused");
            return npc;
        } catch(RuntimeException e) { npc.method_31472(); throw e; }
    }

    private void finish(String status) {
        if (done) return;
        done=true;
        try {
            if(battle!=null) battle.close();
        } catch (Exception e) {
            status="FAIL(cleanup)";
            LOG.log(System.Logger.Level.ERROR,"ORIGINS_NPC_NEGATIVE_CLEANUP",e);
        }
        if(first!=null) first.method_31472();
        if(second!=null) second.method_31472();
        LOG.log(System.Logger.Level.INFO,"ORIGINS_NPC_NEGATIVE_RESULT "+status+" ticks="+ticks);
    }
}
