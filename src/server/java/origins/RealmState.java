package origins;

import java.nio.file.Files;
import java.security.SecureRandom;
import java.util.*;
import java.util.function.UnaryOperator;
import net.minecraft.nbt.*;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.server.MinecraftServer;
import net.minecraft.util.WorldSavePath;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.PersistentState;
import origins.Adventure.*;
import static origins.Adventure.check;

/** Single overworld save shared by all dimensions. Called on the logical server thread. */
final class RealmState extends PersistentState {
    static final String KEY = "origins_rpg";
    static final int SCHEMA = 1;
    static final Type<RealmState> TYPE = new Type<>(RealmState::new, RealmState::read, null);
    private final byte[] salt = new byte[32];
    private final Map<UUID,Hero> heroes = new HashMap<>();
    private final Set<UUID> claimed = new HashSet<>();
    final Map<BlockPos,Vein> veins = new HashMap<>();
    final MiningTargets<BlockPos> targets = new MiningTargets<>(veins);
    final Map<BlockPos,Habitat> habitats = new HashMap<>();
    record Habitat(String realm, String species, UUID entity, long readyAt) {
        Habitat {
            OriginsServer.game.bonds().encounter(realm, species);
            check(readyAt >= 0, "Tiempo de aparición inválido");
        }
        Habitat empty(long tick) { return new Habitat(realm, species, null, tick+600); }
    }

    RealmState() { new SecureRandom().nextBytes(salt); }

    static RealmState of(MinecraftServer server) {
        var manager = server.getOverworld().getPersistentStateManager();
        var state = manager.get(TYPE, KEY);
        if (state != null) return state;
        // Vanilla returns null on both missing files and decode failures. Never replace a bad save.
        check(Files.notExists(server.getSavePath(WorldSavePath.ROOT).resolve("data/"+KEY+".dat")),
                "No se pudo cargar origins_rpg.dat. Revisa el registro y restaura una copia");
        state = new RealmState();
        manager.set(KEY, state);
        state.markDirty();
        return state;
    }

    Hero hero(UUID id) {
        Hero hero = heroes.get(id);
        check(hero != null, "Inicia tu viaje con /origins rito <reino> <clase>");
        return hero;
    }
    Hero rite(UUID id, String realm, String role) {
        check(!heroes.containsKey(id), "Ya realizaste el rito");
        var game = OriginsServer.game;
        Hero hero = game.rite(game.bonds().assign(id, realm, role, salt));
        heroes.put(id, hero);
        markDirty();
        return hero;
    }
    Hero update(UUID id, UnaryOperator<Hero> action) {
        Hero before = hero(id);
        Hero after = action.apply(before);
        OriginsServer.game.validate(after);
        check(after.profile().equals(before.profile()), "Cambio de identidad");
        if (before.bond()==null && after.bond()!=null)
            check(claimed.add(after.bond().individual()), "Este individuo ya está vinculado");
        else if (before.bond()!=null)
            check(after.bond()!=null && before.bond().individual().equals(after.bond().individual())
                    && before.bond().family().equals(after.bond().family()), "Cambio de pacto");
        heroes.put(id, after);
        markDirty();
        return after;
    }

    void release(UUID id) {
        targets.disconnect(id);
    }

    @Override public NbtCompound writeNbt(NbtCompound root, RegistryWrapper.WrapperLookup lookup) {
        root.putInt("schema", SCHEMA);
        root.putByteArray("salt", salt.clone());
        var players = new NbtList();
        for (var h : heroes.values()) {
            var n = new NbtCompound();
            var p = h.profile();
            n.putUuid("id", p.character());
            n.putString("realm", p.realm());
            n.putString("role", p.role());
            n.putString("affinity", p.affinity());
            n.putString("perfect", p.perfectFamily());
            var m = h.miner();
            n.putIntArray("mining", new int[]{m.xp(),m.pick(),m.durability(),m.stock().common(),m.stock().fine(),m.stock().rare()});
            if (h.bond()!=null) {
                n.putUuid("individual", h.bond().individual());
                n.putString("family", h.bond().family());
                n.putInt("bond", h.bond().basisPoints());
                n.putInt("samples", h.samples());
                n.putBoolean("learned", h.learned());
                n.putLong("ready", h.readyAt());
            }
            if (h.item()!=null) {
                n.putUuid("item", h.item().id());
                n.putString("design", h.item().design());
                n.putInt("condition", h.item().condition());
                n.putBoolean("equipped", h.equipped());
            }
            players.add(n);
        }
        root.put("players", players);
        var nodes = new NbtList();
        veins.forEach((pos, v) -> {
            var n = new NbtCompound();
            n.putLong("pos", pos.asLong());
            n.putInt("tier", v.tier());
            n.putLong("ready", v.readyAt());
            nodes.add(n);
        });
        root.put("nodes", nodes);
        var sites = new NbtList();
        habitats.forEach((pos, h) -> {
            var n = new NbtCompound();
            n.putLong("pos", pos.asLong());
            n.putString("realm", h.realm());
            n.putString("species", h.species());
            if (h.entity()!=null) n.putUuid("entity", h.entity());
            n.putLong("ready", h.readyAt());
            sites.add(n);
        });
        root.put("sites", sites);
        return root;
    }

    private static List<NbtCompound> entries(NbtCompound root, String key) {
        check(root.get(key) instanceof NbtList, "Falta la tabla " + key);
        var list = (NbtList)root.get(key);
        check(list.isEmpty() || list.getHeldType()==NbtElement.COMPOUND_TYPE, "Tabla inválida");
        return list.stream().map(NbtCompound.class::cast).toList();
    }

    static RealmState read(NbtCompound root, RegistryWrapper.WrapperLookup lookup) {
        var state = new RealmState();
        var game = OriginsServer.game;
        check(root.getInt("schema")==SCHEMA && root.getByteArray("salt").length==32, "Formato de mundo incompatible");
        System.arraycopy(root.getByteArray("salt"), 0, state.salt, 0, 32);
        Set<UUID> items = new HashSet<>();
        for (var n : entries(root,"players")) {
            if (n.contains("family") || n.contains("individual"))
                check(n.containsUuid("individual") && n.contains("family",NbtElement.STRING_TYPE)
                        && n.contains("bond",NbtElement.INT_TYPE) && n.contains("samples",NbtElement.INT_TYPE)
                        && n.contains("learned",NbtElement.BYTE_TYPE) && n.contains("ready",NbtElement.LONG_TYPE),
                        "Datos de vínculo incompletos");
            if (n.contains("item") || n.contains("design"))
                check(n.containsUuid("item") && n.contains("design",NbtElement.STRING_TYPE)
                        && n.contains("condition",NbtElement.INT_TYPE) && n.contains("equipped",NbtElement.BYTE_TYPE),
                        "Datos de equipo incompletos");
            var id = n.getUuid("id");
            var p = game.bonds().assign(id,n.getString("realm"),n.getString("role"),state.salt);
            check(p.affinity().equals(n.getString("affinity")) && p.perfectFamily().equals(n.getString("perfect")),
                    "El catálogo ha cambiado. Se necesita una migración del rito");
            int[] v = n.getIntArray("mining");
            check(v.length==6, "Minería incompleta");
            var miner = new Miner(v[0],v[1],v[2],new Stock(v[3],v[4],v[5]));
            var b = n.contains("individual") ? new BondModel.Bond(n.getUuid("individual"),n.getString("family"),n.getInt("bond")) : null;
            var item = n.contains("item") ? new EquipmentCatalog.Item(n.getUuid("item"),n.getString("design"),n.getInt("condition")) : null;
            var h = new Hero(p,miner,b,n.getInt("samples"),item,n.getBoolean("equipped"),n.getBoolean("learned"),n.getLong("ready"));
            game.validate(h);
            check(state.heroes.put(id,h)==null && (b==null || state.claimed.add(b.individual()))
                    && (item==null || items.add(item.id())), "Identidad duplicada");
        }
        for (var n : entries(root,"nodes")) {
            check(n.contains("pos",NbtElement.LONG_TYPE) && n.contains("ready",NbtElement.LONG_TYPE), "Nodo incompleto");
            var node = new Vein(n.getInt("tier"),n.getLong("ready"));
            check(state.veins.put(BlockPos.fromLong(n.getLong("pos")),node)==null,"Veta duplicada");
        }
        for (var n : entries(root,"sites")) {
            check(n.contains("pos",NbtElement.LONG_TYPE) && n.contains("ready",NbtElement.LONG_TYPE), "Hábitat incompleto");
            var site = new Habitat(n.getString("realm"),n.getString("species"),
                    n.contains("entity") ? n.getUuid("entity") : null,n.getLong("ready"));
            check(state.habitats.put(BlockPos.fromLong(n.getLong("pos")),site)==null,"Hábitat duplicado");
        }
        return state;
    }
}
