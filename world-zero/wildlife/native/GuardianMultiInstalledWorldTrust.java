package origins.nativeproof;

import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.time.Instant;
import java.util.*;
import net.minecraft.class_1937;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_5218;
import net.minecraft.class_8609;

/** Dormant installed-world provenance + actual dedicated online-mode channel
 * verifier. No real installation receipt/key or client session was created. */
final class GuardianMultiInstalledWorldTrust implements GuardianMultiApprovalProvider.WorldTrust {
    static final String FORMAT="ORIGINS-GUARDIAN-INSTALLED-WORLD-1";
    record Installation(UUID deployment,GuardianMultiArena.Scope scope,String regionInventory,String rootPath,
                        String device,String inode,Instant checked,Instant expires) {}
    private final class_3218 world;
    private final Path root;
    private final Installation installation;
    private final byte[] key,raw;
    private final String mac,pin;
    private final Field connection;
    private GuardianMultiInstalledWorldTrust(class_3218 world,Path root,Installation installation,byte[] key,byte[] raw,
                                             String mac,String pin,Field connection){
        this.world=world;this.root=root;this.installation=installation;this.key=key.clone();this.raw=raw.clone();
        this.mac=mac;this.pin=pin;this.connection=connection;
    }
    static Optional<Installation> verify(byte[] key,byte[] raw,String mac,GuardianMultiArena.Scope scope,Instant now){
        try{
            if(key==null||key.length<32||raw==null||raw.length>4096||mac==null||!mac.matches("[a-f0-9]{64}")
                ||scope==null||now==null||!MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),
                    GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return Optional.empty();
            var full=Arrays.stream(GuardianMultiArena.FullMap.values()).filter(v->v.scope.equals(scope)).findFirst().orElse(null);
            if(full==null||full==GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL)return Optional.empty(); // room-only cannot assert complete installed-world provenance
            var f=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            if(f.length!=12||!f[0].equals(FORMAT)||!f[2].equals("minecraft:overworld")||!f[3].equals(scope.mapGeometry())
                ||!f[4].equals(scope.manifest())||!f[5].equals(full.regionInventory)||!f[6].matches("[a-f0-9]{64}")
                ||!f[7].matches("0|[1-9][0-9]{0,18}")||!f[8].matches("[1-9][0-9]{0,18}")
                ||!f[9].matches("[1-9][0-9]{0,10}")||!f[10].matches("[1-9][0-9]{0,10}")
                ||!f[11].equals("preflight-byte-exact-private-world"))return Optional.empty();
            var id=UUID.fromString(f[1]);if(!id.toString().equals(f[1])||id.equals(new UUID(0,0)))return Optional.empty();
            var checked=Instant.ofEpochSecond(Long.parseLong(f[9]));var expires=Instant.ofEpochSecond(Long.parseLong(f[10]));
            if(checked.isAfter(now)||!expires.isAfter(now)||expires.getEpochSecond()-checked.getEpochSecond()>604800)return Optional.empty();
            return Optional.of(new Installation(id,scope,f[5],f[6],f[7],f[8],checked,expires));
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    private static String sha(byte[] raw)throws NoSuchAlgorithmException{
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));
    }
    private static Path root(class_3218 world)throws IOException{
        var p=world.method_8503().method_27050(class_5218.field_24188).toAbsolutePath().normalize();
        var real=p.toRealPath();
        if(!p.equals(real)||!Files.isDirectory(real,LinkOption.NOFOLLOW_LINKS))throw new IOException("canonical server world root required");
        return real;
    }
    static boolean rootMatches(Path p,Installation i)throws IOException,NoSuchAlgorithmException{
        return p.equals(p.toRealPath())&&sha(p.toString().getBytes(StandardCharsets.UTF_8)).equals(i.rootPath())
            &&String.valueOf(Files.getAttribute(p,"unix:dev",LinkOption.NOFOLLOW_LINKS)).equals(i.device())
            &&String.valueOf(Files.getAttribute(p,"unix:ino",LinkOption.NOFOLLOW_LINKS)).equals(i.inode());
    }
    private static boolean onlineDedicated(class_3218 w){
        var s=w.method_8503();
        // Exact pinned DedicatedServer loads online-mode property into
        // MinecraftServer.method_3864; method_3828 reads that same field.
        return s instanceof class_3176&&s.method_18854()&&s.method_3860()&&s.method_3828()&&!s.method_3724()
            &&s.method_30002()==w&&class_1937.field_25179.equals(w.method_27983());
    }
    static Optional<GuardianMultiInstalledWorldTrust> reviewedCandidateOnly(boolean explicit,class_3218 world,
        GuardianMultiArena arena,byte[] key,String independentPin,byte[] signedReceipt,String mac){
        if(!explicit||world==null||arena==null||key==null||independentPin==null)return Optional.empty();
        try{
            if(!onlineDedicated(world)||!sha(key).equals(independentPin))return Optional.empty();
            var i=verify(key,signedReceipt,mac,arena.scope(),Instant.now()).orElse(null);
            if(i==null)return Optional.empty();
            Path root=root(world);if(!rootMatches(root,i))return Optional.empty();
            Field field=class_8609.class.getDeclaredField("field_45013");
            if(!field.trySetAccessible())return Optional.empty();
            return Optional.of(new GuardianMultiInstalledWorldTrust(world,root,i,key,signedReceipt,mac,independentPin,field));
        }catch(IOException|NoSuchAlgorithmException|ReflectiveOperationException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    @Override public String installationKeyPin(){return pin;}
    @Override public boolean installed(class_3218 exact,UUID deployment,GuardianMultiArena.Scope scope){
        try{return exact==world&&installation.deployment().equals(deployment)&&installation.scope().equals(scope)
            &&onlineDedicated(world)&&verify(key,raw,mac,scope,Instant.now()).filter(installation::equals).isPresent()
            &&root.equals(root(world))&&rootMatches(root,installation);}
        catch(IOException|NoSuchAlgorithmException|RuntimeException|LinkageError denied){return false;}
    }
    @Override public boolean authenticated(class_3222 player,Object exactSession){
        try{
            if(player==null||exactSession==null||!installed(world,installation.deployment(),installation.scope())
                ||player.method_37908()!=world||!player.method_5805()||player.field_13987==null||player.field_13987.method_32311()!=player
                ||world.method_8503().method_3760().method_14602(player.method_5667())!=player
                ||player.method_7334()==null||!player.method_5667().equals(player.method_7334().getId())
                ||player.method_7334().getName()==null||player.method_7334().getName().isBlank())return false;
            var c=(class_2535)connection.get(player.field_13987);
            return c!=null&&c==exactSession&&c.method_10758()&&!c.method_10756();
        }catch(IllegalAccessException|RuntimeException|LinkageError denied){return false;}
    }
}
