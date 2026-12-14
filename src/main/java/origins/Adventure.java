package origins;

import java.util.*;
import origins.BondModel.*;
import origins.EquipmentCatalog.Item;

/** Pure transitions. Publish the returned state only on success, on the server thread. */
public record Adventure(BondModel bonds, EquipmentCatalog gear) {
    public record Stock(int common, int fine, int rare) {
        public Stock {
            if (common < 0 || fine < 0 || rare < 0 || (long) common + fine + rare > 9999)
                throw new IllegalArgumentException("Capacidad de la bolsa de mineral (9999)");
        }
        int total() { return common + fine + rare; }
        Stock pay(int count, int minGrade) {
            int a = minGrade <= 1 ? Math.min(common, count) : 0;
            int b = minGrade <= 2 ? Math.min(fine, count - a) : 0;
            int c = count - a - b;
            check(c <= rare, "Necesitas " + count + " minerales de calidad " + minGrade + " o superior");
            return new Stock(common - a, fine - b, rare - c);
        }
        Stock add(int grade, int amount) {
            return switch (grade) {
                case 1 -> new Stock(common + amount, fine, rare);
                case 2 -> new Stock(common, fine + amount, rare);
                case 3 -> new Stock(common, fine, rare + amount);
                default -> throw new IllegalArgumentException("Calidad inválida");
            };
        }
    }
    public record Miner(int xp, int pick, int durability, Stock stock) {
        public Miner {
            Objects.requireNonNull(stock);
            if (xp < 0 || xp > 1000 || pick < 1 || pick > 3 || durability < 0 || durability > 30)
                throw new IllegalArgumentException("Perfil de minería inválido");
        }
        int level() { return Math.min(10, 1 + xp / 50); }
        void eligible(int tier) {
            check(tier >= 1 && tier <= 3 && pick >= tier && level() >= 2*tier - 1,
                    "Requiere pico T" + tier + " y minería " + (2*tier - 1));
            check(durability > 0, "Repara el pico con /origins pico");
        }
    }
    public record Hero(Profile profile, Miner miner, Bond bond, int samples, Item item,
                       boolean equipped, boolean learned, long readyAt, Talents.Training training) {
        public Hero {
            Objects.requireNonNull(profile);
            Objects.requireNonNull(miner);
            Objects.requireNonNull(training);
            if (samples < 0 || samples > 3 || readyAt < 0 || (equipped && item == null)
                    || (bond == null && (samples != 0 || item != null || learned)))
                throw new IllegalArgumentException("Estado de personaje incoherente");
        }
        public int level() { int xp=miner.xp()+training.combatXp(); return xp==0 ? 1 : Math.min(10,2+xp/80); }
        public int points() { return Talents.linkFree(this); }
        Hero train(Talents.Training value) {
            return new Hero(profile, miner, bond, samples, item, equipped, learned, readyAt, value);
        }
        Hero linked(Bond value) {
            return new Hero(profile, miner, value, samples, item, equipped, learned, readyAt, training);
        }
        Hero withMiner(Miner value) {
            return new Hero(profile, value, bond, samples, item, equipped, learned, readyAt, training);
        }
    }

    public static void check(boolean ok, String reason) {
        if (!ok) throw new IllegalStateException(reason);
    }
    public Hero rite(Profile profile) {
        return new Hero(profile, new Miner(0, 1, 30, new Stock(0,0,0)), null, 0, null, false, false, 0, Talents.Training.empty());
    }
    public Hero pact(Hero h, UUID individual, String realm, String species) {
        var f = bonds.encounter(realm, species);
        check(h.bond == null, "Ya tienes un vínculo activo");
        check(h.level() >= 2, "Alcanza nivel 2 extrayendo mineral");
        check(bonds.cap(h.profile, species) > 0, "Sin afinidad para este pacto");
        var bond = bonds.start(h.profile, individual, species, h.level(), true, null);
        // One family sample per stage. The others unlock at 25% and 50% of real bond.
        return new Hero(h.profile, h.miner, bond, 1, null, false, false, h.readyAt, h.training);
    }
    public Hero harvest(Hero h, int tier, int qualityRoll, int yieldRoll) {
        var m = h.miner;
        m.eligible(tier);
        check(qualityRoll >= 0 && qualityRoll < 100 && yieldRoll >= 0 && yieldRoll < 100, "Tirada inválida");
        int bonus = 2*m.level() + 3*(m.pick-1);
        int grade = qualityRoll < 2*tier + bonus/2 ? 3 : qualityRoll < 18*tier + bonus ? 2 : 1;
        int amount = tier + (yieldRoll < 15 + bonus ? 1 : 0);
        Stock stock = m.stock.add(grade, amount);
        var miner = new Miner(Math.min(1000, m.xp+10*tier), m.pick, m.durability-1, stock);
        return progress(h.withMiner(miner),500*tier);
    }
    public Hero victory(Hero h, UUID partnerAtKill) {
        var t=h.training();
        var next=h.train(new Talents.Training(t.cooldowns(),t.attributes(),Math.min(720,t.combatXp()+8),t.mastery(),t.choices()));
        return h.bond!=null && h.bond.individual().equals(partnerAtKill) ? progress(next,250) : next;
    }
    private Hero progress(Hero h,int award) {
        if (h.bond == null) return h;
        var next = bonds.advance(h.profile, h.bond, award);
        int earned = Math.min(2, next.basisPoints()/2500) - Math.min(2, h.bond.basisPoints()/2500);
        return new Hero(h.profile, h.miner, next, h.samples+earned, h.item, h.equipped, h.learned, h.readyAt, h.training);
    }
    public Hero pick(Hero h, boolean upgrade) {
        var m = h.miner;
        if (upgrade) {
            check(m.pick < 3 && m.level() >= 2*m.pick+1, "Nivel de minería insuficiente o pico al máximo");
            return h.withMiner(new Miner(m.xp, m.pick+1, 30, m.stock.pay(5*m.pick, 1)));
        }
        check(m.durability < 30, "El pico está intacto");
        // A broken tool with an empty bag can always be patched for one extraction.
        if (m.stock.total()==0 && m.durability==0) return h.withMiner(new Miner(m.xp, m.pick, 1, m.stock));
        return h.withMiner(new Miner(m.xp, m.pick, 30, m.stock.pay(1, 1)));
    }
    public Hero forge(Hero h) {
        check(h.bond != null, "Primero necesitas un pacto");
        int stage = h.item == null ? 1 : gear.require(h.item.design()).stage()+1;
        check(stage<=bonds.family(h.bond.family()).stages().size(),"Última etapa del equipo");
        var design = gear.stage(h.bond.family(), stage);
        check(h.samples > 0, "Requiere otra muestra familiar al 25% o 50% de vínculo");
        var m = h.miner;
        Stock paid = m.stock.pay(2*stage, stage);
        var item = h.item == null ? new Item(UUID.randomUUID(), design.id(), 100) : gear.evolve(h.item, design.id());
        return new Hero(h.profile, new Miner(m.xp, m.pick, m.durability, paid), h.bond, h.samples-1,
                item, h.equipped, h.learned, h.readyAt, h.training);
    }
    public Hero repair(Hero h) {
        check(h.item != null && h.item.condition() < 100, "No hay equipo dañado");
        var m = h.miner;
        return new Hero(h.profile, new Miner(m.xp, m.pick, m.durability, m.stock.pay(2,1)),
                h.bond, h.samples, gear.repair(h.item, 50), h.equipped, h.learned, h.readyAt, h.training);
    }
    public Hero toggle(Hero h) {
        check(h.item != null, "Primero fabrica tu pieza familiar");
        return new Hero(h.profile, h.miner, h.bond, h.samples, h.item, !h.equipped, h.learned, h.readyAt, h.training);
    }
    private Skill skill(Bond bond) {
        boolean armor = gear.armor(gear.stage(bond.family(), 1));
        return new Skill(bond.family(), 1000, 1, !armor, armor);
    }
    public Hero learn(Hero h) {
        check(h.bond != null && !h.learned && bonds.canLearn(h.profile,h.bond,skill(h.bond),h.level(),0),
                "Técnica ya aprendida o falta vínculo (10%) y un punto");
        return new Hero(h.profile, h.miner, h.bond, h.samples, h.item, h.equipped, true, h.readyAt, h.training);
    }
    public Hero cast(Hero h, long tick) {
        check(h.equipped && h.item.usable(), "Equipa una pieza en buen estado");
        var piece = gear.require(h.item.design());
        boolean armor = gear.armor(piece);
        check(bonds.canUse(h.bond, skill(h.bond), new Gear(piece.family(), !armor, armor), h.learned),
                "Aprende la técnica y comprueba tu vínculo");
        check(tick >= h.readyAt, "Espera " + ((h.readyAt-tick+19)/20) + " s");
        return new Hero(h.profile, h.miner, h.bond, h.samples, gear.wear(h.item, 5), true, true,
                Math.addExact(tick, 400), h.training);
    }
    public Hero evolve(Hero h) {
        check(h.bond!=null && h.item!=null,"Se requiere vínculo y equipo familiar");
        var b = h.bond;
        var stages = bonds.family(b.family()).stages();
        int next = stages.indexOf(b.species())+1;
        check(next<stages.size(),"Última evolución");
        check(b.basisPoints()>=2500*next && gear.require(h.item.design()).stage()>next,
                "Mejora tu pieza y alcanza el " + 25*next + "%");
        String species = stages.get(next);
        int points = Math.min(b.basisPoints(),bonds.cap(h.profile,species)*100);
        var changed = h.linked(new Bond(b.individual(),b.family(),species,points,List.of()));
        validate(changed);
        return changed;
    }
    public void validate(Hero h) {
        bonds.validate(h.profile);
        Talents.validate(h);
        var m = h.miner;
        check(m.level() >= 2*m.pick-1, "Pico incompatible");
        if (h.bond == null) return;
        check(h.level() >= 2 && bonds.valid(h.profile,h.bond), "Vínculo inválido");
        int stage = 0;
        if (h.item != null) {
            var piece = gear.require(h.item.design());
            check(piece.family().equals(h.bond.family()), "Equipo ajeno");
            stage = piece.stage();
        }
        check(stage+h.samples == 1+Math.min(2,h.bond.basisPoints()/2500), "Muestras inválidas");
        check(!h.learned || bonds.canLearn(h.profile,h.bond,skill(h.bond),h.level(),0), "Técnica inválida");
    }
}
