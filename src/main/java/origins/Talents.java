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
    public record Training(List<String> roles, List<String> attributes, long ready, int combatXp, String mastery) {
        public Training {
            roles = List.copyOf(roles);
            attributes = List.copyOf(attributes);
            Objects.requireNonNull(mastery);
            check(ready>=0 && combatXp>=0 && combatXp<=720,"Espera de rol inválida");
        }
        static Training empty() { return new Training(List.of(),List.of(),0,0,""); }
        int rank(String key) { return Collections.frequency(attributes,key); }
    }
    public record Branch(String role, String ability, String key, String name, List<String> effects) {}
    public record Tree(String species, String family, int generation, String element, String action,
                       List<String> dawn, List<String> dusk) {
        List<String> fork(String node) { return node.equals("alba") ? dawn : dusk; }
    }
    private final Map<String,Tree> trees = new TreeMap<>();
    private final Map<String,Branch> branches = new LinkedHashMap<>();

    public Talents(BondModel model, List<String> species, List<String> roles) {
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
        for (var c : Tables.rows(roles,"role ability branch name first second final")) {
            var b = new Branch(c[0],c[1],c[2],c[3],List.of(c[4],c[5],c[6]));
            check(BondModel.CLASSES.contains(b.role()) && EFFECTS.keySet().containsAll(b.effects())
                    && branches.put(b.key(),b)==null,"Arquetipo incorrecto "+b.key());
        }
        for (String role : BondModel.CLASSES) check(branches(role).size()==3,"Faltan arquetipos para "+role);
    }
    Tree tree(String species) {
        var t = trees.get(species);
        check(t!=null,"Especie sin árbol");
        return t;
    }
    List<Branch> branches(String role) {
        return branches.values().stream().filter(b -> b.role.equals(role)).toList();
    }
    static int roleBudget(Hero h) { return h.level()/3; } // levels 3,6,9
    static int linkBudget(Hero h) { return h.level()-1-roleBudget(h); }
    static int roleFree(Hero h) { return roleBudget(h)-h.training().roles.size(); }
    static int linkFree(Hero h) {
        return linkBudget(h)-(h.learned()?1:0)-(h.bond()==null?0:h.bond().path().size());
    }
    static int statsFree(Hero h) { return h.level()-1-h.training().attributes.size(); }

    static void validate(Hero h) {
        check(roleFree(h)>=0 && linkFree(h)>=0 && statsFree(h)>=0,"Puntos insuficientes");
        var t = h.training();
        for (String a : t.attributes)
            check(ATTRIBUTES.contains(a) && t.rank(a)<=3,"Atributo incorrecto o al máximo");
        check(t.mastery.isEmpty() || (h.level()>=7 && ATTRIBUTES.contains(t.mastery) && t.rank(t.mastery)==3),
                "La maestría requiere nivel 7 y tres rangos de ese atributo");
        check(new HashSet<>(t.roles).size()<=2,"Solo puedes combinar dos arquetipos");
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
        for (String key : h.training().roles) {
            var b = branches.get(key);
            check(b!=null && b.role.equals(h.profile().role()),"Arquetipo de otra clase");
        }
    }
    private static List<String> append(List<String> source, String key) {
        var copy = new ArrayList<>(source);
        copy.add(key);
        return copy;
    }
    Hero spend(Hero h, String group, String key) {
        var t = h.training();
        Hero next = switch (group) {
            case "rol" -> h.train(new Training(append(t.roles,key),t.attributes,t.ready,t.combatXp,t.mastery));
            case "atributo" -> h.train(new Training(t.roles,append(t.attributes,key),t.ready,t.combatXp,t.mastery));
            case "maestria" -> {
                check(t.mastery.isEmpty() && MASTERY.containsKey(key),"Solo puedes elegir una maestría");
                yield h.train(new Training(t.roles,t.attributes,t.ready,t.combatXp,key));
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
                .train(new Training(List.of(),List.of(),h.training().ready,h.training().combatXp,""));
        return h.bond()==null ? next : next.linked(h.bond().train(List.of()));
    }
    static boolean active(Hero h) {
        return h.learned() && h.equipped() && h.item().usable() && !h.bond().path().isEmpty();
    }
    record Cast(int strength, int duration, int cooldown, int radius, Set<String> effects, boolean linked) {}
    Cast plan(Hero h) {
        verify(h);
        var t = h.training();
        Set<String> effects = new LinkedHashSet<>();
        for (String key : new LinkedHashSet<>(t.roles))
            effects.addAll(branches.get(key).effects.subList(0,Collections.frequency(t.roles,key)));
        int depth = active(h) ? h.bond().path().size() : 0;
        if (depth>0) {
            var tree = tree(h.bond().species());
            var fork = tree.fork(h.bond().path().getFirst());
            effects.addAll(fork.subList(0,Math.min(depth,2)));
            if (depth==5) effects.add(tree.fork(h.bond().path().getFirst().equals("alba") ? "ocaso" : "alba").getFirst());
        }
        int power = 3+t.rank("potencia")+(depth>=3?1:0);
        int overlaps = t.roles.size()+Math.min(depth,2)+(depth==5?1:0)-effects.size();
        int ticks = 60+20*t.rank("espiritu")+(depth>=4?40:0)+20*overlaps;
        int cooldown = 180-15*t.rank("agilidad")-(depth==5?20:0);
        int radius=4+t.rank("temple");
        switch(t.mastery) {
            case "potencia" -> { power+=2; radius--; }
            case "temple" -> { radius+=2; power--; }
            case "agilidad" -> { cooldown-=40; ticks-=20; }
            case "espiritu" -> { ticks+=60; cooldown+=20; }
        }
        return new Cast(power,ticks,cooldown,radius,Collections.unmodifiableSet(effects),depth>0);
    }
}
