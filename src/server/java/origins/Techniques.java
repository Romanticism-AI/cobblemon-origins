package origins;

import java.util.Comparator;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import static net.minecraft.entity.effect.StatusEffects.*;
import static origins.Adventure.check;
import static origins.OriginsServer.game;

/** Alpha PvE actions. Attack effects never select players or their partners. */
final class Techniques {
    static String cast(ServerPlayerEntity player) {
        var state = RealmState.of(player.getServer());
        var hero = state.hero(player.getUuid());
        var next = game.cast(hero, player.getServer().getOverworld().getTime());
        var family = game.bonds().family(next.bond().family());
        int stage = game.gear().require(next.item().design()).stage();
        apply(player, family.id(), stage);
        state.update(player.getUuid(), ignored -> next);
        player.getServerWorld().spawnParticles(ParticleTypes.ENCHANT,player.getX(),player.getY()+1,player.getZ(),
                12,0.4,0.4,0.4,0.2);
        return family.signature() + " · " + next.item().condition() + "/100";
    }

    static void apply(ServerPlayerEntity player, String family, int stage) {
        var world = player.getServerWorld();
        int duration = 80 + 20*stage;
        var enemies = world.getEntitiesByClass(HostileEntity.class, player.getBoundingBox().expand(8),
                e -> e.isAlive() && !e.isTeammate(player) && player.squaredDistanceTo(e)<=64 && player.canSee(e));
        var effect = switch (family) {
            case "squirtle","sandshrew" -> RESISTANCE;
            case "rattata","growlithe" -> SPEED;
            case "pidgey" -> SLOW_FALLING;
            case "abra" -> INVISIBILITY;
            case "machop" -> STRENGTH;
            case "clefairy","chansey" -> REGENERATION;
            default -> null;
        };
        if (effect!=null) {
            check(!player.hasStatusEffect(effect) && player.addStatusEffect(new StatusEffectInstance(effect,duration)),
                    "El efecto no se puede aplicar ahora");
            switch (family) {
                case "pidgey" -> enemies.stream().filter(e -> e.squaredDistanceTo(player)<=16).forEach(e ->
                        e.takeKnockback(0.7,player.getX()-e.getX(),player.getZ()-e.getZ()));
                case "clefairy" -> {
                    for (var ally : world.getPlayers()) if (ally!=player && ally.isAlive() && !ally.isSpectator()
                            && player.squaredDistanceTo(ally)<=36 && player.canSee(ally))
                        ally.addStatusEffect(new StatusEffectInstance(REGENERATION,duration));
                }
                case "chansey" -> player.heal(2);
                case "squirtle" -> player.addStatusEffect(new StatusEffectInstance(WATER_BREATHING,duration));
                case "growlithe" -> player.addStatusEffect(new StatusEffectInstance(FIRE_RESISTANCE,duration));
                case "sandshrew" -> player.addStatusEffect(new StatusEffectInstance(ABSORPTION,duration));
            }
            return;
        }
        if (family.equals("jigglypuff")) {
            boolean affected = false;
            for (var mob : enemies) if (mob.squaredDistanceTo(player)<=25)
                affected |= mob.addStatusEffect(new StatusEffectInstance(SLOWNESS, duration, 2));
            check(affected,"No hay enemigos vulnerables a cinco bloques");
            return;
        }
        int range = switch (family) {
            case "weedle","zubat" -> 3;
            case "geodude","pikachu","spearow" -> 8;
            default -> 6;
        };
        var target = enemies.stream().filter(e -> e.squaredDistanceTo(player)<=range*range)
                .filter(e -> player.getRotationVector().dotProduct(e.getEyePos().subtract(player.getEyePos()).normalize())>0.7)
                .min(Comparator.comparingDouble(e -> player.squaredDistanceTo(e)))
                .orElseThrow(() -> new IllegalStateException("Mira a un enemigo a menos de " + range + " bloques"));
        var source = player.getDamageSources().playerAttack(player);
        switch (family) {
            case "ekans" -> check(target.addStatusEffect(new StatusEffectInstance(SLOWNESS,duration,3)), "Objetivo resistente");
            case "psyduck" -> check(target.addStatusEffect(new StatusEffectInstance(WEAKNESS,duration,1)), "Objetivo resistente");
            case "geodude","spearow","pikachu","weedle","zubat","seel","charmander","bulbasaur" -> {
                float previous = target.getHealth();
                check(target.damage(source,stage + (family.equals("geodude") ? 3 : 2)), "Objetivo inmune");
                switch (family) {
                    case "charmander" -> target.setOnFireFor(2);
                    case "zubat","bulbasaur" -> player.heal(Math.clamp((previous-target.getHealth())/2,0f,2f));
                    case "weedle" -> target.addStatusEffect(new StatusEffectInstance(POISON,60));
                    case "seel" -> target.addStatusEffect(new StatusEffectInstance(SLOWNESS,duration));
                    case "pikachu" -> target.addStatusEffect(new StatusEffectInstance(SLOWNESS,30,4));
                    case "spearow" -> target.takeKnockback(0.4,player.getX()-target.getX(),player.getZ()-target.getZ());
                }
            }
            default -> throw new IllegalStateException("Técnica no implementada");
        }
    }
}
