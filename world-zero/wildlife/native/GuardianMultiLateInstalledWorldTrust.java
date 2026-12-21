package origins.nativeproof;

import com.google.gson.*;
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

/** Exact separate 31db world + stage-specific physical packset trust.
 * No installer, signer, enabled datapack, native access or server start. */
final class GuardianMultiLateInstalledWorldTrust implements GuardianMultiApprovalProvider.WorldTrust {
    static final String FORMAT="ORIGINS-GUARDIAN-LATE-STAGE-INSTALLED-WORLD-1";
    static final GuardianMultiArena.FullMap MAP=GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL;
    enum Stage {
        COMMERCIAL31("31","94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260",
            "26edf36ef479fcb516d81ae44f7254cb4aa05ce7cddc681fe93b3952ba4b2b9c","a908407577e33a5f82cc916bd3ff15a01f88704a08abf4dfdf5583a2e0d08eed",
            "37f1216218834065caac7540c9370413df6ddbf91f6acbd0a1d9d487591016f3",31),
        WORKSHOP32("32","e2b46f3b9dc5d2e8dbeb7d29fe436f98dabca6c8b23387e917730ae298469913",
            "7fcafc0a9dcf674bb65f8423778afc3bd721287241658e31006b860596d5a985","33d4e6d11b9516c619e3d8d212241f410874b22d75ededfeb90b75e0b9a9754d",
            "b339064d260ac8c82e20cc78676d0cd14c1e145114230ab2429959208abaa6d3",32);
        final String code,archive,packset,levelDat,manifest;
        final int count;
        Stage(String c,String a,String p,String l,String m,int n){code=c;archive=a;packset=p;levelDat=l;manifest=m;count=n;}
        static Stage fromCode(String code){for(var s:values())if(s.code.equals(code))return s;return null;}
    }
    record Installation(UUID deployment,Stage stage,String rootPath,String device,String inode,Instant checked,Instant expires){}
    private final class_3218 world;
    private final Path root;
    private final Installation installed;
    private final Map<String,String> packs;
    private final byte[] key,raw;
    private final String mac,pin;
    private final Field connection;
    private GuardianMultiLateInstalledWorldTrust(class_3218 w,Path root,Installation i,Map<String,String> packs,byte[] key,byte[] raw,String mac,String pin,Field f){
        this.world=w;this.root=root;installed=i;this.packs=Map.copyOf(packs);this.key=key.clone();this.raw=raw.clone();this.mac=mac;this.pin=pin;connection=f;
    }
    private static String sha(byte[] b)throws NoSuchAlgorithmException{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    private static String sha(Path p)throws IOException,NoSuchAlgorithmException{
        var h=MessageDigest.getInstance("SHA-256");try(var in=new DigestInputStream(Files.newInputStream(p),h)){in.transferTo(java.io.OutputStream.nullOutputStream());}
        return HexFormat.of().formatHex(h.digest());
    }
    static Optional<Installation> verify(byte[] key,byte[] raw,String mac,Stage exact,Instant now){
        try{
            if(key==null||key.length<32||raw==null||raw.length>4096||mac==null||!mac.matches("[a-f0-9]{64}")||exact==null||now==null||
                !MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return Optional.empty();
            var s=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            if(s.length!=17||!s[0].equals(FORMAT)||!s[2].equals("minecraft:overworld")||
                !s[3].equals(MAP.scope.mapGeometry())||!s[4].equals(MAP.scope.manifest())||!s[5].equals(MAP.regionInventory)||
                !s[6].equals(exact.code)||!s[7].equals(exact.archive)||!s[8].equals(exact.packset)||!s[9].equals(exact.levelDat)||
                !s[10].equals(exact.manifest)||!s[11].matches("[a-f0-9]{64}")||!s[12].matches("0|[1-9][0-9]{0,18}")||
                !s[13].matches("[1-9][0-9]{0,18}")||!s[14].matches("[1-9][0-9]{0,10}")||!s[15].matches("[1-9][0-9]{0,10}")||
                !s[16].equals("preflight-exact-stage-packset-no-inherited-approval"))return Optional.empty();
            var id=UUID.fromString(s[1]);if(!id.toString().equals(s[1])||id.equals(new UUID(0,0)))return Optional.empty();
            var check=Instant.ofEpochSecond(Long.parseLong(s[14]));var expiry=Instant.ofEpochSecond(Long.parseLong(s[15]));
            if(check.isAfter(now)||!expiry.isAfter(now)||expiry.getEpochSecond()-check.getEpochSecond()>604800)return Optional.empty();
            return Optional.of(new Installation(id,exact,s[11],s[12],s[13],check,expiry));
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    static Map<String,String> manifest(Stage stage,byte[] raw)throws IOException,NoSuchAlgorithmException{
        if(stage==null||raw==null||raw.length>65536||!sha(raw).equals(stage.manifest))throw new IOException("wrong exact stage preflight manifest");
        var p=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();
        if(!p.get("schema").getAsString().equals("origins/guardian-31db-stage-packset-preflight/1")||!p.get("stage").getAsString().equals(stage.code)||
           !p.get("stageArchiveSha256").getAsString().equals(stage.archive)||!p.get("packsetSha256").getAsString().equals(stage.packset)||
           !p.get("levelDatSha256").getAsString().equals(stage.levelDat)||!p.get("mapGeometrySha256").getAsString().equals(MAP.scope.mapGeometry())||
           !p.get("arenaManifestSha256").getAsString().equals(MAP.scope.manifest())||!p.get("regionInventorySha256").getAsString().equals(MAP.regionInventory)||
           p.get("activation").getAsBoolean()||p.get("signed").getAsBoolean()||p.get("operatorAuthority").getAsBoolean())
            throw new IOException("nonexact separate stage manifest");
        Map<String,String> result=new TreeMap<>();
        for(var e:p.getAsJsonObject("packs").entrySet()){
            if(!e.getKey().matches("[A-Za-z0-9_.-]+\\.zip")||!e.getValue().getAsString().matches("[a-f0-9]{64}"))
                throw new IOException("unsafe exact pack name or digest");
            result.put(e.getKey(),e.getValue().getAsString());
        }
        if(result.size()!=stage.count||!sha(new Gson().toJson(result).getBytes(StandardCharsets.US_ASCII)).equals(stage.packset))
            throw new IOException("stage packset digest mismatch");
        return Map.copyOf(result);
    }
    static boolean packsetMatches(Path root,Map<String,String> expected)throws IOException,NoSuchAlgorithmException{
        if(root==null||expected==null||!root.equals(root.toRealPath()))return false;
        Path dir=root.resolve("datapacks");if(!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS)||!dir.equals(dir.toRealPath()))return false;
        try(var list=Files.list(dir)){
            if(!list.map(p->p.getFileName().toString()).collect(java.util.stream.Collectors.toSet()).equals(expected.keySet()))return false;
        }
        for(var e:expected.entrySet()){
            Path p=dir.resolve(e.getKey());
            if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!p.equals(p.toRealPath())||!sha(p).equals(e.getValue()))return false;
        }
        return true;
    }
    private static Path root(class_3218 world)throws IOException{
        var p=world.method_8503().method_27050(class_5218.field_24188).toAbsolutePath().normalize();
        if(!p.equals(p.toRealPath())||!Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS))throw new IOException("canonical native root required");
        return p;
    }
    static boolean rootMatches(Path p,Installation i)throws IOException,NoSuchAlgorithmException{
        return p.equals(p.toRealPath())&&sha(p.toString().getBytes(StandardCharsets.UTF_8)).equals(i.rootPath())&&
            String.valueOf(Files.getAttribute(p,"unix:dev",LinkOption.NOFOLLOW_LINKS)).equals(i.device())&&
            String.valueOf(Files.getAttribute(p,"unix:ino",LinkOption.NOFOLLOW_LINKS)).equals(i.inode());
    }
    private static boolean online(class_3218 w){
        var s=w.method_8503();
        return s instanceof class_3176&&s.method_18854()&&s.method_3860()&&s.method_3828()&&!s.method_3724()&&
            s.method_30002()==w&&class_1937.field_25179.equals(w.method_27983());
    }
    static Optional<GuardianMultiLateInstalledWorldTrust> reviewedCandidateOnly(boolean explicit,class_3218 world,Stage exact,Path stageManifest,
            byte[] key,String independentPin,byte[] signed,String mac){
        try{
            if(!explicit||world==null||exact==null||key==null||independentPin==null||!sha(key).equals(independentPin)||
                !online(world)||!Files.isRegularFile(stageManifest,LinkOption.NOFOLLOW_LINKS)||Files.size(stageManifest)>65536)return Optional.empty();
            var i=verify(key,signed,mac,exact,Instant.now()).orElse(null);if(i==null)return Optional.empty();
            Path root=root(world);var packs=manifest(exact,Files.readAllBytes(stageManifest));
            if(!rootMatches(root,i)||!packsetMatches(root,packs))return Optional.empty();
            var f=class_8609.class.getDeclaredField("field_45013");
            if(!f.trySetAccessible())return Optional.empty();
            return Optional.of(new GuardianMultiLateInstalledWorldTrust(world,root,i,packs,key,signed,mac,independentPin,f));
        }catch(IOException|NoSuchAlgorithmException|ReflectiveOperationException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    Stage stage(){return installed.stage();}
    @Override public String installationKeyPin(){return pin;}
    @Override public boolean installed(class_3218 w,UUID deployment,GuardianMultiArena.Scope scope){
        try{return w==world&&installed.deployment().equals(deployment)&&MAP.scope.equals(scope)&&online(world)&&
            verify(key,raw,mac,stage(),Instant.now()).filter(installed::equals).isPresent()&&root.equals(root(world))&&
            rootMatches(root,installed)&&packsetMatches(root,packs);}
        catch(IOException|NoSuchAlgorithmException|RuntimeException|LinkageError denied){return false;}
    }
    @Override public boolean authenticated(class_3222 p,Object exactSession){
        try{
            if(p==null||exactSession==null||!installed(world,installed.deployment(),MAP.scope)||
                p.method_37908()!=world||!p.method_5805()||p.field_13987==null||p.field_13987.method_32311()!=p||
                world.method_8503().method_3760().method_14602(p.method_5667())!=p||p.method_7334()==null||
                !p.method_5667().equals(p.method_7334().getId())||p.method_7334().getName()==null||p.method_7334().getName().isBlank())return false;
            var c=(class_2535)connection.get(p.field_13987);
            return c!=null&&c==exactSession&&c.method_10758()&&!c.method_10756();
        }catch(IllegalAccessException|RuntimeException|LinkageError denied){return false;}
    }
}
