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
    static final int SCHEMA = 3;
    static final Type<RealmState> TYPE = new Type<>(RealmState::new, RealmState::read, null);
    private final byte[] salt = new byte[32];
    private final Map<UUID,Hero> heroes = new HashMap<>();
    private final Map<UUID,Map<String,Companion>> resting = new HashMap<>();
    private final Map<UUID,Set<String>> studies = new HashMap<>();
    boolean observed(UUID id,String family) { return studies.getOrDefault(id,Set.of()).contains(family); }
    void observe(UUID id,String family) {
        hero(id);
        OriginsServer.game.bonds().family(family);
        if (studies.computeIfAbsent(id,k -> new TreeSet<>()).add(family)) markDirty();
    }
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

    boolean registered(UUID id) { return heroes.containsKey(id); }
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
        OriginsServer.talents.verify(after);
        if (after.bond()!=null) check(!resting.getOrDefault(id,Map.of()).containsKey(after.bond().species()),
                "Ya tienes esa especie en reserva. Usa /origins llamar "+after.bond().species());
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

    private record Companion(BondModel.Bond bond, int samples, EquipmentCatalog.Item item, boolean equipped, boolean learned) {
        static Companion from(Hero h) {
            return new Companion(h.bond(),h.samples(),h.item(),h.equipped(),h.learned());
        }
        Hero attach(Hero h) {
            return new Hero(h.profile(),h.miner(),bond,samples,item,equipped,learned,h.readyAt(),h.training());
        }
    }

    Set<String> reserve(UUID id) { return Set.copyOf(resting.getOrDefault(id,Map.of()).keySet()); }

    // Swaps never copy stock, attribute points, class choices or cooldowns from a companion.
    Hero switchTo(UUID id, String species) {
        Hero current = hero(id);
        var pool = resting.computeIfAbsent(id,k -> new TreeMap<>());
        Hero next;
        if (species==null) {
            check(current.bond()!=null,"No hay compañero activo");
            next = new Hero(current.profile(),current.miner(),null,0,null,false,false,current.readyAt(),current.training());
        } else {
            species = OriginsServer.game.bonds().canonical(species);
            var saved = pool.get(species);
            check(saved!=null,"No tienes esa especie en reserva");
            next = saved.attach(current);
        }
        OriginsServer.game.validate(next);
        OriginsServer.talents.verify(next);
        if (current.bond()!=null)
            check(pool.putIfAbsent(current.bond().species(),Companion.from(current))==null,"Especie repetida");
        if (species!=null) pool.remove(species);
        heroes.put(id,next);
        markDirty();
        return next;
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
            n.putString("studies",String.join(",",studies.getOrDefault(p.character(),Set.of())));
            n.putString("perfectSpecies",p.perfectSpecies());
            n.putLongArray("skillReady",h.training().cooldowns());
            n.putString("attributes",String.join(",",h.training().attributes()));
            n.putString("mastery",h.training().mastery());
            n.putInt("combatXp",h.training().combatXp());
            n.putLong("ready",h.readyAt());
            if (h.bond()!=null) writeCompanion(n,Companion.from(h));
            var inactive = new NbtList();
            for (var partner : resting.getOrDefault(p.character(),Map.of()).values()) {
                var data = new NbtCompound();
                writeCompanion(data,partner);
                inactive.add(data);
            }
            n.put("reserve",inactive);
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

    private static void writeCompanion(NbtCompound n, Companion c) {
        n.putUuid("individual",c.bond.individual());
        n.putString("family",c.bond.family());
        n.putString("species",c.bond.species());
        n.putString("path",String.join(",",c.bond.path()));
        n.putInt("bond",c.bond.basisPoints());
        n.putInt("samples",c.samples);
        n.putBoolean("learned",c.learned);
        if (c.item!=null) {
            n.putUuid("item",c.item.id());
            n.putString("design",c.item.design());
            n.putInt("condition",c.item.condition());
            n.putBoolean("equipped",c.equipped);
        }
    }

    private static List<String> choices(NbtCompound n,String key) {
        check(n.contains(key,NbtElement.STRING_TYPE),"Falta el árbol "+key);
        String s = n.getString(key);
        return s.isEmpty() ? List.of() : List.of(s.split(",",-1));
    }
    private Companion readCompanion(NbtCompound n, boolean legacy, Set<UUID> items) {
        check(n.containsUuid("individual") && n.contains("family",NbtElement.STRING_TYPE)
                && n.contains("bond",NbtElement.INT_TYPE) && n.contains("samples",NbtElement.INT_TYPE)
                && n.contains("learned",NbtElement.BYTE_TYPE),"Datos de vínculo incompletos");
        String family=n.getString("family");
        String species=legacy ? OriginsServer.game.bonds().family(family).stages().getFirst() : n.getString("species");
        var b=new BondModel.Bond(n.getUuid("individual"),family,species,n.getInt("bond"),
                legacy ? List.of() : choices(n,"path"));
        EquipmentCatalog.Item item=null;
        if (n.contains("item") || n.contains("design") || n.contains("equipped") || n.contains("condition")) {
            check(n.containsUuid("item") && n.contains("design",NbtElement.STRING_TYPE)
                    && n.contains("condition",NbtElement.INT_TYPE) && n.contains("equipped",NbtElement.BYTE_TYPE),
                    "Datos de equipo incompletos");
            item=new EquipmentCatalog.Item(n.getUuid("item"),n.getString("design"),n.getInt("condition"));
            check(items.add(item.id()),"Equipo repetido");
        }
        check(claimed.add(b.individual()),"Individuo duplicado");
        return new Companion(b,n.getInt("samples"),item,n.getBoolean("equipped"),n.getBoolean("learned"));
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
        int schema=root.getInt("schema");
        boolean legacy = schema==1;
        check((schema>=1 && schema<=SCHEMA) && root.getByteArray("salt").length==32, "Formato de mundo incompatible");
        System.arraycopy(root.getByteArray("salt"), 0, state.salt, 0, 32);
        Set<UUID> items = new HashSet<>();
        for (var n : entries(root,"players")) {
            var id=n.getUuid("id");
            var perfect=n.getString("perfect");
            // Schema 1 stored only a family. Its first stage inherits the former perfect link.
            var p=new BondModel.Profile(id,n.getString("realm"),n.getString("role"),n.getString("affinity"),
                    perfect,legacy ? game.bonds().family(perfect).stages().getFirst() : n.getString("perfectSpecies"));
            int[] v=n.getIntArray("mining");
            check(v.length==6,"Minería incompleta");
            var miner=new Miner(v[0],v[1],v[2],new Stock(v[3],v[4],v[5]));
            check(legacy || ((schema==2 ? n.contains("roleReady",NbtElement.LONG_TYPE) : n.contains("skillReady",NbtElement.LONG_ARRAY_TYPE)) && n.contains("combatXp",NbtElement.INT_TYPE)),"Falta la espera de rol");
            check((legacy && !n.contains("individual")) || n.contains("ready",NbtElement.LONG_TYPE),"Falta la espera de vínculo");
            var training=legacy ? Talents.Training.empty() : new Talents.Training(
                    schema==2 ? List.of(n.getLong("roleReady"),0L,0L,0L) : java.util.Arrays.stream(n.getLongArray("skillReady")).boxed().toList(),
                    choices(n,"attributes"),n.getInt("combatXp"),n.getString("mastery"));
            var h=new Hero(p,miner,null,0,null,false,false,n.getLong("ready"),training);
            if (n.contains("individual") || n.contains("family") || n.contains("item") || n.contains("species")
                    || n.contains("learned") || n.contains("bond")) h=state.readCompanion(n,legacy,items).attach(h);
            game.validate(h);
            OriginsServer.talents.verify(h);
            check(state.heroes.put(id,h)==null,"Identidad duplicada");
            if (!legacy) for (String family : choices(n,"studies")) state.observe(id,family);
            if (legacy && h.bond()!=null) state.observe(id,h.bond().family());
            if (!legacy) for (var data : entries(n,"reserve")) {
                Companion c=state.readCompanion(data,false,items);
                Hero restored=c.attach(h);
                game.validate(restored);
                OriginsServer.talents.verify(restored);
                check((h.bond()==null || !h.bond().species().equals(c.bond.species()))
                        && state.resting.computeIfAbsent(id,k -> new TreeMap<>()).put(c.bond.species(),c)==null,
                        "Especie repetida en reserva");
            }
        }
        if (schema<SCHEMA) state.markDirty();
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
