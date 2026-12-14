package origins;

import com.cobblemon.mod.common.api.events.CobblemonEvents;
import com.cobblemon.mod.common.block.PCBlock;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.item.PokeBallItem;
import com.mojang.brigadier.arguments.StringArgumentType;
import java.io.*;
import java.util.*;
import java.util.function.*;
import net.fabricmc.api.DedicatedServerModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.event.lifecycle.v1.*;
import net.fabricmc.fabric.api.event.player.*;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;

import net.minecraft.item.BlockItem;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.*;
import net.minecraft.util.hit.*;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import origins.Adventure.Hero;
import static net.minecraft.server.command.CommandManager.*;
import static origins.Adventure.check;

public final class OriginsServer implements DedicatedServerModInitializer {
    static Adventure game;
    static Talents talents;

    @Override public void onInitializeServer() {
        try {
            var bonds = BondModel.parse(Tables.bundled("families.tsv"));
            talents = new Talents(bonds,Tables.bundled("species.tsv"),Tables.bundled("roles.tsv"));
            game = new Adventure(bonds, EquipmentCatalog.parse(bonds, Tables.bundled("equipment.tsv")));
            Workshop.load();
        } catch (IOException e) { throw new UncheckedIOException(e); }
        registerCommands();
        net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents.AFTER_DEATH.register((victim,damage) -> {
            if (!(victim instanceof net.minecraft.entity.mob.HostileEntity)
                    || !(damage.getAttacker() instanceof ServerPlayerEntity player) || player.isSpectator()) return;
            var server=player.getServer();
            var state=RealmState.of(server);
            var id=player.getUuid();
            if (!state.registered(id)) return;
            var bond=state.hero(id).bond();
            UUID individual=bond==null ? null : bond.individual();
            // Damage can fire this callback before the cast commits wear and cooldown.
            server.send(new net.minecraft.server.ServerTask(server.getTicks(), () ->
                    state.update(id,h -> game.victory(h,individual))));
        });
        ServerLifecycleEvents.SERVER_STARTED.register(RealmState::of);
        ServerTickEvents.END_WORLD_TICK.register(Field::tick);
        ServerTickEvents.END_SERVER_TICK.register(SkillMenu::tick);
        ServerTickEvents.END_SERVER_TICK.register(Showcase::tick);
        ServerPlayConnectionEvents.DISCONNECT.register((handler,server) -> Showcase.forget(handler.player));
        ServerPlayConnectionEvents.DISCONNECT.register((handler,server) -> SkillMenu.disconnect(handler.player));
        ServerPlayConnectionEvents.DISCONNECT.register((handler,server) -> RealmState.of(server).release(handler.player.getUuid()));
        CobblemonEvents.STARTER_CHOSEN.subscribe(event -> { event.cancel(); });
        CobblemonEvents.THROWN_POKEBALL_HIT.subscribe(event -> { event.cancel(); });
        CobblemonEvents.ENTITY_SPAWN.subscribe(event -> {
            if (event.getEntity() instanceof PokemonEntity) event.cancel();
        });
        // Old managed individuals can arrive late after chunk unload. Never remove owned Pokémon.
        ServerEntityEvents.ENTITY_LOAD.register((entity, world) -> {
            if (!(entity instanceof PokemonEntity pokemon)) return;
            var pos = Field.home(pokemon);
            if (pos == null) return;
            world.getServer().send(new net.minecraft.server.ServerTask(world.getServer().getTicks(), () -> {
                if (!pokemon.isAlive() || !pokemon.getPokemon().isWild()) return;
                var site = RealmState.of(world.getServer()).habitats.get(pos);
                if (site==null || !pokemon.getUuid().equals(site.entity())) pokemon.discard();
            }));
        });
        UseItemCallback.EVENT.register((p,w,hand) -> {
            var stack = p.getStackInHand(hand);
            return stack.getItem() instanceof PokeBallItem ? TypedActionResult.fail(stack) : TypedActionResult.pass(stack);
        });
        UseBlockCallback.EVENT.register((p,w,hand,hit) -> {
            var item = p.getStackInHand(hand).getItem();
            if (item instanceof PokeBallItem || w.getBlockState(hit.getBlockPos()).getBlock() instanceof PCBlock
                    || (item instanceof BlockItem && !p.isCreative())) return ActionResult.FAIL;
            return ActionResult.PASS;
        });
        PlayerBlockBreakEvents.BEFORE.register((w,p,pos,block,be) -> p.isCreative()
                && (w.getRegistryKey()!=World.OVERWORLD || !RealmState.of(p.getServer()).veins.containsKey(pos)));
        AttackBlockCallback.EVENT.register((p,w,hand,pos,face) -> {
            if (!(p instanceof ServerPlayerEntity player) || w.getRegistryKey()!=World.OVERWORLD
                    || !RealmState.of(player.getServer()).veins.containsKey(pos)) return ActionResult.PASS;
            if (hand==Hand.MAIN_HAND) tell(player, () -> Field.mine(player,pos));
            return ActionResult.FAIL;
        });
        UseEntityCallback.EVENT.register((p,w,hand,target,hit) -> {
            if (p.getStackInHand(hand).getItem() instanceof PokeBallItem) return ActionResult.FAIL;
            if (!(target instanceof PokemonEntity pokemon) || !(p instanceof ServerPlayerEntity player))
                return ActionResult.PASS;
            if (hand==Hand.MAIN_HAND && p.getMainHandStack().isEmpty())
                tell(player, () -> Field.interact(player,pokemon));
            return ActionResult.FAIL;
        });
    }

    static String summary(Hero h) {
        var m = h.miner();
        var b = m.stock();
        String text = "Nv. " + h.level() + " · " + h.profile().role() + " · " + h.profile().realm()
                + " · Vínculo " + Talents.linkFree(h) + " · Atributos " + Talents.statsFree(h)
                + "\nMinería " + m.level() + " · Pico T" + m.pick() + " (" + m.durability()
                + "/30) · Q1/Q2/Q3 " + b.common()+"/"+b.fine()+"/"+b.rare();
        if (h.bond()==null) return text + (h.level()==1 ? "\nExtrae mineral o derrota un enemigo con /origins rol" :
                "\nBusca un ejemplar compatible e interactúa con la mano vacía");
        var f = game.bonds().family(h.bond().family());
        text += "\n" + h.bond().species() + " " + String.format(Locale.ROOT,"%.1f",h.bond().basisPoints()/100.0) + "% · " + h.samples() + " × " + f.material()
                + " · " + f.signature() + (h.learned() ? " ✓" : " (10%, 1 punto)");
        if (h.bond().basisPoints()>=2500) {
            int cap = game.bonds().cap(h.profile(),h.bond().species());
            text += cap==100 ? " · ¡Vínculo perfecto descubierto! Tope 100%" : " · Tope "+cap+"%";
        }
        if (h.item()==null) return text + "\n/origins forjar · 2 minerales de cualquier calidad";
        return text + "\n" + game.gear().require(h.item().design()).name() + " (" + h.item().condition()
                + "/100) · " + (h.equipped() ? "Equipado" : "Guardado");
    }

    static int tell(ServerPlayerEntity player, Supplier<String> operation) {
        try {
            check(player.isAlive() && !player.isSpectator(), "Acción no disponible");
            player.sendMessage(Text.literal(operation.get()),false);
            return 1;
        } catch (IllegalArgumentException | IllegalStateException e) {
            player.sendMessage(Text.literal(e.getMessage()).formatted(Formatting.RED),false);
            return 0;
        }
    }

    static BlockPos target(ServerPlayerEntity player) {
        check(player.getWorld().getRegistryKey()==World.OVERWORLD, "Solo en el mundo principal");
        var hit = player.raycast(5,0,false);
        check(hit.getType()==HitResult.Type.BLOCK, "Apunta al bloque a menos de cinco metros");
        return ((BlockHitResult)hit).getBlockPos();
    }

    private static void registerCommands() {
        CommandRegistrationCallback.EVENT.register((dispatcher,access,env) -> {
            var root = literal("origins").executes(c -> {
                c.getSource().sendMessage(Text.literal("/origins clases · rito · guia · estado · arbol · barra · skill 1–5 · ver · equipo · reserva · descansar · evolucionar · reiniciar"));
                return 1;
            });
            var rite = literal("rito");
            for (String realm : BondModel.REALMS) {
                var r = literal(realm);
                for (String role : BondModel.CLASSES) r.then(literal(role).executes(c -> {
                    var p = c.getSource().getPlayerOrThrow();
                    return tell(p, () -> summary(RealmState.of(p.getServer()).rite(p.getUuid(),realm,role))
                            + "\nConsulta /origins guia para localizar tu siguiente objetivo");
                }));
                rite.then(r);
            }
            root.then(rite);
            Map<String,UnaryOperator<Hero>> actions = Map.of("forjar",game::forge,"reparar",game::repair,
                    "equipar",game::toggle,"aprender",game::learn,"pico",h->game.pick(h,false),"mejorar",h->game.pick(h,true));
            actions.forEach((key,action) -> root.then(literal(key).executes(c -> {
                var p = c.getSource().getPlayerOrThrow();
                return tell(p, () -> summary(RealmState.of(p.getServer()).update(p.getUuid(),action)));
            })));
            root.then(literal("guia").executes(c -> {
                var p = c.getSource().getPlayerOrThrow();
                return tell(p, () -> Guide.next(p));
            }));
            root.then(literal("estado").executes(c -> {
                var p = c.getSource().getPlayerOrThrow();
                return tell(p, () -> summary(RealmState.of(p.getServer()).hero(p.getUuid())));
            }));
            root.then(literal("tecnica").executes(c -> {
                var p = c.getSource().getPlayerOrThrow();
                return tell(p, () -> Techniques.cast(p));
            }));
            root.then(literal("veta").requires(s -> s.hasPermissionLevel(2)).executes(c -> {
                var p = c.getSource().getPlayerOrThrow();
                return tell(p, () -> Field.registerVein(p.getServerWorld(),target(p)));
            }));
            root.then(literal("retirar").requires(s -> s.hasPermissionLevel(2)).executes(c -> {
                var p = c.getSource().getPlayerOrThrow();
                return tell(p, () -> Field.remove(p.getServerWorld(),target(p)));
            }));
            var site = literal("habitat").requires(s -> s.hasPermissionLevel(2));
            for (String realm : BondModel.REALMS) site.then(literal(realm)
                    .then(argument("species",StringArgumentType.word()).suggests((ctx,builder) -> {
                        game.bonds().families().stream().filter(f -> f.local(realm)).flatMap(f -> f.wild().stream())
                                .filter(name -> name.toLowerCase(Locale.ROOT).startsWith(builder.getRemainingLowerCase()))
                                .forEach(builder::suggest);
                        return builder.buildFuture();
                    }).executes(c -> {
                        var p = c.getSource().getPlayerOrThrow();
                        return tell(p, () -> Field.habitat(p.getServerWorld(),target(p).up(),realm,StringArgumentType.getString(c,"species")));
                    })));
            root.then(site);
            SkillMenu.register(root);
            dispatcher.register(root);
        });
    }
}
