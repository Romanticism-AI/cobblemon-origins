package origins.partybond.root;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HashMap;
import java.util.HexFormat;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;

/** Private experimental decision only, independent of Pidgey or any active effect. */
final class RootBondPolicy {
    static final String MANIFEST_PIN="26e2753f32a31ae05ff8518213011003e3421b20d816711996bc3ed4769af6b8";
    enum PlayerClass { WARRIOR, ROGUE, HUNTER, MAGE, PRIEST;
        static PlayerClass forCanonicalScore(int score) { return score>=1 && score<=5?values()[score-1]:null; }
    }
    enum Reason { OFF, PRIVATE_SESSION_MISSING, STALE_OR_REPLACED, NATIVE_OWNERSHIP_UNVERIFIED,
                  NOT_REGISTERED_ROOT, NONSTANDARD_OR_EVOLVED, BASE_ELIGIBLE }
    /** All mappings in the exact Stage II input are unverified; no effect path is exported. */
    enum SkillDecision { NOT_ELIGIBLE, NO_VERIFIED_ACTIVE_MAPPING }
    record Entry(String family,String species,String designMotif) {}
    record Decision(Reason reason,String family,SkillDecision skills) {}
    record Read(Object server,Object world,Object player,Object session,Object party,Object pokemon,int tick,
                UUID account,UUID partyOwner,UUID pokemonOwner,UUID pokemonId,String species,
                boolean exactSpecies,boolean standard,boolean noPreEvolution,boolean ownershipState) {
        boolean same(Read r) {
            return r!=null && server!=null && world!=null && player!=null && session!=null && party!=null && pokemon!=null
                && server==r.server && world==r.world && player==r.player && session==r.session && party==r.party && pokemon==r.pokemon
                && tick==r.tick && Objects.equals(account,r.account) && Objects.equals(partyOwner,r.partyOwner)
                && Objects.equals(pokemonOwner,r.pokemonOwner) && Objects.equals(pokemonId,r.pokemonId)
                && Objects.equals(species,r.species) && exactSpecies==r.exactSpecies && standard==r.standard
                && noPreEvolution==r.noPreEvolution && ownershipState==r.ownershipState;
        }
        @Override public String toString() { return "[private native root observation]"; }
    }
    private final Map<String,Entry> catalog;
    private RootBondPolicy(Map<String,Entry> catalog) { this.catalog=Map.copyOf(catalog); }
    static RootBondPolicy readExact(Path manifest) throws IOException {
        if(manifest==null || !Files.isRegularFile(manifest,LinkOption.NOFOLLOW_LINKS))
            throw new IOException("unreviewed exact root manifest");
        byte[] bytes;
        try(var input=Files.newInputStream(manifest,LinkOption.NOFOLLOW_LINKS)) { bytes=input.readNBytes(65537); }
        try {
            if(bytes.length>65536 || !MANIFEST_PIN.equals(HexFormat.of().formatHex(
                        MessageDigest.getInstance("SHA-256").digest(bytes)))) throw new IOException("unreviewed exact root manifest");
        } catch(NoSuchAlgorithmException unavailable) { throw new IOException("SHA-256 unavailable"); }
        var available=new HashMap<String,Entry>();
        int expected=0;
        for(var line:new String(bytes,StandardCharsets.US_ASCII).lines().toList()) {
            var f=line.split("\t",-1);
            if(f.length!=3 || !f[0].equals(String.format(java.util.Locale.ROOT,"F%03d",++expected))
                || !f[1].matches("cobblemon:[a-z0-9]+") || !f[2].matches("Warrior|Rogue|Hunter|Mage|Priest|Guardian")
                || available.put(f[1],new Entry(f[0],f[1],f[2]))!=null)
                throw new IOException("invalid private root manifest");
        }
        if(expected!=90) throw new IOException("incomplete private root manifest");
        return new RootBondPolicy(available);
    }
    Map<String,Entry> entries() { return catalog; }
    Decision assess(PlayerClass playerClass,int expectedTick,UUID expectedPokemon,Read before,Read after) {
        // playerClass is intentionally not an eligibility predicate. Reserved Guardian is never a PlayerClass.
        if(before==null || before.session==null) return denied(Reason.PRIVATE_SESSION_MISSING);
        if(expectedTick<0 || before.tick!=expectedTick || !before.same(after)) return denied(Reason.STALE_OR_REPLACED);
        if(expectedPokemon==null || expectedPokemon.equals(new UUID(0,0)) || !expectedPokemon.equals(before.pokemonId)
                || before.account==null || before.account.equals(new UUID(0,0)) || !before.account.equals(before.partyOwner)
                || !before.account.equals(before.pokemonOwner) || !before.ownershipState)
            return denied(Reason.NATIVE_OWNERSHIP_UNVERIFIED);
        if(!before.standard || !before.noPreEvolution) return denied(Reason.NONSTANDARD_OR_EVOLVED);
        var registered=before.species==null?null:catalog.get(before.species);
        if(registered==null || !before.exactSpecies) return denied(Reason.NOT_REGISTERED_ROOT);
        return new Decision(Reason.BASE_ELIGIBLE,registered.family,SkillDecision.NO_VERIFIED_ACTIVE_MAPPING);
    }
    static Decision denied(Reason reason) { return new Decision(reason,null,SkillDecision.NOT_ELIGIBLE); }
    static String digest(Path path) throws IOException {
        try(var input=Files.newInputStream(path,LinkOption.NOFOLLOW_LINKS)) {
            var digest=MessageDigest.getInstance("SHA-256");
            var bytes=new byte[65536];
            for(int n;(n=input.read(bytes))!=-1;) digest.update(bytes,0,n);
            return HexFormat.of().formatHex(digest.digest());
        } catch(NoSuchAlgorithmException unavailable) { throw new IOException("SHA-256 unavailable"); }
    }
}
