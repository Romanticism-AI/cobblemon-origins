package origins;
import java.nio.file.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.ByteBuffer;

/** Pure domain model; no Minecraft or Cobblemon integration. */
public final class BondModel {
    public static final Set<String> CLASSES = Set.of("Warrior", "Rogue", "Hunter", "Mage", "Priest");
    public static final Set<String> REALMS = Set.of("articuno", "zapdos", "moltres");
    public record Family(String id, String role, List<String> types, List<String> realms,
                         List<String> stages, List<String> wild, String material, String signature) {
        public Family {
            types = List.copyOf(types);
            realms = List.copyOf(realms);
            stages = List.copyOf(stages);
            wild = List.copyOf(wild);
            for (var values : List.of(types, realms, stages, wild))
                if (values.isEmpty() || values.stream().anyMatch(String::isBlank)
                        || Set.copyOf(values).size() != values.size())
                    throw new IllegalArgumentException("invalid list in " + id);
            if (!id.matches("[a-z0-9_]+") || !stages.getFirst().equalsIgnoreCase(id)
                    || !(role.equals("-") || CLASSES.contains(role))
                    || !(realms.equals(List.of("all")) || REALMS.containsAll(realms))
                    || role.equals("-") != signature.equals("-") || signature.isBlank() || material.isBlank())
                throw new IllegalArgumentException("invalid family: " + id);
        }
        public boolean bindable() { return CLASSES.contains(role); }
        public boolean local(String realm) { return realms.contains("all") || realms.contains(realm); }
    }
    public record Profile(UUID character, String realm, String role, String affinity, String perfectFamily, String perfectSpecies) {}
    public record Bond(UUID individual, String family, String species, int basisPoints, List<String> path) {
        public Bond {
            Objects.requireNonNull(individual);
            Objects.requireNonNull(family);
            Objects.requireNonNull(species);
            path = List.copyOf(path);
            if (basisPoints < 0 || basisPoints > 10000) throw new IllegalArgumentException("invalid bond");
        }
        Bond train(List<String> nodes) { return new Bond(individual,family,species,basisPoints,nodes); }
    }
    public record Gear(String family, boolean weapon, boolean armor) {}
    public record Skill(String family, int requiredBond, int cost, boolean weapon, boolean armor) {
        public Skill { if (requiredBond < 0 || requiredBond > 10000 || cost < 1 || cost > 9) throw new IllegalArgumentException("invalid skill"); }
    }
    private final Map<String, Family> catalog;
    private final Map<String, Family> bySpecies;
    public BondModel(List<Family> families) {
        Map<String, Family> map = new HashMap<>();
        var species = new HashMap<String,Family>();
        for (Family f : families) {
            for (String stage : f.stages()) if (species.put(stage.toLowerCase(Locale.ROOT),f)!=null)
                throw new IllegalArgumentException("ambiguous species: " + stage);
            if (map.putIfAbsent(f.id(), f) != null) throw new IllegalArgumentException("duplicate family: " + f.id());
            if (!f.stages().containsAll(f.wild()) || f.types().isEmpty()) throw new IllegalArgumentException("invalid family: " + f.id());
        }
        catalog = Map.copyOf(map);
        bySpecies = Map.copyOf(species);
        for (String realm : REALMS) for (String role : CLASSES)
            if (candidates(realm, role).size() < 2) throw new IllegalArgumentException("insufficient local candidates: " + realm + "/" + role);
    }
    public static BondModel load(Path path) throws IOException {
        return parse(Files.readAllLines(path));
    }
    static BondModel parse(List<String> lines) {
        List<Family> result = new ArrayList<>();
        for (String[] c : Tables.rows(lines, "id class types realms stages wild habitat behavior material signature"))
            result.add(new Family(c[0], c[1], List.of(c[2].split(",", -1)), List.of(c[3].split(",", -1)),
                    List.of(c[4].split(",", -1)), List.of(c[5].split(",", -1)), c[8], c[9]));
        return new BondModel(result);
    }
    public Family family(String id) {
        var value = catalog.get(id);
        if (value == null) throw new IllegalArgumentException("Familia desconocida");
        return value;
    }
    public Family encounter(String realm, String species) {
        if (!REALMS.contains(realm)) throw new IllegalArgumentException("Reino desconocido");
        Family f = bySpecies.get(species.toLowerCase(Locale.ROOT));
        if (f==null || !f.local(realm) || f.wild().stream().noneMatch(species::equalsIgnoreCase))
            throw new IllegalArgumentException("Especie no autorizada en este reino");
        return f;
    }
    public String canonical(String species) {
        Family f = bySpecies.get(species.toLowerCase(Locale.ROOT));
        if (f==null) throw new IllegalArgumentException("Especie desconocida");
        return f.stages().stream().filter(species::equalsIgnoreCase).findFirst().orElseThrow();
    }
    public Collection<Family> families() { return catalog.values(); }
    public List<Family> candidates(String realm, String role) {
        return catalog.values().stream().filter(f -> f.bindable() && f.local(realm) && f.role().equals(role)).sorted(Comparator.comparing(Family::id)).toList();
    }
    private static long draw(byte[] secret, UUID id, String domain, int counter) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret, "HmacSHA256"));
            return ByteBuffer.wrap(mac.doFinal(("origins-v1|" + id + "|" + domain + "|" + counter).getBytes(StandardCharsets.UTF_8))).getLong() & Long.MAX_VALUE;
        } catch (Exception e) { throw new IllegalStateException(e); }
    }
    private static int choose(byte[] secret, UUID id, String domain, int size) {
        if (size < 1) throw new IllegalArgumentException("empty choice");
        long limit = Long.MAX_VALUE - Long.MAX_VALUE % size;
        for (int i=0;;i++) { long n=draw(secret,id,domain,i); if(n<limit) return (int)(n%size); }
    }
    public Profile assign(UUID id, String realm, String role, byte[] secret) {
        if (!REALMS.contains(realm) || !CLASSES.contains(role) || secret.length < 32) throw new IllegalArgumentException("invalid assignment");
        List<Family> available = candidates(realm, role);
        Family f = available.get(choose(secret,id,"family",available.size()));
        String affinity = f.types().get(choose(secret,id,"affinity",f.types().size()));
        String species = f.stages().get(choose(secret,id,"species:"+f.id(),f.stages().size()));
        return new Profile(id,realm,role,affinity,f.id(),species);
    }
    // Saved assignments remain valid across expansions. Never redraw from the current roster.
    public void validate(Profile p) {
        var f = family(p.perfectFamily());
        if (!REALMS.contains(p.realm()) || !f.bindable() || !f.local(p.realm()) || !f.role().equals(p.role())
                || !f.types().contains(p.affinity()) || !f.stages().contains(p.perfectSpecies()))
            throw new IllegalArgumentException("Perfil incompatible con el catálogo");
    }
    public int cap(Profile p, String species) {
        Family f = bySpecies.get(species.toLowerCase(Locale.ROOT));
        if (f==null || !f.bindable()) return 0;
        if (species.equalsIgnoreCase(p.perfectSpecies())) return 100;
        boolean role=f.role().equals(p.role()), type=f.types().contains(p.affinity());
        if (role && type) return 94;
        if (!role && !type) return 0;
        // A partial match can resonate differently for siblings and for two players of the same class.
        String key="origins:resonance:1|"+p.character()+"|"+species.toLowerCase(Locale.ROOT);
        long roll=UUID.nameUUIDFromBytes(key.getBytes(StandardCharsets.UTF_8)).getLeastSignificantBits();
        return (roll & 3L)==0 ? 94 : 62;
    }
    public Bond start(Profile p, UUID individual, String species, int level, boolean riteComplete, Bond existing) {
        if(level<2 || level>10 || !riteComplete || existing!=null || cap(p,species)==0)
            throw new IllegalStateException("Pacto no permitido");
        return new Bond(individual,bySpecies.get(species.toLowerCase(Locale.ROOT)).id(),canonical(species),0,List.of());
    }
    public boolean valid(Profile p, Bond b) {
        int limit=cap(p,b.species());
        return limit>0 && b.basisPoints()<=limit*100 && family(b.family()).stages().contains(b.species());
    }
    public Bond advance(Profile p, Bond b, int award) {
        if(award<0 || award>10000 || !valid(p,b)) throw new IllegalArgumentException("invalid award");
        return new Bond(b.individual(),b.family(),b.species(),
                Math.min(cap(p,b.species())*100,b.basisPoints()+award),b.path());
    }
    public boolean canLearn(Profile p, Bond b, Skill s, int level, int spent) {
        return valid(p,b) && level>=2 && level<=10 && spent>=0 && spent<=level-1-s.cost()
                && b.family().equals(s.family()) && b.basisPoints()>=s.requiredBond();
    }
    public boolean canUse(Bond b, Skill s, Gear gear, boolean learned) {
        return learned && catalog.containsKey(b.family()) && family(b.family()).bindable() && (gear.weapon() || gear.armor()) && b.family().equals(s.family()) && gear.family().equals(s.family()) && b.basisPoints()>=s.requiredBond() && (!s.weapon()||gear.weapon()) && (!s.armor()||gear.armor());
    }
}
