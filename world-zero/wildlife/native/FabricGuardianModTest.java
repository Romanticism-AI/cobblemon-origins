package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.time.Instant;
import java.util.*;

final class FabricGuardianModTest {
    static void require(boolean b){if(!b)throw new AssertionError();}
    static void rejects(Properties p,Instant now,String k,String v) {
        var q=new Properties(); q.putAll(p);q.setProperty(k,v);
        try { FabricGuardianMod.Config.parse(q,now);throw new AssertionError(k); }
        catch (IllegalArgumentException expected) { }
    }
    public static void main(String[] args) throws Exception {
        final var now=Instant.ofEpochSecond(1000);
        final var p=new Properties();
        String run="d".repeat(32);
        String a=new UUID(0,1).toString(),b=new UUID(0,2).toString();
        for (var kv:Map.ofEntries(
             Map.entry("format","origins-guardian-private-v1"),Map.entry("world","minecraft:overworld"),
             Map.entry("run",run),Map.entry("firstPlayer",a),Map.entry("secondPlayer",b),
             Map.entry("entity",new UUID(0,3).toString()),Map.entry("pokemon",new UUID(0,4).toString()),
             Map.entry("expiresAt","1100"),Map.entry("ticket","10"),Map.entry("group","10"),
             Map.entry("realm","1"),Map.entry("site","1"),Map.entry("minimumLevel","3"),
             Map.entry("minX","-20"),Map.entry("minY","70"),Map.entry("minZ","-30"),
             Map.entry("maxX","-10"),Map.entry("maxY","80"),Map.entry("maxZ","-20")).entrySet()) p.setProperty(kv.getKey(),kv.getValue());
        var cfg=FabricGuardianMod.Config.parse(p,now);
        require(cfg.contains(-20,70,-30)); require(!cfg.contains(-10,75,-25));
        require(!cfg.contains(Double.NaN,75,-25));require(cfg.role(UUID.fromString(a))==1);
        require(cfg.role(UUID.fromString(b))==2); require(cfg.role(new UUID(0,5))==0);
        rejects(p,now,"secondPlayer",a); rejects(p,now,"world","minecraft:the_nether");
        rejects(p,now,"expiresAt","1000"); rejects(p,now,"expiresAt","5000");
        rejects(p,now,"minX","-200"); rejects(p,now,"maxY","110"); rejects(p,now,"site","2");
        rejects(p,now,"ticket","0"); rejects(p,now,"entity","3"); rejects(p,now,"run","../"+run);
        var dir=Files.createTempDirectory("origins-fixture",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        try {
            var spool=new FabricGuardianMod.Spool(dir);
            var first=String.join("\n","ORIGINS-GUARDIAN-1",run,"minecraft:overworld","a","b","c","200","d","e").getBytes(StandardCharsets.US_ASCII);
            var later=first.clone();later[later.length-1]='f';
            require(spool.persistFresh(first,"a".repeat(64)));
            var path=dir.resolve(run+".receipt");
            require(Files.exists(path));
            var content=Files.readString(path);
            require(Files.getPosixFilePermissions(path).equals(PosixFilePermissions.fromString("rw-------")));
            require(!new FabricGuardianMod.Spool(dir).persistFresh(first,"a".repeat(64)));
            require(!spool.persistFresh(later,"b".repeat(64)));
            require(content.equals(Files.readString(path)));
            require(Files.list(dir).count()==1L);
            new FabricGuardianMod().onInitialize();  // Unarmed: no Fabric manager or Minecraft calls.
        } finally {
            try(var all=Files.list(dir)){for(var f:all.toList()) Files.delete(f);}
            Files.delete(dir);
        }
        System.out.println("Offline guardian config, fail-closed entrypoint and private spool assertions passed.");
    }
}
