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
            try {
                check(commands.execute("origins ver",source)==1,"Missing family preview");
                check(commands.execute("origins ver Luxray",source)==1,"Missing armor preview");
                check(commands.execute("origins cerrar",source)==1,"Preview cleanup");
                check(commands.execute("origins barra",source)==1,"Hotbar");
                player.setSneaking(false);
                player.getInventory().selectedSlot=4;
                SkillMenu.tick(world.getServer());
                check(state.hero(id).item().condition()==100,"Unintentional cast");
                player.getInventory().selectedSlot=6;
                SkillMenu.tick(world.getServer());
                player.setSneaking(true);
                player.getInventory().selectedSlot=4;
                SkillMenu.tick(world.getServer());
                check(commands.execute("origins skill 5",source)==0,"Fifth slot bypassed timer");
                check(commands.execute("origins barra",source)==1,"Hotbar disable");
            } catch (com.mojang.brigadier.exceptions.CommandSyntaxException e) { throw new AssertionError(e); }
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
        check(count==80, "Incomplete technique set");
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
    @GameTest(templateName = EMPTY_STRUCTURE)
    public void collection(TestContext ctx) {
        var state=new RealmState();
        var id=new UUID(91,1);
        var individual=new UUID(91,2);
        var lookup=ctx.getWorld().getRegistryManager();
        state.rite(id,"zapdos","Warrior");
        state.update(id,h -> game.harvest(h,1,0,0));
        var start=state.update(id,h -> game.pact(h,individual,"zapdos","Shinx"));
        for (int i=0;i<28;i++) state.update(id,h -> game.harvest(h,1,0,0));
        state.update(id,game::forge);
        state.update(id,game::forge);
        state.update(id,game::toggle);
        state.update(id,game::learn);
        state.update(id,h -> OriginsServer.talents.spend(h,"atributo","temple"));
        state.update(id,h -> h.train(h.training().used(1,200).used(3,410)));
        state.update(id,h -> OriginsServer.talents.spend(h,"vinculo","alba"));
        for (int i=0;i<30;i++) state.update(id,h -> game.victory(h,individual));
        for (int i=0;i<2;i++) state.update(id,h -> OriginsServer.talents.spend(h,"atributo","temple"));
        state.update(id,h -> OriginsServer.talents.spend(h,"maestria","temple"));
        var saved=state.update(id,h -> game.cast(h,20));
        state.switchTo(id,null);
        denied(() -> state.update(id,h -> game.pact(h,new UUID(91,3),"zapdos","Shinx")));
        state.update(id,h -> game.pact(h,new UUID(91,3),"zapdos","Geodude"));
        var loaded=RealmState.read(state.writeNbt(new NbtCompound(),lookup),lookup);
        check(loaded.reserve(id).equals(java.util.Set.of("Shinx")),"Companion not saved");
        var active=loaded.switchTo(id,"shinx");
        check(saved.equals(active) && active.profile().equals(start.profile()),"Resumed progress mismatch");
        denied(() -> loaded.update(id,h -> game.cast(h,50)));
        var evolved=loaded.update(id,game::evolve);
        check(evolved.bond().species().equals("Luxio") && evolved.bond().individual().equals(individual)
                && evolved.bond().path().isEmpty() && evolved.learned() && evolved.item().equals(active.item()),
                "Evolution did not transfer identity");
        var old=state.writeNbt(new NbtCompound(),lookup);
        var v2=old.copy();
        v2.putInt("schema",2);
        var prior=v2.getList("players",net.minecraft.nbt.NbtElement.COMPOUND_TYPE).getCompound(0);
        prior.remove("skillReady");
        prior.putLong("roleReady",240);
        prior.putString("roles","bastion");
        var migrated=RealmState.read(v2,lookup).hero(id);
        check(migrated.training().cooldowns().equals(java.util.List.of(240L,0L,0L,0L))
                && migrated.training().mastery().equals("temple"),"Schema 2 loss");
        old.putInt("schema",1);
        var entry=old.getList("players",net.minecraft.nbt.NbtElement.COMPOUND_TYPE).getCompound(0);
        for (String key : java.util.List.of("perfectSpecies","species","roles","attributes","path","roleReady","reserve","studies","combatXp"))
            entry.remove(key);
        var legacy=RealmState.read(old,lookup);
        check(legacy.hero(id).profile().perfectFamily().equals(start.profile().perfectFamily())
                && legacy.hero(id).bond().species().equals("Geodude"),"Legacy migration failed");
        ctx.complete();
    }

    @GameTest(templateName = EMPTY_STRUCTURE)
    public void skillCommands(TestContext ctx) {
        var world=ctx.getWorld();
        var player=FakePlayer.get(world,new com.mojang.authlib.GameProfile(UUID.randomUUID(),"skills"));
        var state=RealmState.of(world.getServer());
        var id=player.getUuid();
        var source=player.getCommandSource().withLevel(0).withSilent();
        var commands=world.getServer().getCommandManager().getDispatcher();
        try {
            check(commands.execute("origins clases",source)==1,"Role preview");
            check(commands.execute("origins rito zapdos Warrior",source)==1,"Select");
            check(commands.execute("origins skill 2",source)==0,"Early unlock");
            state.update(id,h -> game.harvest(h,1,0,0));
            state.update(id,h -> game.pact(h,UUID.randomUUID(),"zapdos","Shinx"));
            for (int i=0;i<20;i++) state.update(id,h -> game.harvest(h,1,0,0));
            for (String cmd : java.util.List.of("forjar","equipar","aprender","arbol","barra","barra",
                    "talento atributo potencia","talento vinculo alba","rol"))
                check(commands.execute("origins "+cmd,source)==1,"Command failed "+cmd);
            check(player.hasStatusEffect(StatusEffects.RESISTANCE) && state.hero(id).item().condition()==99,
                    "Missing role or bond modifier");
            check(commands.execute("origins talento vinculo ocaso",source)==0,"Fork conflict");
            check(commands.execute("origins rol",source)==0,"Cooldown");
            check(commands.execute("origins skill 3",source)==0,"Early unlock at level 4");
            for (int i=0;i<14;i++) state.update(id,h -> game.victory(h,null));
            check(state.hero(id).level()==6,"Expected level 6");
            check(commands.execute("origins skill 3",source)==1,"Independent timers");
            check(commands.execute("origins skill 3",source)==0,"Slot reuse");
            check(commands.execute("origins descansar",source)==1,"Reserve");
            check(commands.execute("origins llamar Shinx",source)==1,"Recall");
            check(commands.execute("origins rol",source)==0,"Cooldown bypass");
            check(commands.execute("origins reiniciar confirmar",source)==1,"Respec");
            check(state.hero(id).training().attributes().isEmpty() && state.hero(id).learned(),"Respec loss");
        } catch (com.mojang.brigadier.exceptions.CommandSyntaxException e) { throw new AssertionError(e); }
        ctx.complete();
    }

    @GameTest(templateName = EMPTY_STRUCTURE)
    public void workshop(TestContext ctx) {
        var world=ctx.getWorld();
        var state=RealmState.of(world.getServer());
        var player=FakePlayer.get(world,new com.mojang.authlib.GameProfile(UUID.randomUUID(),"artisan"));
        var id=player.getUuid();
        state.rite(id,"moltres","Rogue");
        var ids=new java.util.HashSet<Integer>();
        int worn=0;
        for (var piece : game.gear().pieces()) {
            var stack=Workshop.stack(piece,world.getRegistryManager());
            check(ids.add(stack.get(net.minecraft.component.DataComponentTypes.CUSTOM_MODEL_DATA).value()),"Model collision");
            if (stack.getItem() instanceof net.minecraft.item.ArmorItem armor) {
                var trim=stack.get(net.minecraft.component.DataComponentTypes.TRIM);
                check(trim.getGenericModelId(armor.getMaterial()).toString().equals(
                        "origins_rpg:trims/models/armor/"+piece.id()+"_quartz"),"Bad trim "+piece.id());
                worn++;
            }
            check(!stack.isEmpty() && stack.getName().getString().equals(piece.name())
                    && stack.get(net.minecraft.component.DataComponentTypes.CUSTOM_DATA).copyNbt()
                            .getString("origins_design").equals(piece.id()),"Missing gear "+piece.id());
        }
        check(ids.size()==227 && worn==74,"Model coverage");
        denied(() -> Workshop.craft(player,"Magikarp"));
        state.observe(id,"magikarp");
        for (int i=0;i<2;i++) state.update(id,h -> game.harvest(h,1,0,0));
        Workshop.craft(player,"Magikarp");
        check(state.hero(id).miner().stock().total()==0 && !player.getInventory().getStack(0).isEmpty()
                && state.hero(id).bond()==null,"Ordinary equipment must not grant a bond");
        denied(() -> Workshop.craft(player,"Magikarp"));
        ctx.complete();
    }

    @GameTest(templateName = EMPTY_STRUCTURE)
    public void classSkills(TestContext ctx) {
        var world=ctx.getWorld();
        var pos=ctx.getAbsolutePos(new BlockPos(1,2,1));
        var model=game.bonds();
        int count=0;
        for (var role : BondModel.CLASSES) for (var skill : OriginsServer.talents.skills(role)) {
            var id=UUID.randomUUID();
            var p=FakePlayer.get(world,new com.mojang.authlib.GameProfile(id,"role"+count));
            p.refreshPositionAndAngles(pos,0,0);
            p.setHealth(8);
            var mob=new net.minecraft.entity.mob.ZombieEntity(world);
            mob.refreshPositionAndAngles(pos.south(2),0,0);
            check(world.spawnEntity(mob),"Target spawn");
            var h=game.rite(model.assign(id,"articuno",role,new byte[32]));
            for(int i=0;i<90;i++) h=game.victory(h,null);
            RoleCombat.apply(p,skill,OriginsServer.talents.plan(h,skill.slot()));
            boolean result=switch (skill.key()) {
                case "barrier","cleanse" -> p.hasStatusEffect(StatusEffects.ABSORPTION);
                case "cry" -> p.hasStatusEffect(StatusEffects.STRENGTH) && mob.hasStatusEffect(StatusEffects.WEAKNESS);
                case "smoke" -> p.hasStatusEffect(StatusEffects.INVISIBILITY);
                case "retreat" -> p.hasStatusEffect(StatusEffects.SPEED);
                case "sanctuary","blessing" -> p.getHealth()>8;
                default -> mob.getHealth()<mob.getMaxHealth();
            };
            check(result,"Ineffective "+skill.key());
            mob.discard();
            count++;
        }
        check(count==20,"Skill count");
        ctx.complete();
    }
}
