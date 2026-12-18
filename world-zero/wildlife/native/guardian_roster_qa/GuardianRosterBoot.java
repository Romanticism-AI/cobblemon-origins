package origins.guardianroster;

import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import net.fabricmc.api.DedicatedServerModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.server.MinecraftServer;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.Properties;

public final class GuardianRosterBoot implements DedicatedServerModInitializer {
    private static final System.Logger LOG=System.getLogger("origins.guardian.roster");
    static final String LEASE="origins-private-guardian-proposal-readiness-v1";
    @Override public void onInitializeServer() {
        if (!LEASE.equals(System.getProperty("origins.native.guardian.rosterProbe"))) return;
        if (System.getProperty("origins.native.guardian.private")!=null ||
            System.getProperty("origins.native.guardian.completion")!=null) {
            throw new IllegalStateException("roster probe is mutually exclusive with guardian sidecar activation");
        }
        try {
            Path here=Path.of("").toAbsolutePath().normalize();
            if (!here.getFileName().toString().startsWith("origins-guardian-roster-") ||
                Files.isSymbolicLink(here.resolve(".guardian-roster-disposable")) ||
                !Files.readString(here.resolve(".guardian-roster-disposable")).equals(LEASE+"\n") ||
                !Files.readString(here.resolve("whitelist.json")).strip().equals("[]")) {
                throw new IllegalStateException("private roster rehearsal only");
            }
            var p=new Properties();
            try(var input=Files.newBufferedReader(here.resolve("server.properties"))){p.load(input);}
            for (String[] condition:new String[][]{{"server-ip","127.0.0.1"},{"online-mode","true"},
                {"white-list","true"},{"enforce-whitelist","true"},{"enable-rcon","false"},{"enable-query","false"}}) {
                if (!condition[1].equals(p.getProperty(condition[0]))) throw new IllegalStateException("private roster setting");
            }
        } catch(IOException fail) { throw new IllegalStateException("missing private roster lease",fail); }
        var loader=FabricLoader.getInstance();
        requireVersion(loader,"cobblemon","1.8.4+1.21.1");
        requireVersion(loader,"fabricloader","0.20.1");
        requireVersion(loader,"minecraft","1.21.1");
        ServerLifecycleEvents.SERVER_STARTED.register(GuardianRosterBoot::probe);
    }

    private static void requireVersion(FabricLoader loader,String id,String expected) {
        if (!loader.getModContainer(id).orElseThrow().getMetadata().getVersion().getFriendlyString().equals(expected)) {
            throw new IllegalStateException("exact roster ABI required: "+id);
        }
    }
    private static void probe(MinecraftServer server) {
        if(!server.method_18854() || !server.method_3828() || !server.method_3860() ||
            !server.method_3760().method_14571().isEmpty()) {
            throw new IllegalStateException("roster readiness requires dedicated zero-player online rehearsal");
        }
        try(var resource=GuardianRosterBoot.class.getResourceAsStream("/origins-guardian-proposals.tsv")) {
            if(resource==null) throw new IllegalStateException("missing trusted embedded roster");
            var text=new String(resource.readAllBytes(),StandardCharsets.UTF_8);
            var ids=new HashSet<String>();
            for(String line:text.split("\n")) {
                var row=line.split("\t",-1);
                if(row.length!=3 || !row[0].matches("[a-z]+") || !row[1].matches("[a-z]+") ||
                    !row[2].matches("(3|6|10)") || !ids.add(row[0])) throw new IllegalStateException("bad proposal resource");
                // Detached stock model at the sole sampler level 10, not a dungeon balance choice.
                var p=PokemonProperties.Companion.parse(row[1]+" level=10").create();
                if(!p.getSpecies().getResourceIdentifier().toString().equals("cobblemon:"+row[1]) ||
                    p.getLevel()!=10 || p.getCurrentHealth()<=0 || p.getMoveSet().getMoves().isEmpty() ||
                    p.getEntity()!=null || p.getOwnerUUID()!=null || p.getOwnerNPC()!=null) {
                    throw new IllegalStateException("invalid detached native specimen: "+row[0]);
                }
                LOG.log(System.Logger.Level.INFO,"ORIGINS_GUARDIAN_PROPOSED_STOCK "+row[0]+" "+row[1]+
                    " tier="+row[2]+" detached health positive and moves present");
            }
            if(ids.size()!=9 || !server.method_3760().method_14571().isEmpty()) throw new IllegalStateException("wrong roster count");
            LOG.log(System.Logger.Level.INFO,"ORIGINS_GUARDIAN_PROPOSAL_READINESS PASS species=9 entity=0 battle=0");
        } catch(IOException fail) { throw new IllegalStateException("private roster resource",fail); }
    }
}
