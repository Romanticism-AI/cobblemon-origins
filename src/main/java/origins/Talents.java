package origins;

import java.util.*;
import origins.Adventure.Hero;
import static origins.Adventure.check;

/** Immutable choices. Rank costs and prerequisites are also replayed when reading saves. */
public final class Talents {
    public static final List<String> ATTRIBUTES = List.of("potencia","temple","agilidad","espiritu");
    public static final Map<String,String> MASTERY=Map.of(
            "potencia","Impacto · +2 potencia, −1 bloque de alcance",
            "temple","Presencia · +2 bloques de alcance, −1 potencia",
            "agilidad","Cadencia · −2 s de espera, −1 s de duración",
            "espiritu","Persistencia · +3 s de duración, +1 s de espera");
    public static final List<String> NODES = List.of("alba","ocaso","dominio","resonancia","plenitud");
    public static final Map<String,String> EFFECTS = Map.ofEntries(
        Map.entry("brasa","Enciende al objetivo"), Map.entry("escarcha","Ralentiza en área"),
        Map.entry("toxina","Envenena"), Map.entry("choque","Paraliza brevemente"),
        Map.entry("ola","Repele en área"), Map.entry("desarme","Debilita el ataque enemigo"),
        Map.entry("pulso","Daña a enemigos próximos al impacto"), Map.entry("drenaje","Recupera vida si alcanzas un enemigo"),
        Map.entry("barrera","Concede absorción"), Map.entry("cura","Regenera vida"),
        Map.entry("prisa","Aumenta la velocidad"), Map.entry("salto","Mejora el salto"),
        Map.entry("niebla","Otorga invisibilidad"), Map.entry("purga","Limpia veneno y lentitud"),
        Map.entry("empuje","Aleja al objetivo"), Map.entry("vigor","Concede fuerza"),
        Map.entry("coraza","Concede resistencia"), Map.entry("rastreo","Revela enemigos cercanos"),
        Map.entry("raiz","Inmoviliza al objetivo"));
    public record Training(List<Long> cooldowns, List<String> attributes, int combatXp, String mastery, List<String> choices) {
        public Training {
            cooldowns = List.copyOf(cooldowns);
            attributes = List.copyOf(attributes);
            choices=List.copyOf(choices);
            check(choices.size()==4 && choices.stream().allMatch(Set.of("-","a","b")::contains),"Elecciones inválidas");
            Objects.requireNonNull(mastery);
            check(cooldowns.size()==4 && cooldowns.stream().allMatch(v -> v>=0) && combatXp>=0 && combatXp<=720,"Espera de rol inválida");
        }
        static Training empty() { return new Training(Collections.nCopies(4,0L),List.of(),0,"",Collections.nCopies(4,"-")); }
        Training used(int slot,long tick) {
            var next=new ArrayList<>(cooldowns);
            next.set(slot-1,tick);
            return new Training(next,attributes,combatXp,mastery,choices);
        }
        int rank(String key) { return Collections.frequency(attributes,key); }
    }
    record Variant(String name,String mode,String description) {}
    private final Map<String,List<Variant>> options=new HashMap<>();
    List<Variant> options(Skill skill) { return options.get(skill.key()); }
    static int choiceLevel(int slot) {
        check(slot>=1 && slot<=4,"Ranura inválida");
        return switch(slot) {case 1->2; case 2->4; case 3->7; default->10;};
    }
    Hero choose(Hero h,int slot,String choice) {
        check(h.level()>=choiceLevel(slot),"Requiere nivel "+choiceLevel(slot));
        check("a".equals(choice)||"b".equals(choice),"Elige a o b");
        var t=h.training();
        var list=new ArrayList<>(t.choices);
        check(list.get(slot-1).equals("-"),"Ya elegiste una variante para esta habilidad");
        list.set(slot-1,choice);
        var updated=h.train(new Training(t.cooldowns,t.attributes,t.combatXp,t.mastery,list));
        verify(updated);
        return updated;
    }
    Variant selected(Hero h,int slot) {
        var skill=skill(h,slot);
        return switch(h.training().choices().get(slot-1)) {
            case "a" -> options(skill).getFirst();
            case "b" -> options(skill).getLast();
            default -> new Variant(skill.name(),"base",skill.description());
        };
    }
    public record Skill(String role,int slot,int level,String key,String name,int seconds,String description) {}
    public record Tree(String species, String family, int generation, String element, String action,
                       List<String> dawn, List<String> dusk) {
        List<String> fork(String node) { return node.equals("alba") ? dawn : dusk; }
    }
    private final Map<String,Tree> trees = new TreeMap<>();
    private final Map<String,List<Skill>> skills = new LinkedHashMap<>();

    public Talents(BondModel model, List<String> species, List<String> roles,List<String> variants) {
        Set<List<String>> pairs = new HashSet<>();
        for (var c : Tables.rows(species,"species family generation element action path_a follow_a path_b follow_b")) {
            var f = model.family(c[1]);
            var t = new Tree(c[0],c[1],Integer.parseInt(c[2]),c[3],c[4],List.of(c[5],c[6]),List.of(c[7],c[8]));
            var pair = List.of(c[5],c[6],c[7],c[8]);
            check(f.bindable() && f.stages().contains(t.species()) && t.generation()>=1 && t.generation()<=9
                    && EFFECTS.containsKey(t.action()) && EFFECTS.keySet().containsAll(pair)
                    && Set.copyOf(pair).size()==4 && pairs.add(pair) && pairs.add(List.of(c[7],c[8],c[5],c[6]))
                    && trees.put(t.species(),t)==null,"Árbol incorrecto o repetido para "+c[0]);
        }
        for (var f : model.families()) if (f.bindable())
            check(trees.keySet().containsAll(f.stages()),"Árbol incompleto para "+f.id());
        Set<String> keys=new HashSet<>();
        for (var c : Tables.rows(roles,"role slot level key name seconds description")) {
            var b=new Skill(c[0],Integer.parseInt(c[1]),Integer.parseInt(c[2]),c[3],c[4],Integer.parseInt(c[5]),c[6]);
            var list=skills.computeIfAbsent(b.role(),r -> new ArrayList<>());
            check(BondModel.CLASSES.contains(b.role()) && b.slot()==list.size()+1 && b.slot()<=4
                    && b.level()==Math.max(1,3*(b.slot()-1)) && b.seconds()>=8 && b.seconds()<=30
                    && keys.add(b.key()),"Habilidad incorrecta "+b.key());
            list.add(b);
        }
        for (var c:Tables.rows(variants,"skill a_name a_mode a_description b_name b_mode b_description")) {
            check(keys.contains(c[0]) && !c[2].equals(c[5]) && options.put(c[0],
                    List.of(new Variant(c[1],c[2],c[3]),new Variant(c[4],c[5],c[6])))==null,"Variante inválida");
        }
        check(options.keySet().equals(keys),"Habilidades sin alternativas");
        for (String role : BondModel.CLASSES) check(skills(role).size()==4,"Faltan habilidades para "+role);
    }
    Tree tree(String species) {
        var t = trees.get(species);
        check(t!=null,"Especie sin árbol");
        return t;
    }
    List<Skill> skills(String role) { return List.copyOf(skills.getOrDefault(role,List.of())); }
    Skill skill(Hero h,int slot) {
        check(slot>=1 && slot<=4,"Ranura de clase inválida");
        var skill=skills(h.profile().role()).get(slot-1);
        check(h.level()>=skill.level(),"Se desbloquea al nivel "+skill.level());
        return skill;
    }
    static int linkBudget(Hero h) { return h.level()-1-h.level()/3; }
    static int linkFree(Hero h) {
        return linkBudget(h)-(h.learned()?1:0)-(h.bond()==null?0:h.bond().path().size());
    }
    static int statsFree(Hero h) { return h.level()-1-h.training().attributes.size(); }

    static void validate(Hero h) {
        check(linkFree(h)>=0 && statsFree(h)>=0,"Puntos insuficientes");
        var t = h.training();
        for(int slot=1;slot<=4;slot++) check(h.level()>=choiceLevel(slot)
                || t.choices.get(slot-1).equals("-"),"Variante prematura");
        for (String a : t.attributes)
            check(ATTRIBUTES.contains(a) && t.rank(a)<=3,"Atributo incorrecto o al máximo");
        check(t.mastery.isEmpty() || (h.level()>=7 && ATTRIBUTES.contains(t.mastery) && t.rank(t.mastery)==3),
                "La maestría requiere nivel 7 y tres rangos de ese atributo");
        if (h.bond()==null) return;
        var path = h.bond().path();
        check(h.learned() || path.isEmpty(),"Aprende la técnica antes de elegir una senda");
        for (int i=0;i<path.size();i++) {
            String node = path.get(i);
            boolean valid = switch (i) {
                case 0 -> node.equals("alba") || node.equals("ocaso");
                case 1 -> node.equals(path.getFirst());
                case 2 -> node.equals("dominio");
                case 3 -> node.equals("resonancia");
                case 4 -> node.equals("plenitud");
                default -> false;
            };
            check(valid,"Senda incompatible o requisito anterior pendiente");
            int required = switch (i) { case 0->25; case 1->50; case 2->62; case 3->94; default->100; };
            check(h.bond().basisPoints()>=required*100,"Vínculo necesario "+required+"%");
        }
    }
    void verify(Hero h) {
        validate(h);
    }
    private static List<String> append(List<String> source, String key) {
        var copy = new ArrayList<>(source);
        copy.add(key);
        return copy;
    }
    Hero spend(Hero h, String group, String key) {
        var t = h.training();
        Hero next = switch (group) {
            case "atributo" -> h.train(new Training(t.cooldowns,append(t.attributes,key),t.combatXp,t.mastery,t.choices));
            case "maestria" -> {
                check(t.mastery.isEmpty() && MASTERY.containsKey(key),"Solo puedes elegir una maestría");
                yield h.train(new Training(t.cooldowns,t.attributes,t.combatXp,key,t.choices));
            }
            case "vinculo" -> {
                check(h.bond()!=null,"Primero forma un vínculo");
                yield h.linked(h.bond().train(append(h.bond().path(),key)));
            }
            default -> throw new IllegalArgumentException("Árbol desconocido");
        };
        verify(next);
        return next;
    }
    Hero reset(Hero h) {
        var m = h.miner();
        var paid = m.stock().pay(3,1);
        var next = h.withMiner(new Adventure.Miner(m.xp(),m.pick(),m.durability(),paid))
                .train(new Training(h.training().cooldowns,List.of(),h.training().combatXp,"",Collections.nCopies(4,"-")));
        return h.bond()==null ? next : next.linked(h.bond().train(List.of()));
    }
    static boolean active(Hero h) {
        return h.learned() && h.equipped() && h.item().usable() && h.bond().basisPoints()>=1000;
    }
    record Cast(int strength, int duration, int cooldown, int radius, Set<String> effects, boolean linked) {}
    Cast plan(Hero h) { return plan(h,1); }
    Cast plan(Hero h,int slot) {
        var skill=skill(h,slot);
        verify(h);
        var t = h.training();
        Set<String> effects = new LinkedHashSet<>();
        int depth = active(h) ? h.bond().path().size() : 0;
        if (active(h)) {
            var tree=tree(h.bond().species());
            if (slot==1) effects.add(tree.action());
            if (depth>0) {
                var fork=tree.fork(h.bond().path().getFirst());
                if (slot==2 || (slot==4 && depth>=3)) effects.add(fork.getFirst());
                if ((slot==3 && depth>=2) || (slot==4 && depth>=3)) effects.add(fork.getLast());
                if (depth==5 && slot==4)
                    effects.add(tree.fork(h.bond().path().getFirst().equals("alba")?"ocaso":"alba").getFirst());
            }
        }
        int power = 3+t.rank("potencia")+(depth>=3?1:0);
        int ticks = 60+20*t.rank("espiritu")+(depth>=4?40:0);
        int cooldown = skill.seconds()*20-15*t.rank("agilidad")-(depth==5?20:0);
        int radius=4+t.rank("temple");
        switch(t.mastery) {
            case "potencia" -> { power+=2; radius--; }
            case "temple" -> { radius+=2; power--; }
            case "agilidad" -> { cooldown-=40; ticks-=20; }
            case "espiritu" -> { ticks+=60; cooldown+=20; }
        }
        return new Cast(power,ticks,cooldown,radius,Collections.unmodifiableSet(effects),!effects.isEmpty());
    }
}
