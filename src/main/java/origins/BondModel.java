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
                         List<String> stages, List<String> wild) {
        public boolean bindable() { return CLASSES.contains(role); }
        public boolean local(String realm) { return realms.contains("all") || realms.contains(realm); }
    }
    public record Profile(UUID character, String realm, String role, String affinity, String perfectFamily) {}
    public record Bond(UUID individual, String family, int basisPoints) {
        public Bond { Objects.requireNonNull(individual); Objects.requireNonNull(family); if (basisPoints < 0 || basisPoints > 10000) throw new IllegalArgumentException("invalid bond"); }
    }
    public record Gear(String family, boolean weapon, boolean armor) {}
    public record Skill(String family, int requiredBond, int cost, boolean weapon, boolean armor) {
        public Skill { if (requiredBond < 0 || requiredBond > 10000 || cost < 1 || cost > 9) throw new IllegalArgumentException("invalid skill"); }
    }
    private final Map<String, Family> catalog;
    public BondModel(List<Family> families) {
        Map<String, Family> map = new HashMap<>();
        for (Family f : families) {
            if (map.putIfAbsent(f.id(), f) != null) throw new IllegalArgumentException("duplicate family: " + f.id());
            if (!f.stages().containsAll(f.wild()) || f.types().isEmpty()) throw new IllegalArgumentException("invalid family: " + f.id());
        }
        catalog = Map.copyOf(map);
        for (String realm : REALMS) for (String role : CLASSES)
            if (candidates(realm, role).size() < 2) throw new IllegalArgumentException("insufficient local candidates: " + realm + "/" + role);
    }
    public static BondModel load(Path path) throws IOException {
        List<String> lines = Files.readAllLines(path);
        List<Family> result = new ArrayList<>();
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] c = line.split("\t", -1);
            if (c.length != 10) throw new IllegalArgumentException("invalid TSV row");
            result.add(new Family(c[0], c[1], List.of(c[2].split(",")), List.of(c[3].split(",")), List.of(c[4].split(",")), List.of(c[5].split(","))));
        }
        return new BondModel(result);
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
        return new Profile(id,realm,role,affinity,f.id());
    }
    public int cap(Profile p, String familyId) {
        Family f=catalog.get(familyId);
        if(f==null || !f.bindable()) return 0;
        if(f.id().equals(p.perfectFamily())) return 100;
        boolean role=f.role().equals(p.role()), type=f.types().contains(p.affinity());
        return role&&type?94:role||type?62:0;
    }
    public Bond start(Profile p, UUID individual, String family, int level, boolean riteComplete, Bond existing) {
        if(level<2 || level>10 || !riteComplete || existing!=null || cap(p,family)==0) throw new IllegalStateException("pact not allowed");
        return new Bond(individual,family,0);
    }
    public Bond advance(Profile p, Bond b, int award) {
        if(award<0 || award>10000 || cap(p,b.family())==0) throw new IllegalArgumentException("invalid award");
        return new Bond(b.individual(),b.family(),Math.min(cap(p,b.family())*100,b.basisPoints()+award));
    }
    public boolean canLearn(Profile p, Bond b, Skill s, int level, int spent) {
        return level>=1 && level<=10 && spent>=0 && spent<=level-1-s.cost() && b.family().equals(s.family()) && b.basisPoints()>=s.requiredBond() && cap(p,b.family())*100>=s.requiredBond();
    }
    public boolean canUse(Bond b, Skill s, Gear gear, boolean learned) {
        return learned && b.family().equals(s.family()) && gear.family().equals(s.family()) && b.basisPoints()>=s.requiredBond() && (!s.weapon()||gear.weapon()) && (!s.armor()||gear.armor());
    }
}
