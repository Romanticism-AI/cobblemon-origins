package origins;

import java.util.*;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import static net.minecraft.entity.effect.StatusEffects.*;
import static origins.Adventure.check;
import static origins.OriginsServer.*;

/** The class action works before the first pact. Only its species modifiers need active equipment. */
final class RoleCombat {
    static String cast(ServerPlayerEntity player) {
        var state = RealmState.of(player.getServer());
        var h = state.hero(player.getUuid());
        var t = h.training();
        long now = player.getServer().getOverworld().getTime();
        check(now>=t.ready(),"Espera "+((t.ready()-now+19)/20)+" s");
        var plan = talents.plan(h);
        var next = h.train(new Talents.Training(t.roles(),t.attributes(),now+plan.cooldown(),t.combatXp(),t.mastery()));
        if (plan.linked()) next = new Adventure.Hero(next.profile(),next.miner(),next.bond(),next.samples(),
                game.gear().wear(next.item(),1),true,true,next.readyAt(),next.training());
        game.validate(next);
        String role = h.profile().role();
        apply(player,role,plan);
        var committed = next;
        state.update(player.getUuid(),ignored -> committed);
        return talents.branches(role).getFirst().ability() + (plan.linked() ? " · "+h.bond().species() : "")
                + " · " + plan.cooldown()/20.0 + " s";
    }

    private static List<HostileEntity> enemies(ServerPlayerEntity player, int range) {
        return player.getServerWorld().getEntitiesByClass(HostileEntity.class,player.getBoundingBox().expand(range),
                e -> e.isAlive() && !e.isTeammate(player) && player.squaredDistanceTo(e)<=range*range && player.canSee(e))
                .stream().sorted(Comparator.comparingDouble(e -> player.squaredDistanceTo(e))).toList();
    }

    private static HostileEntity aim(ServerPlayerEntity p, List<HostileEntity> mobs) {
        return mobs.stream().filter(e -> p.getRotationVector().dotProduct(
                e.getEyePos().subtract(p.getEyePos()).normalize())>0.70).findFirst()
                .orElseThrow(() -> new IllegalStateException("Apunta a un enemigo visible dentro del alcance"));
    }

    static void apply(ServerPlayerEntity p, String role, Talents.Cast plan) {
        int radius = plan.radius();
        int range = switch (role) {
            case "Hunter" -> radius+9;
            case "Mage" -> radius+4;
            case "Rogue" -> 3+(radius-4);
            default -> radius;
        };
        var mobs = enemies(p,range);
        var world = p.getServerWorld();
        var target = role.equals("Warrior") || role.equals("Priest") ?
                (mobs.isEmpty()? null : mobs.getFirst()) : aim(p,mobs);
        int power = plan.strength();
        var source = p.getDamageSources().playerAttack(p);
        switch (role) {
            case "Warrior" -> {
                p.addStatusEffect(new StatusEffectInstance(RESISTANCE,plan.duration()));
                for (var e : mobs.stream().limit(4).toList()) e.damage(source,power-1);
            }
            case "Priest" -> {
                p.heal(power);
                for (var ally : world.getPlayers()) if (ally!=p && ally.isAlive() && !ally.isSpectator()
                        && p.squaredDistanceTo(ally)<=radius*radius && p.canSee(ally)) ally.heal(power);
                p.addStatusEffect(new StatusEffectInstance(REGENERATION,plan.duration()));
            }
            case "Rogue" -> {
                check(target.damage(source,power+2),"Objetivo inmune");
                p.addStatusEffect(new StatusEffectInstance(SPEED,plan.duration()/2));
            }
            case "Hunter" -> {
                check(target.damage(source,power+(target.squaredDistanceTo(p)>=49 ? 2 : 1)),"Objetivo inmune");
                target.addStatusEffect(new StatusEffectInstance(GLOWING,plan.duration()));
            }
            case "Mage" -> {
                check(target.damage(source,power+1),"Objetivo inmune");
                for (var e : mobs) if (e!=target && e.squaredDistanceTo(target)<=9) e.damage(source,power-1);
            }
            default -> throw new IllegalArgumentException("Clase desconocida");
        }
        for (var effect : plan.effects()) modify(p,target,mobs,effect,plan.duration());
        var at = target==null ? p.getPos() : target.getPos();
        world.spawnParticles(ParticleTypes.ENCHANT,at.x,at.y+1,at.z,14,0.45,0.45,0.45,0.15);
    }

    static void modify(ServerPlayerEntity p, HostileEntity target, List<HostileEntity> mobs, String key,int time) {
        switch (key) {
            case "barrera" -> p.addStatusEffect(new StatusEffectInstance(ABSORPTION,time));
            case "cura" -> p.addStatusEffect(new StatusEffectInstance(REGENERATION,time));
            case "prisa" -> p.addStatusEffect(new StatusEffectInstance(SPEED,time));
            case "salto" -> p.addStatusEffect(new StatusEffectInstance(JUMP_BOOST,time));
            case "niebla" -> p.addStatusEffect(new StatusEffectInstance(INVISIBILITY,time));
            case "purga" -> { p.removeStatusEffect(POISON); p.removeStatusEffect(SLOWNESS); }
            case "vigor" -> p.addStatusEffect(new StatusEffectInstance(STRENGTH,time));
            case "coraza" -> p.addStatusEffect(new StatusEffectInstance(RESISTANCE,time));
            case "rastreo" -> mobs.forEach(e -> e.addStatusEffect(new StatusEffectInstance(GLOWING,time)));
            case "escarcha","ola","pulso" -> {
                int affected = 0;
                for (var e : mobs) {
                    if (target!=null && e.squaredDistanceTo(target)>16) continue;
                    if (key.equals("escarcha")) e.addStatusEffect(new StatusEffectInstance(SLOWNESS,time));
                    if (key.equals("ola")) e.takeKnockback(0.65,p.getX()-e.getX(),p.getZ()-e.getZ());
                    if (key.equals("pulso") && e!=target) e.damage(p.getDamageSources().indirectMagic(p,p),2);
                    if (++affected==5) break;
                }
            }
            case "drenaje" -> { if (target!=null) p.heal(2); }
            case "brasa" -> { if (target!=null) target.setOnFireFor(time/40f); }
            case "choque" -> { if (target!=null) target.addStatusEffect(new StatusEffectInstance(SLOWNESS,time/3,5)); }
            case "raiz" -> { if (target!=null) target.addStatusEffect(new StatusEffectInstance(SLOWNESS,time/2,6)); }
            case "toxina" -> { if (target!=null) target.addStatusEffect(new StatusEffectInstance(POISON,time)); }
            case "desarme" -> { if (target!=null) target.addStatusEffect(new StatusEffectInstance(WEAKNESS,time)); }
            case "empuje" -> { if (target!=null) target.takeKnockback(0.75,p.getX()-target.getX(),p.getZ()-target.getZ()); }
            default -> throw new IllegalStateException("Efecto desconocido "+key);
        }
    }

    static void signature(ServerPlayerEntity p, String family, int stage) {
        var f = game.bonds().family(family);
        var moves = switch (f.signature()) {
            case "Ice Fang","Avalanche","Ice Ball","Ice Shard","Icy Wind" -> "escarcha";
            case "Metal Claw","Iron Head" -> "coraza";
            case "Snarl","Crunch","Psybeam","Psyshock","Dark Pulse","Hex" -> "desarme";
            case "Razor Shell","Air Slash","Wing Attack","Force Palm","Rock Slide","Rock Blast" -> "empuje";
            case "Aerial Ace","Aqua Jet","Flame Charge" -> "prisa";
            case "Will-O-Wisp","Flame Wheel","Ember","Lava Plume" -> "brasa";
            case "Life Dew","Recover","Synthesis","Morning Sun","Roost" -> "cura";
            case "Heal Bell" -> "purga";
            case "Aurora Veil" -> "barrera";
            case "Spark","Thunder Punch","Discharge","Astonish","Dragon Breath" -> "choque";
            case "Fury Cutter","Dragon Claw","Bite","Wood Hammer","Quick Attack" -> "vigor";
            case "Poison Jab" -> "toxina";
            case "Electroweb","String Shot","Sand Tomb" -> "raiz";
            case "Razor Leaf","Shadow Ball" -> "pulso";
            case "Absorb","Mega Drain","Leech Seed" -> "drenaje";
            default -> throw new IllegalStateException("Firma desconocida "+f.signature());
        };
        int duration = 80+stage*20;
        if (moves.equals("cura") || moves.equals("purga") || moves.equals("barrera")) {
            modify(p,null,List.of(),moves,duration);
            if (moves.equals("purga")) modify(p,null,List.of(),"cura",duration);
            for (var ally : p.getServerWorld().getPlayers())
                if (ally!=p && ally.isAlive() && !ally.isSpectator() && ally.squaredDistanceTo(p)<=36 && p.canSee(ally))
                    modify(ally,null,List.of(),moves,duration);
        } else {
            int range = switch (f.role()) { case "Rogue","Warrior" -> 4; case "Hunter" -> 12; default -> 8; };
            var mobs = enemies(p,range);
            var target = aim(p,mobs);
            check(target.damage(p.getDamageSources().playerAttack(p),stage+3),"Objetivo inmune");
            modify(p,target,mobs,moves,duration);
        }
    }
}
