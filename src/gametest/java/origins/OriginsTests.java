package origins;

import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.util.UUID;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.block.Blocks;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.test.GameTest;
import net.minecraft.test.TestContext;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.PersistentStateManager;
import static origins.Adventure.check;
import static origins.OriginsServer.game;

public class OriginsTests implements FabricGameTest {
    static void denied(Runnable action) {
        try { action.run(); } catch (IllegalStateException | IllegalArgumentException expected) { return; }
        throw new AssertionError("Expected action to be rejected");
    }

    @GameTest(templateName = EMPTY_STRUCTURE)
    public void encounter(TestContext ctx) {
        for (var f : game.bonds().families()) for (var species : f.stages()) {
            var properties = new PokemonProperties();
            properties.setSpecies(species.toLowerCase(java.util.Locale.ROOT));
            var entity = properties.createEntity(ctx.getWorld());
            check(entity.getPokemon().isWild() && entity.getPokemon().getSpecies().getName().equals(species),
                    "Unexpected species: " + species);
        }
        ctx.complete();
    }

    @GameTest(templateName = EMPTY_STRUCTURE, tickLimit = 100)
    public void journey(TestContext ctx) {
        var world = ctx.getWorld();
        var state = RealmState.of(world.getServer());
        var player = ctx.createMockCreativeServerPlayerInWorld();
        var id = player.getUuid();
        var pos = ctx.getAbsolutePos(new BlockPos(2,2,2));
        var ore = pos.west().down();
        world.setBlockState(pos.down(),Blocks.STONE.getDefaultState());
        world.setBlockState(ore,Blocks.COPPER_ORE.getDefaultState());
        player.refreshPositionAndAngles(pos.west(),0,0);
        state.rite(id,"articuno","Hunter");
        denied(() -> state.rite(id,"zapdos","Mage"));
        Field.registerVein(world,ore);
        Field.habitat(world,pos,"articuno","Pidgey");
        var site = Field.spawn(world,pos,state.habitats.get(pos));
        state.habitats.put(pos,site);
        check(site.entity()!=null, "Missing Cobblemon spawn");
        var p = (PokemonEntity)world.getEntity(site.entity());
        var individual = p.getPokemon().getUuid();
        player.setSneaking(true);
        denied(() -> Field.interact(player,p));
        Field.mine(player,ore);
        denied(() -> Field.mine(player,ore));
        ctx.waitAndRun(9,() -> Field.mine(player,ore));
        ctx.waitAndRun(18,() -> {
            Field.mine(player,ore);
            check(world.getBlockState(ore).isOf(Blocks.STONE), "Vein not depleted");
            denied(() -> Field.mine(player,ore));
            p.refreshPositionAndAngles(pos,0,0);
            player.refreshPositionAndAngles(pos.west(),0,0);
            player.setSneaking(true);
            Field.interact(player,p);
            check(p.isRemoved() && state.hero(id).bond().individual().equals(individual),"Incorrect individual");
            denied(() -> Field.interact(player,p));
            state.update(id,h -> game.harvest(h,1,99,99));
            state.update(id,h -> game.harvest(h,1,99,99));
            state.update(id,game::forge);
            state.update(id,game::learn);
            denied(() -> OriginsServer.cast(player));
            state.update(id,game::toggle);
            OriginsServer.cast(player);
            check(player.hasStatusEffect(StatusEffects.SLOW_FALLING),"Technique missing");
            denied(() -> OriginsServer.cast(player));
            check(state.hero(id).item().condition()==95,"Duplicate cost");
            ctx.complete();
        });
    }

    @GameTest(templateName = EMPTY_STRUCTURE)
    public void saveAndReload(TestContext ctx) {
        var world = ctx.getWorld();
        var state = new RealmState();
        var id = UUID.randomUUID();
        var individual = UUID.randomUUID();
        state.rite(id,"zapdos","Warrior");
        state.update(id,h -> game.harvest(h,1,5,5));
        state.update(id,h -> game.pact(h,individual,"zapdos","Geodude"));
        state.update(id,h -> game.harvest(h,1,5,5));
        state.update(id,h -> game.harvest(h,1,5,5));
        state.update(id,game::forge);
        state.update(id,game::toggle);
        state.update(id,game::learn);
        state.update(id,h -> game.cast(h,99));
        state.veins.put(BlockPos.ORIGIN,new Vein(1,900));
        state.habitats.put(BlockPos.ORIGIN,new RealmState.Habitat("zapdos","Pikachu",null,500));
        var server = world.getServer();
        var dir = server.getSavePath(net.minecraft.util.WorldSavePath.ROOT).resolve("data").toFile();
        var manager = new PersistentStateManager(dir,server.getDataFixer(),world.getRegistryManager());
        manager.set("origins_test",state);
        manager.save();
        var fresh = new PersistentStateManager(dir,server.getDataFixer(),world.getRegistryManager());
        var loaded = fresh.get(RealmState.TYPE,"origins_test");
        check(loaded!=null && state.hero(id).equals(loaded.hero(id)) && loaded.veins.equals(state.veins)
                && loaded.habitats.equals(state.habitats),"Persistence mismatch");
        var other = UUID.randomUUID();
        loaded.rite(other,"zapdos","Warrior");
        var before = loaded.update(other,h -> game.harvest(h,1,5,5));
        denied(() -> loaded.update(other,h -> game.pact(h,individual,"zapdos","Geodude")));
        check(loaded.hero(other).equals(before),"Loser mutated");
        var broken = loaded.writeNbt(new NbtCompound(),world.getRegistryManager());
        broken.remove("players");
        denied(() -> RealmState.read(broken,world.getRegistryManager()));
        ctx.complete();
    }
}
