package origins.nativeproof;

import java.io.IOException;
import java.lang.reflect.*;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermission;
import java.security.*;
import java.time.Instant;
import java.util.*;
import java.util.function.Consumer;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.loader.api.FabricLoader;

/** Single-encounter private sidecar. No-op unless explicitly armed by the server owner. */
public final class FabricGuardianMod implements ModInitializer {
    private static final String PIN = "77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978";
    private static final Set<PosixFilePermission> PRIVATE = Set.of(
        PosixFilePermission.OWNER_READ,PosixFilePermission.OWNER_WRITE);
    private AutoCloseable subscription;
    private static final System.Logger LOG = System.getLogger("ORIGINS guardian private");

    @Override public void onInitialize() {
        if (!"true".equals(System.getProperty("origins.native.guardian.private"))) return;
        var loader=FabricLoader.getInstance();
        if (!"intermediary".equals(loader.getMappingResolver().getCurrentRuntimeNamespace())) return;
        try {
            verifyPin(loader);
            var root=loader.getConfigDir().resolve("origins-guardian-private");
            var config=Config.read(root.resolve("binding.properties"),Instant.now());
            byte[] key = privateFile(root.resolve("receipt.key"),32);
            var spool = new Spool(root.resolve("inbox"));
            installEvent("SERVER_STARTED","ServerStarted",server -> {
                try {
                    var view = new View(server,config);
                    subscription=GuardianEvidence.openPrivate(ReceiptAuthority.privateRuntime(view,spool,key),
                        FabricGuardianMod.class.getClassLoader());
                } catch (ReflectiveOperationException|RuntimeException e) { fail(); }
            });
            installEvent("SERVER_STOPPING","ServerStopping",server -> {
                if (subscription!=null) try { subscription.close(); }
                catch (Exception e) { fail(); }
                finally { subscription=null; }
            });
        } catch (Exception|LinkageError error) { fail(); }
    }
    private static void fail() { LOG.log(System.Logger.Level.WARNING,"Guardian handoff disabled or receipt refused. No progress granted."); }
    private static void verifyPin(FabricLoader loader) throws Exception {
        final var mod=loader.getModContainer("cobblemon").orElseThrow();
        final var paths=mod.getOrigin().getPaths();
        if (paths.size()!=1 || !Files.isRegularFile(paths.getFirst()))
            throw new IOException("expected pinned Cobblemon JAR");
        try (var in=Files.newInputStream(paths.getFirst())) {
            var d=MessageDigest.getInstance("SHA-256");
            var buffer=new byte[65536];
            for (int n;(n=in.read(buffer))>0;) d.update(buffer,0,n);
            if (!PIN.equals(HexFormat.of().formatHex(d.digest()))) throw new IOException("unsupported Cobblemon JAR");
        }
    }
    static void installEvent(String field,String name,Consumer<Object> listener) throws ReflectiveOperationException {
        var c=Class.forName("net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents");
        var callback=Class.forName(c.getName()+"$"+name);
        var proxy=Proxy.newProxyInstance(callback.getClassLoader(),new Class<?>[]{callback},(self,method,args) -> {
            if (method.getDeclaringClass()==Object.class) return switch(method.getName()) {
                case "toString" -> "OriginsGuardianLifecycle";
                case "hashCode" -> System.identityHashCode(self);
                case "equals" -> self==args[0];
                default -> null;
            };
            if (args!=null && args.length==1) listener.accept(args[0]);
            return null;
        });
        Class.forName("net.fabricmc.fabric.api.event.Event").getMethod("register",Object.class)
            .invoke(c.getField(field).get(null),proxy);
    }
    private static byte[] privateFile(Path path,int max) throws IOException {
        if (!Files.isRegularFile(path, LinkOption.NOFOLLOW_LINKS)
            || !PRIVATE.equals(Files.getPosixFilePermissions(path,LinkOption.NOFOLLOW_LINKS))
            || Files.size(path)>max) throw new IOException("private file constraints");
        byte[] b=Files.readAllBytes(path);
        if (b.length==0 || b.length>max) throw new IOException("invalid private file");
        return b;
    }

    record Config(GuardianEvidence.Binding binding, int ticket, int group, int realm, int site,
                  int minimumLevel, UUID first, UUID second, int x, int y, int z, int x2, int y2, int z2) {
        static Config read(Path path,Instant now) throws IOException {
            var p=new Properties();
            p.load(new java.io.ByteArrayInputStream(privateFile(path,4096)));
            return parse(p,now);
        }
        static Config parse(Properties p,Instant now) {
            if (!"origins-guardian-private-v1".equals(p.getProperty("format"))) throw new IllegalArgumentException();
            String run=p.getProperty("run"), world=p.getProperty("world");
            if (run==null || !run.matches("[0-9a-f]{32}") || !"minecraft:overworld".equals(world))
                throw new IllegalArgumentException();
            var a=id(p,"firstPlayer");
            var b=id(p,"secondPlayer");
            var expires=Instant.ofEpochSecond(Long.parseLong(p.getProperty("expiresAt")));
            if (!expires.isAfter(now) || expires.isAfter(now.plusSeconds(3600))) throw new IllegalArgumentException();
            var binding=new GuardianEvidence.Binding(run,world,id(p,"entity"),id(p,"pokemon"),Set.of(a,b),expires);
            int x=num(p,"minX",-29_999_900,29_999_900),y=num(p,"minY",-63,318),z=num(p,"minZ",-29_999_900,29_999_900);
            int x2=num(p,"maxX",x+1,x+48),y2=num(p,"maxY",y+1,Math.min(y+24,319)),
                z2=num(p,"maxZ",z+1,z+48);
            int realm=num(p,"realm",1,3), site=num(p,"site",1,3);
            if (realm!=site) throw new IllegalArgumentException();
            return new Config(binding,num(p,"ticket",1,Integer.MAX_VALUE),num(p,"group",1,Integer.MAX_VALUE),
                realm,site,num(p,"minimumLevel",1,10),a,b,x,y,z,x2,y2,z2);
        }
        static UUID id(Properties p,String k) {
            UUID id=UUID.fromString(p.getProperty(k));
            if (!id.toString().equals(p.getProperty(k))) throw new IllegalArgumentException();
            return id;
        }
        static int num(Properties p,String k,int lo,int hi) {
            int n=Integer.parseInt(p.getProperty(k));
            if (n<lo||n>hi)throw new IllegalArgumentException();
            return n;
        }
        boolean contains(double a,double b,double c) {
            return x<=a&&a<x2&&y<=b&&b<y2&&z<=c&&c<z2;
        }
        int role(UUID p) {return p.equals(first)?1:p.equals(second)?2:0;}
    }
    static final class View implements ReceiptAuthority.ServerView {
        private final Object server, board;
        private final Config config;
        private final Method getScore, fromName;
        View(Object server,Config cfg) throws ReflectiveOperationException {
            this.server=server;config=cfg;
            board=call(server,"method_3845");
            var holder=Class.forName("net.minecraft.class_9015");
            var objective=Class.forName("net.minecraft.class_266");
            getScore=board.getClass().getMethod("method_55430",holder,objective);
            fromName=holder.getMethod("method_55422",String.class);
        }
        @Override public Instant now(){ return Instant.now(); }
        @Override public boolean onServerThread(){
            try { return Boolean.TRUE.equals(call(server,"method_18854")); }
            catch (ReflectiveOperationException|LinkageError e) { return false; }
        }
        @Override public Optional<GuardianEvidence.Binding> active(UUID guardian,UUID pokemon){
            var b=config.binding;
            if (!onServerThread() || !b.expires().isAfter(now()) || !b.guardian().equals(guardian)
                || !b.pokemon().equals(pokemon) || currentSeat(config.first).isEmpty()
                || currentSeat(config.second).isEmpty()) return Optional.empty();
            return Optional.of(b);
        }
        @Override public boolean guardianAtStart(GuardianEvidence.Binding binding) {
            if (!onServerThread() || !config.binding.equals(binding)) return false;
            try {
                var w=call(server,"method_30002");
                var e=w.getClass().getMethod("method_14190",UUID.class).invoke(w,binding.guardian());
                return e!=null && Boolean.TRUE.equals(call(e,"method_5805"))
                    && config.contains((double)call(e,"method_23317"),(double)call(e,"method_23318"),(double)call(e,"method_23321"));
            } catch (ReflectiveOperationException|RuntimeException|LinkageError fail) { return false; }
        }
        @Override public Optional<ReceiptAuthority.Seat> currentSeat(UUID id){
            if (!onServerThread() || config.role(id)==0) return Optional.empty();
            try {
                Object manager=call(server,"method_3760");
                Object p=manager.getClass().getMethod("method_14602",UUID.class).invoke(manager,id);
                if (p==null) return Optional.empty();
                String world=call(call(call(p,"method_37908"),"method_27983"),"method_29177").toString();
                Object clock=fromName.invoke(null,"#now");
                int now=score(clock,"ogp_clock");
                if (!world.equals(config.binding.world()) || now<0 || score(p,"ogp_expires")<=now
                    || score(fromName.invoke(null,"#build"),"owz_state")!=2
                    || score(p,"owz_realm")!=config.realm || score(p,"owz_entry_safe")!=0
                    || score(p,"owzp_lv")<config.minimumLevel || score(p,"owzp_class")<1 || score(p,"owzp_class")>6
                    || score(p,"ogp_seen")!=config.ticket || score(p,"ogp_run")!=config.ticket
                    || score(p,"ogp_group")!=config.group || score(p,"ogp_boundg")!=config.group
                    || score(p,"ogp_site")!=config.site || score(p,"ogp_bounds")!=config.site
                    || score(p,"ogp_role")!=config.role(id) || score(p,"ogp_boundr")!=config.role(id)
                    || score(p,"ogp_stage")!=3 || Boolean.TRUE.equals(call(p,"method_7325"))
                    || Boolean.TRUE.equals(call(p,"method_7337")) || !Boolean.TRUE.equals(call(p,"method_5805"))
                    || !config.contains((double)call(p,"method_23317"),(double)call(p,"method_23318"),(double)call(p,"method_23321")))
                    return Optional.empty();
                return Optional.of(new ReceiptAuthority.Seat(config.binding.encounterId(),world,true,false,true,true));
            } catch (ReflectiveOperationException|RuntimeException|LinkageError fail) { return Optional.empty(); }
        }
        private int score(Object holder,String key) throws ReflectiveOperationException {
            var obj=board.getClass().getMethod("method_1170",String.class).invoke(board,key);
            if (obj==null) throw new IllegalStateException("missing objective");
            Object score=getScore.invoke(board,holder,obj);
            if (score==null) throw new IllegalStateException("missing score");
            return (Integer)Class.forName("net.minecraft.class_9013").getMethod("method_55397").invoke(score);
        }
        private static Object call(Object x,String m) throws ReflectiveOperationException {
            return x.getClass().getMethod(m).invoke(x);
        }
    }
    static final class Spool implements ReceiptAuthority.Handoff {
        private final Path dir;
        Spool(Path d) throws IOException {
            dir=d;
            if (!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS)
                || !Files.getPosixFilePermissions(dir).equals(Set.of(PosixFilePermission.OWNER_EXECUTE,
                    PosixFilePermission.OWNER_READ,PosixFilePermission.OWNER_WRITE))) throw new IOException("private inbox required");
        }
        @Override public void persist(byte[] raw,String mac) {
            Path t=null;
            try {
                String[] payload=new String(raw,StandardCharsets.US_ASCII).split("\n");
                if (payload.length!=9 || !payload[1].matches("[0-9a-f]{32}") || !mac.matches("[0-9a-f]{64}")) return;
                String row=HexFormat.of().formatHex(raw)+":"+mac+"\n";
                Path finalPath=dir.resolve(payload[1]+".receipt");
                t=Files.createTempFile(dir,"receipt-",".tmp",
                    java.nio.file.attribute.PosixFilePermissions.asFileAttribute(PRIVATE));
                try (FileChannel f=FileChannel.open(t,StandardOpenOption.WRITE)) {
                    var b=ByteBuffer.wrap(row.getBytes(StandardCharsets.US_ASCII));
                    while (b.hasRemaining()) f.write(b);
                    f.force(true);
                }
                try {Files.createLink(finalPath,t);}
                catch(FileAlreadyExistsException ex) {
                    if (!row.equals(new String(privateFile(finalPath,8193),StandardCharsets.US_ASCII))) fail();
                }
                try (FileChannel d=FileChannel.open(dir,StandardOpenOption.READ)) { d.force(true); }
            } catch(IOException|UnsupportedOperationException ex) { fail(); }
            finally { if(t!=null) try { Files.deleteIfExists(t); } catch(IOException ex) { fail(); } }
        }
    }
}
