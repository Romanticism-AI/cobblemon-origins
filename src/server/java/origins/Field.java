package origins;

import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.util.*;
import net.minecraft.block.Block;
import net.minecraft.block.Blocks;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.*;
import origins.RealmState.Habitat;
import static origins.Adventure.check;
import static origins.OriginsServer.game;

/** Only explicitly registered overworld sites can produce rewards. */
final class Field {
    private static final String TAG = "origins_habitat_";
    private static final List<Block> ORES = List.of(Blocks.STONE, Blocks.COPPER_ORE, Blocks.IRON_ORE, Blocks.GOLD_ORE);

    static String registerVein(ServerWorld world, BlockPos pos) {
        var state = RealmState.of(world.getServer());
        int tier = ORES.indexOf(world.getBlockState(pos).getBlock());
        check(!state.habitats.containsKey(pos.up()), "Hay un hábitat en ese punto");
        check(tier > 0, "Apunta a una mena de cobre, hierro u oro");
        check(state.veins.putIfAbsent(pos.toImmutable(), new Vein(tier,0)) == null, "Veta ya registrada");
        state.markDirty();
        return "Veta T" + tier + " registrada en " + pos.toShortString();
    }

    static String mine(ServerPlayerEntity player, BlockPos pos) {
        var world = player.getServerWorld();
        check(world == world.getServer().getOverworld(), "Veta fuera del mundo principal");
        var state = RealmState.of(world.getServer());
        var id = player.getUuid();
        var h = state.hero(id);
        var node = state.veins.get(pos);
        check(node != null && player.canInteractWithBlockAt(pos,0) && player.isAlive() && !player.isSpectator(),
                "Veta fuera de alcance");
        state.targets.aim(id, pos.toImmutable());
        check(world.getBlockState(pos).isOf(ORES.get(node.tier())), "Veta agotada o modificada");
        long tick = world.getTime();
        var result = node.hit(id, tick, h.miner());
        if (result.owner()!=null) {
            state.veins.put(pos.toImmutable(), result);
            return "Extracción " + result.hits() + "/" + (node.tier()+2);
        }
        // Calculate and validate everything before committing the block and reward.
        var next = game.harvest(h,node.tier(),world.random.nextInt(100),world.random.nextInt(100));
        game.validate(next);
        check(world.setBlockState(pos, Blocks.STONE.getDefaultState()), "No se pudo agotar la veta");
        state.update(id, ignored -> next);
        state.veins.put(pos.toImmutable(), result);
        var a = h.miner().stock();
        var b = next.miner().stock();
        int quality = b.rare()>a.rare() ? 3 : b.fine()>a.fine() ? 2 : 1;
        return "+" + (b.total()-a.total()) + " mineral Q" + quality + " · " + OriginsServer.summary(next);
    }

    static String habitat(ServerWorld world, BlockPos pos, String realm, String species) {
        check(species.matches("[a-zA-Z]+"), "Especie inválida");
        var site = new Habitat(realm, species.toLowerCase(Locale.ROOT), null, 0);
        var state = RealmState.of(world.getServer());
        check(!state.veins.containsKey(pos.down()), "Hay una veta en ese punto");
        check(world.isInBuildLimit(pos) && world.isAir(pos) && !world.isAir(pos.down()), "Falta espacio o suelo");
        check(state.habitats.putIfAbsent(pos.toImmutable(),site)==null, "Hábitat ocupado");
        state.markDirty();
        return "Hábitat " + species + " en " + pos.toShortString();
    }

    static String remove(ServerWorld world, BlockPos block) {
        var state = RealmState.of(world.getServer());
        var vein = state.veins.remove(block);
        if (vein != null) {
            if (world.getBlockState(block).isOf(Blocks.STONE))
                world.setBlockState(block,ORES.get(vein.tier()).getDefaultState());
        } else {
            var site = state.habitats.remove(block.up());
            check(site != null, "Sin registro en esa posición");
            if (site.entity()!=null && world.getEntity(site.entity()) instanceof PokemonEntity p
                    && p.getPokemon().isWild() && p.getCommandTags().contains(TAG+block.up().asLong())) p.discard();
        }
        state.markDirty();
        return "Registro retirado";
    }

    static void tick(ServerWorld world) {
        if (world != world.getServer().getOverworld() || world.getTime()%20!=0) return;
        var state = RealmState.of(world.getServer());
        long now = world.getTime();
        refreshVeins(world, state, now);
        refreshHabitats(world, state, now);
    }

    static void refreshVeins(ServerWorld world, RealmState state, long now) {
        state.veins.replaceAll((pos, v) -> {
            if (v.owner()!=null) {
                var p = world.getServer().getPlayerManager().getPlayer(v.owner());
                if (now-v.last() >= 60 || p==null || !p.isAlive() || p.getWorld()!=world
                        || !p.canInteractWithBlockAt(pos,0)) v = v.release(v.owner());
            }
            if (v.readyAt()!=0 && now >= v.readyAt() && world.isChunkLoaded(ChunkPos.toLong(pos))) {
                var block = world.getBlockState(pos);
                if (block.isOf(Blocks.STONE)) world.setBlockState(pos,ORES.get(v.tier()).getDefaultState());
                if (world.getBlockState(pos).isOf(ORES.get(v.tier()))) {
                    state.markDirty();
                    return new Vein(v.tier(), 0);
                }
            }
            return v;
        });
    }

    private static void refreshHabitats(ServerWorld world, RealmState state, long now) {
        state.habitats.replaceAll((pos, site) -> {
            if (!world.isChunkLoaded(ChunkPos.toLong(pos)) || now < site.readyAt()) return site;
            if (site.entity()!=null) {
                if (world.getEntity(site.entity()) instanceof PokemonEntity p && p.isAlive()) {
                    if (p.getPokemon().isWild() && !p.isBusy() && p.squaredDistanceTo(pos.toCenterPos())>144)
                        p.refreshPositionAfterTeleport(Vec3d.ofBottomCenter(pos));
                    return site;
                }
                state.markDirty();
                return site.empty(now);
            }
            if (world.getClosestPlayer(pos.getX(),pos.getY(),pos.getZ(),40,false)==null) return site;
            var next = spawn(world,pos,site);
            if (next != site) state.markDirty();
            return next;
        });
    }

    static Habitat spawn(ServerWorld world, BlockPos pos, Habitat site) {
        check(site.entity()==null && world.getTime() >= site.readyAt(), "Hábitat ocupado o en reposo");
        if (!world.isAir(pos) || world.isAir(pos.down())) return site;
        var props = new PokemonProperties();
        props.setSpecies(site.species());
        props.setLevel(5);
        var entity = props.createEntity(world);
        check(matches(entity,site), "Especie inesperada");
        entity.refreshPositionAndAngles(pos,0,0);
        entity.addCommandTag(TAG+pos.asLong());
        if (!world.isSpaceEmpty(entity) || !world.spawnEntity(entity)) return site;
        return new Habitat(site.realm(),site.species(),entity.getUuid(),0);
    }

    static boolean matches(PokemonEntity p, Habitat site) {
        var key = p.getPokemon().getSpecies().getResourceIdentifier();
        return key.getNamespace().equals("cobblemon") && key.getPath().equalsIgnoreCase(site.species());
    }

    static BlockPos home(PokemonEntity p) {
        for (String tag : p.getCommandTags()) if (tag.startsWith(TAG)) {
            try { return BlockPos.fromLong(Long.parseLong(tag.substring(TAG.length()))); }
            catch (NumberFormatException ignored) { return null; }
        }
        return null;
    }

    static String interact(ServerPlayerEntity player, PokemonEntity p) {
        var world = player.getServerWorld();
        var state = RealmState.of(world.getServer());
        var pos = home(p);
        var site = state.habitats.get(pos);
        check(site!=null && p.getUuid().equals(site.entity()) && matches(p,site)
                && world == world.getServer().getOverworld() && p.getWorld()==world && p.isAlive()
                && player.isAlive() && !player.isSpectator() && player.canInteractWithEntity(p,0) && player.canSee(p),
                "Encuentro no disponible");
        var pokemon = p.getPokemon();
        check(pokemon.isWild() && !pokemon.isFainted() && !p.isBusy() && p.getBattleId()==null
                && !p.isBattleClone() && !p.isUncatchable() && pokemon.getOwnerUUID()==null,
                "El ejemplar no está disponible");
        var family = game.bonds().encounter(site.realm(),site.species());
        state.observe(player.getUuid(),family.id());
        String study="Familia estudiada · /origins fabricar "+pokemon.getSpecies().getName();
        if (!family.bindable()) return study+" · Fauna sin pacto";
        var hero = state.hero(player.getUuid());
        if (hero.bond()!=null) return study+" · Usa /origins descansar para cambiar de compañero";
        if (game.bonds().cap(hero.profile(),site.species())==0) return study+" · Sin afinidad para este pacto";
        if (!player.isSneaking()) return study+" · "+pokemon.getSpecies().getName() + " · " + family.signature()
                + " · Agáchate y usa la mano vacía para confirmar el pacto";
        var next = state.update(player.getUuid(), h -> game.pact(h,pokemon.getUuid(),site.realm(),site.species()));
        state.habitats.put(pos,site.empty(world.getTime()));
        p.discard();
        return "Árbol desbloqueado · /origins arbol · " + OriginsServer.summary(next);
    }
}
