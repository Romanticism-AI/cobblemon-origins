package origins;

import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.util.UUID;
import com.cobblemon.mod.common.api.events.CobblemonEvents;
import com.cobblemon.mod.common.api.events.pokeball.ThrownPokeballHitEvent;
import com.cobblemon.mod.common.api.events.starter.StarterChosenEvent;
import com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity;
import net.fabricmc.fabric.api.entity.FakePlayer;
import net.fabricmc.fabric.api.event.player.*;
import net.minecraft.util.*;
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
        var source = player.getCommandSource().withLevel(0).withSilent();
        var commands = world.getServer().getCommandManager().getDispatcher();
        try {
            check(commands.execute("origins rito articuno Hunter",source)==1, "Rite command failed");
        } catch (com.mojang.brigadier.exceptions.CommandSyntaxException e) {
            throw new AssertionError(e);
        }
        for (String command : java.util.List.of("veta","habitat","retirar"))
            check(!commands.getRoot().getChild("origins").getChild(command).canUse(source),"Permission error");
        denied(() -> state.rite(id,"zapdos","Mage"));
        Field.registerVein(world,ore);
        check(Guide.next(player).contains(ore.toShortString()), "Missing ore hint");
        Field.habitat(world,pos,"articuno","Pidgey");
        var site = Field.spawn(world,pos,state.habitats.get(pos));
        state.habitats.put(pos,site);
        check(site.entity()!=null, "Missing Cobblemon spawn");
        var p = (PokemonEntity)world.getEntity(site.entity());
        var individual = p.getPokemon().getUuid();
        player.setSneaking(true);
        denied(() -> Field.interact(player,p));
        AttackBlockCallback.EVENT.invoker().interact(player,world,Hand.MAIN_HAND,ore,net.minecraft.util.math.Direction.UP);
        check(state.veins.get(ore).hits()==1,"Attack callback missed");
        denied(() -> Field.mine(player,ore));
        ctx.waitAndRun(9,() -> Field.mine(player,ore));
        ctx.waitAndRun(18,() -> {
            Field.mine(player,ore);
            check(world.getBlockState(ore).isOf(Blocks.STONE), "Vein not depleted");
            denied(() -> Field.mine(player,ore));
            check(Guide.next(player).contains("pidgey"),"Missing habitat hint");
            p.refreshPositionAndAngles(pos,0,0);
            player.refreshPositionAndAngles(pos.west(),0,0);
            player.setSneaking(true);
            UseEntityCallback.EVENT.invoker().interact(player,world,Hand.MAIN_HAND,p,null);
            check(p.isRemoved() && state.hero(id).bond().individual().equals(individual),"Incorrect individual");
            denied(() -> Field.interact(player,p));
            state.update(id,h -> game.harvest(h,1,99,99));
            state.update(id,h -> game.harvest(h,1,99,99));
            check(state.hero(id).level()==2 && state.hero(id).bond().basisPoints()==1000,"Progress mismatch");
            state.update(id,game::forge);
            state.update(id,game::learn);
            denied(() -> Techniques.cast(player));
            state.update(id,game::toggle);
            Techniques.cast(player);
            check(player.hasStatusEffect(StatusEffects.SLOW_FALLING),"Technique missing");
            denied(() -> Techniques.cast(player));
            check(state.hero(id).item().condition()==95,"Duplicate cost");
            ctx.complete();
        });
    }

    @GameTest(templateName = EMPTY_STRUCTURE)
    public void saveAndReload(TestContext ctx) {
        var world = ctx.getWorld();
        var state = new RealmState();
        var id = new UUID(70,1);
        var individual = new UUID(70,2);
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
        var dir = new java.io.File("save-check");
        check(dir.isDirectory() || dir.mkdir(),"Missing test directory");
        var manager = new PersistentStateManager(dir,server.getDataFixer(),world.getRegistryManager());
        if (Boolean.getBoolean("origins.reopen")) {
            var past = manager.get(RealmState.TYPE,"origins_test");
            check(past!=null && past.hero(id).bond().individual().equals(individual)
                    && past.hero(id).item().condition()==95 && past.hero(id).readyAt()==499
                    && past.hero(id).equipped() && past.hero(id).learned()
                    && past.veins.equals(state.veins) && past.habitats.equals(state.habitats),"Lost progress between JVMs");
            state = past;
        } else {
            manager.set("origins_test",state);
            manager.save();
        }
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
        broken.getList("players",net.minecraft.nbt.NbtElement.COMPOUND_TYPE).stream()
                .map(NbtCompound.class::cast).filter(n -> n.contains("item")).findFirst().orElseThrow().remove("condition");
        denied(() -> RealmState.read(broken,world.getRegistryManager()));
        broken.remove("players");
        denied(() -> RealmState.read(broken,world.getRegistryManager()));
        ctx.complete();
    }

    @GameTest(templateName = EMPTY_STRUCTURE)
    public void restrictions(TestContext ctx) {
        var world = ctx.getWorld();
        var player = FakePlayer.get(world);
        var props = new PokemonProperties();
        props.setSpecies("pidgey");
        var p = props.createEntity(world);
        var event = new StarterChosenEvent(player,props,p.getPokemon());
        CobblemonEvents.STARTER_CHOSEN.emit(event);
        check(event.isCanceled(),"Starter event accepted");
        var ball = new ThrownPokeballHitEvent(new EmptyPokeBallEntity(world),p);
        CobblemonEvents.THROWN_POKEBALL_HIT.emit(ball);
        check(ball.isCanceled(),"Capture event accepted");
        player.setStackInHand(Hand.MAIN_HAND,com.cobblemon.mod.common.CobblemonItems.POKE_BALL.getDefaultStack());
        check(UseItemCallback.EVENT.invoker().interact(player,world,Hand.MAIN_HAND).getResult()==ActionResult.FAIL,"Ball accepted");
        player.setStackInHand(Hand.MAIN_HAND,net.minecraft.item.ItemStack.EMPTY);
        denied(() -> Field.interact(player,p));
        denied(() -> Field.habitat(world,BlockPos.ORIGIN,"zapdos","Squirtle"));
        denied(() -> Field.habitat(world,BlockPos.ORIGIN,"articuno","Blastoise"));
        ctx.complete();
    }

    @GameTest(templateName = EMPTY_STRUCTURE)
    public void techniques(TestContext ctx) {
        var world = ctx.getWorld();
        var origin = ctx.getAbsolutePos(new BlockPos(2,2,2));
        int count = 0;
        for (var family : game.bonds().families()) if (family.bindable()) {
            var player = FakePlayer.get(world,new com.mojang.authlib.GameProfile(UUID.randomUUID(),"test"+count));
            player.refreshPositionAndAngles(origin,0,0);
            player.setHealth(10);
            var enemy = new net.minecraft.entity.mob.ZombieEntity(world);
            enemy.refreshPositionAndAngles(origin.south(2),0,0);
            check(world.spawnEntity(enemy),"Test spawn failed");
            Techniques.apply(player,family.id(),1);
            check(!player.getStatusEffects().isEmpty() || enemy.getHealth()<enemy.getMaxHealth()
                    || !enemy.getStatusEffects().isEmpty(),"Technique had no effect: "+family.id());
            enemy.discard();
            count++;
        }
        check(count==20, "Incomplete technique set");
        ctx.complete();
    }

    @GameTest(templateName = EMPTY_STRUCTURE)
    public void sharedVein(TestContext ctx) {
        var world = ctx.getWorld();
        var node = ctx.getAbsolutePos(new BlockPos(1,1,1));
        var state = RealmState.of(world.getServer());
        var a = FakePlayer.get(world,new com.mojang.authlib.GameProfile(UUID.randomUUID(),"miner-a"));
        var b = FakePlayer.get(world,new com.mojang.authlib.GameProfile(UUID.randomUUID(),"miner-b"));
        for (var miner : java.util.List.of(a,b)) {
            state.rite(miner.getUuid(),"moltres","Rogue");
            miner.refreshPositionAndAngles(node.up(),0,0);
        }
        world.setBlockState(node,Blocks.COPPER_ORE.getDefaultState());
        Field.registerVein(world,node);
        Field.mine(a,node);
        denied(() -> Field.mine(b,node));
        var other = node.east();
        world.setBlockState(other,Blocks.COPPER_ORE.getDefaultState());
        Field.registerVein(world,other);
        Field.mine(b,other);
        denied(() -> Field.mine(a,other));
        check(state.veins.get(node).owner()==null,"Switch to occupied vein retained the old lock");
        Field.mine(a,node);
        state.release(a.getUuid());
        Field.mine(b,node);
        check(state.veins.get(node).owner().equals(b.getUuid()),"Reservation not released");
        check(state.hero(a.getUuid()).miner().stock().total()==0 && state.hero(b.getUuid()).miner().stock().total()==0,
                "Partial extraction paid");
        long now = world.getTime();
        state.veins.put(node,new Vein(1,now+600));
        world.setBlockState(node,Blocks.STONE.getDefaultState());
        // Isolate the accelerated clock from other tests in this same world.
        var local = new RealmState();
        local.veins.put(node,state.veins.remove(node));
        Field.refreshVeins(world,local,now+599);
        check(world.getBlockState(node).isOf(Blocks.STONE),"Early regeneration");
        Field.refreshVeins(world,local,now+600);
        check(world.getBlockState(node).isOf(Blocks.COPPER_ORE) && local.veins.get(node).readyAt()==0,
                "Missing regeneration");
        ctx.complete();
    }
}
