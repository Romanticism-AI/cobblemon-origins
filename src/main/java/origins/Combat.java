package origins;

import java.util.*;
import origins.Adventure.Hero;
import static origins.Adventure.check;

/** Plan first. Commit only after target validation, before dispatching synchronous damage events. */
record Combat(Adventure game,Talents talents) {
    record Move(String key,String name,String mode,int power,int ticks,int range,int cooldown,
                Set<String> effects,Hero next) {}
    static String signature(String name) {
        return switch(name) {
            case "Ice Fang","Avalanche","Ice Ball","Ice Shard","Icy Wind" -> "escarcha";
            case "Withdraw","Metal Claw","Iron Head","Defense Curl" -> "coraza";
            case "Snarl","Crunch","Psybeam","Psyshock","Dark Pulse","Hex","Confusion" -> "desarme";
            case "Razor Shell","Air Slash","Wing Attack","Force Palm","Peck","Rock Slide","Rock Blast","Rock Throw" -> "empuje";
            case "Aerial Ace","Aqua Jet","Quick Attack" -> "prisa";
            case "Will-O-Wisp","Flame Wheel","Ember","Lava Plume","Flame Charge" -> "brasa";
            case "Life Dew","Recover","Synthesis","Morning Sun","Roost","Soft-Boiled" -> "cura";
            case "Heal Bell" -> "purga";
            case "Aurora Veil" -> "barrera";
            case "Spark","Thunder Punch","Discharge","Astonish","Dragon Breath","Thunder Shock","Glare" -> "choque";
            case "Fury Cutter","Dragon Claw","Bite","Wood Hammer","Low Kick" -> "vigor";
            case "Poison Jab","Poison Sting" -> "toxina";
            case "Electroweb","String Shot","Sand Tomb","Sing" -> "raiz";
            case "Razor Leaf","Shadow Ball" -> "pulso";
            case "Absorb","Mega Drain","Leech Seed" -> "drenaje";
            case "Teleport" -> "niebla";
            case "Gust" -> "ola";
            default -> throw new IllegalArgumentException(name);
        };
    }
    Move plan(Hero h,int slot,long now) {
        if (slot==5) {
            var next=game.cast(h,now);
            var family=game.bonds().family(h.bond().family());
            var name=family.signature();
            int stage=game.gear().require(h.item().design()).stage();
            var effect=signature(name);
            String key=switch(name) {
                case "Gust","Sing","Discharge","Avalanche","Lava Plume" -> "wave";
                case "Life Dew","Aurora Veil","Heal Bell","Morning Sun" -> "party";
                case "Withdraw","Defense Curl","Recover","Soft-Boiled","Roost","Teleport","Synthesis","Quick Attack" -> "self";
                default -> "strike";
            };
            int range=key.equals("strike")?switch(family.role()){case "Warrior","Rogue"->5;case "Hunter"->13;default->9;}:6;
            return new Move(key,name,"special",3+stage,80+20*stage,range,400,Set.of(effect),next);
        }
        var skill=talents.skill(h,slot);
        var t=h.training();
        long left=t.cooldowns().get(slot-1)-now;
        check(left<=0,"Espera "+((left+19)/20)+" s");
        var cast=talents.plan(h,slot);
        var choice=talents.selected(h,slot);
        int range=cast.radius()+switch(skill.key()) {
            case "shot","snare","volley"->9;
            case "burst","chain"->4;
            case "cut","poison","smoke","execute"->-1;
            case "smite"->5;
            default->0;
        };
        var next=h.train(t.used(slot,Math.addExact(now,cast.cooldown())));
        if(cast.linked()) next=new Hero(h.profile(),h.miner(),h.bond(),h.samples(),game.gear().wear(h.item(),1),
                true,true,h.readyAt(),next.training());
        game.validate(next);
        return new Move(skill.key(),choice.name(),choice.mode(),cast.strength(),cast.duration(),range,
                cast.cooldown(),cast.effects(),next);
    }
}
