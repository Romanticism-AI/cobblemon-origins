package origins.nativeproof;

import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.*;

final class GuardianMultiInstalledWorldTrustTest {
    static byte[] b(String s){return s.getBytes(StandardCharsets.UTF_8);}
    static String sha(byte[] x)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(x));}
    public static void main(String[] args)throws Exception{
        var root=Files.createTempDirectory("guardian-install-trust-fixture-").toRealPath();
        var other=Files.createTempDirectory("guardian-install-other-").toRealPath();
        try{
            byte[] key=new byte[32];var now=Instant.ofEpochSecond(120);
            for(var map:GuardianMultiArena.FullMap.values()){
                var scope=map.scope;
                String raw=String.join("\n",GuardianMultiInstalledWorldTrust.FORMAT,new UUID(0,90).toString(),"minecraft:overworld",
                    scope.mapGeometry(),scope.manifest(),map.regionInventory,sha(b(root.toString())),
                    String.valueOf(Files.getAttribute(root,"unix:dev")),String.valueOf(Files.getAttribute(root,"unix:ino")),
                    "100","200","preflight-byte-exact-private-world");
                if(map==GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL){
                    if(GuardianMultiInstalledWorldTrust.verify(key,b(raw),GuardianMultiReviewReceipt.mac(key,b(raw)),scope,now).isPresent())throw new AssertionError("31db cannot use geometry-only v1 installation");
                    continue;
                }
                var receipt=GuardianMultiInstalledWorldTrust.verify(key,b(raw),GuardianMultiReviewReceipt.mac(key,b(raw)),scope,now).orElseThrow();
                if(!GuardianMultiInstalledWorldTrust.rootMatches(root,receipt)||GuardianMultiInstalledWorldTrust.rootMatches(other,receipt))
                    throw new AssertionError("exact root identity");
                for(var wrong:GuardianMultiArena.FullMap.values())if(wrong!=map
                    &&GuardianMultiInstalledWorldTrust.verify(key,b(raw),GuardianMultiReviewReceipt.mac(key,b(raw)),wrong.scope,now).isPresent())
                    throw new AssertionError("crossed full installation scope");
                for(String invalid:List.of(raw.replace(map.regionInventory,"0".repeat(64)),raw.replace("preflight-byte-exact-private-world","unverified"),
                        raw.replace("\n100\n200\n","\n121\n200\n"),raw+"\n"))
                    if(GuardianMultiInstalledWorldTrust.verify(key,b(invalid),GuardianMultiReviewReceipt.mac(key,b(invalid)),scope,now).isPresent())
                        throw new AssertionError("invalid signed prelaunch source");
                if(GuardianMultiInstalledWorldTrust.verify(key,b(raw),GuardianMultiReviewReceipt.mac(key,b(raw)),scope,Instant.ofEpochSecond(200)).isPresent()
                    ||GuardianMultiInstalledWorldTrust.verify(key,b(raw),"0".repeat(64),scope,now).isPresent())
                    throw new AssertionError("expired/tampered installation claim");
            }
            System.out.println("PASS: four synthetic signed full installation provenance/root identity/refusal cases, no real installed world");
        }finally{Files.delete(other);Files.delete(root);}
    }
}
