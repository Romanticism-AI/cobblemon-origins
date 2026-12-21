package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.*;
import java.util.zip.ZipFile;

final class GuardianMultiLateInstalledWorldTrustTest {
    static int count;
    static void need(boolean q,String msg){count++;if(!q)throw new AssertionError(msg);}
    static byte[] b(String s){return s.getBytes(StandardCharsets.UTF_8);}
    static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    static Optional<GuardianMultiLateInstalledWorldTrust.Installation> verify(byte[] k,String s,GuardianMultiLateInstalledWorldTrust.Stage stage,Instant now){
        var raw=b(s);return GuardianMultiLateInstalledWorldTrust.verify(k,raw,GuardianMultiReviewReceipt.mac(k,raw),stage,now);
    }
    public static void main(String[] args)throws Exception{
        byte[] key=new byte[32];Arrays.fill(key,(byte)17);var now=Instant.ofEpochSecond(120);
        var scope=GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope;
        Map<GuardianMultiLateInstalledWorldTrust.Stage,Map<String,String>> manifests=new EnumMap<>(GuardianMultiLateInstalledWorldTrust.Stage.class);
        var stages=GuardianMultiLateInstalledWorldTrust.Stage.values();
        for(int j=0;j<stages.length;j++){
            var stage=stages[j];var other=stages[1-j];
            var packs=GuardianMultiLateInstalledWorldTrust.manifest(stage,Files.readAllBytes(Path.of(args[j])));
            manifests.put(stage,packs);need(packs.size()==stage.count,"exact stage count");
            try{GuardianMultiLateInstalledWorldTrust.manifest(other,Files.readAllBytes(Path.of(args[j])));throw new AssertionError("other manifest accepted");}
            catch(java.io.IOException expected){count++;}
            Path root=Files.createTempDirectory("guardian-late-stage-trust-fixture-").toRealPath();
            try{
                String s=String.join("\n",GuardianMultiLateInstalledWorldTrust.FORMAT,new UUID(0,90).toString(),"minecraft:overworld",
                    scope.mapGeometry(),scope.manifest(),GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.regionInventory,stage.code,stage.archive,stage.packset,stage.levelDat,stage.manifest,
                    sha(b(root.toString())),String.valueOf(Files.getAttribute(root,"unix:dev")),String.valueOf(Files.getAttribute(root,"unix:ino")),
                    "100","200","preflight-exact-stage-packset-no-inherited-approval");
                var receipt=verify(key,s,stage,now).orElseThrow();need(GuardianMultiLateInstalledWorldTrust.rootMatches(root,receipt),"exact root identity");
                need(verify(key,s,other,now).isEmpty(),"same map alternate stage refused");
                for(String bad:List.of(s.replace(stage.archive,other.archive),s.replace(stage.packset,other.packset),s.replace(stage.levelDat,other.levelDat),
                    s.replace(stage.manifest,other.manifest),s.replace("\n100\n200\n","\n121\n200\n"),s+"\n"))
                    need(verify(key,bad,stage,now).isEmpty(),"exact stage signature fields refused");
                need(verify(key,s,stage,Instant.ofEpochSecond(200)).isEmpty(),"stale stage proof");
                if(args.length==4){
                    Path dir=root.resolve("datapacks");Files.createDirectory(dir);
                    try(var z=new ZipFile(Path.of(args[j+2]).toFile())){
                        String prefix=stage==stages[0]?"ORIGINS-Staged-Late-Commercial-OFF/datapacks/":"ORIGINS-Staged-Late-Workshop-OFF/datapacks/";
                        for(String name:packs.keySet()){
                            var e=z.getEntry(prefix+name);try(var in=z.getInputStream(e)){Files.copy(in,dir.resolve(name));}
                        }
                    }
                    need(GuardianMultiLateInstalledWorldTrust.packsetMatches(root,packs),"actual extracted exact physical packset");
                    var extra=dir.resolve("alien.zip");Files.write(extra,new byte[]{1});
                    need(!GuardianMultiLateInstalledWorldTrust.packsetMatches(root,packs),"extra pack refused");Files.delete(extra);
                    var first=dir.resolve(packs.keySet().iterator().next());byte[] old=Files.readAllBytes(first);Files.write(first,new byte[]{2});
                    need(!GuardianMultiLateInstalledWorldTrust.packsetMatches(root,packs),"changed byte refused");Files.write(first,old);
                    try(var files=Files.list(dir)){for(var f:files.toList())Files.delete(f);}Files.delete(dir);
                }
            }finally{Files.delete(root);}
        }
        need(!manifests.get(stages[0]).equals(manifests.get(stages[1])),"distinct physical packs on same world");
        System.out.println("Separate 31db Stage31/32 signed packset trust "+count+" exact/refusal/extraction cases PASS; no native world or authority");
    }
}
