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
    private NativeFlag nativeDebrief;
    private static final System.Logger LOG = System.getLogger("ORIGINS guardian private");

    @Override public void onInitialize() {
        if (!"true".equals(System.getProperty("origins.native.guardian.private"))) return;
        var loader=FabricLoader.getInstance();
        if (!"intermediary".equals(loader.getMappingResolver().getCurrentRuntimeNamespace())) return;
        try {
            verifyPin(loader);
            var root=loader.getConfigDir().resolve("origins-guardian-private");
            var binding=root.resolve("binding.properties");
            String timing=System.getProperty("origins.native.guardian.binding","startup");
            boolean late=switch(timing) {
                case "startup" -> false;
                case "canonical_late" -> true;
                default -> throw new IllegalArgumentException("unknown binding mode");
            };
            boolean clear=switch(System.getProperty("origins.native.guardian.completion","receipt_only")) {
                case "receipt_only" -> false;
                case "canonical_flag" -> true;
                default -> throw new IllegalArgumentException("unknown completion mode");
            };
            if (clear && !late) throw new IllegalArgumentException("completion requires strict late binding");
            // Late mode demands a fresh run: no pre-existing or dangling binding.
            if (late && Files.exists(binding,LinkOption.NOFOLLOW_LINKS)) throw new IOException("late binding already exists");
            var config=late ? null : Config.read(binding,Instant.now());
            if (late || config.mode()==SeatMode.CANONICAL_STARTER) verifyRoomProof(
                root.resolve("Reedglass-Sluice-L3-Proof.json"),root.resolve("Reedglass-Sluice-L3-Sparse-Job.json"));
            byte[] key = privateFile(root.resolve("receipt.key"),32);
            var spool = new Spool(root.resolve("inbox"));
            if (clear) installEvent("ServerTickEvents","END_SERVER_TICK","EndTick",server -> {
                var flag=nativeDebrief;
                if (flag!=null) flag.visitReturn(server);
            });
            installEvent("SERVER_STARTED","ServerStarted",server -> {
                try {
                    ReceiptAuthority.ServerView view = late
                        ? new LateView(Instant::now,() -> View.serverThread(server),
                            (now) -> new View(server,Config.parseLate(privateFile(binding,4096),now)))
                        : new View(server,config);
                    var flag=clear ? new NativeFlag(server) : null;
                    var authority=flag!=null
                        ? ReceiptAuthority.privateCanonicalClear(view,spool::persistFresh,key,flag::authenticated,flag::mark)
                        : ReceiptAuthority.privateRuntime(view,spool,key);
                    subscription=GuardianEvidence.openPrivate(authority,FabricGuardianMod.class.getClassLoader());
                    nativeDebrief=flag;
                    if (flag!=null) LOG.log(System.Logger.Level.INFO,
                        "ORIGINS_NATIVE_REEDGLASS_READY; no battle or player verified");
                } catch (ReflectiveOperationException|RuntimeException e) { fail(); }
            });
            installEvent("SERVER_STOPPING","ServerStopping",server -> {
                nativeDebrief=null;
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
    static void verifyRoomProof(Path proof,Path job) throws IOException,NoSuchAlgorithmException {
        requireHash(proof,65536,"f84913de5014ad7353e5ac52df0128f4145d3215f817902438584b444d8a3abf");
        requireHash(job,262144,"6abdbc57c1f85cb05fb67781926e1d405f042b91f54b2161c4a8d3d16357df34");
    }
    static void requireHash(Path p,int max,String digest) throws IOException,NoSuchAlgorithmException {
        if (!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS) || Files.size(p)>max) throw new IOException("invalid room evidence");
        byte[] b=Files.readAllBytes(p);
        if(b.length>max || !digest.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b))))
            throw new IOException("room evidence mismatch");
    }
    static void installEvent(String field,String name,Consumer<Object> listener) throws ReflectiveOperationException {
        installEvent("ServerLifecycleEvents",field,name,listener);
    }
    static void installEvent(String family,String field,String name,Consumer<Object> listener) throws ReflectiveOperationException {
        var c=Class.forName("net.fabricmc.fabric.api.event.lifecycle.v1."+family);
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

    enum SeatMode { DUO_LAB, CANONICAL_STARTER }
    record Config(GuardianEvidence.Binding binding, SeatMode mode, int ticket, int group, int realm, int site,
                  int minimumLevel, UUID first, UUID second, int x, int y, int z, int x2, int y2, int z2) {
        static Config read(Path path,Instant now) throws IOException {
            var p=new Properties();
            p.load(new java.io.ByteArrayInputStream(privateFile(path,4096)));
            return parse(p,now);
        }
        static Config parseLate(byte[] raw,Instant now) {
            var p=new Properties();
            for (String line:new String(raw,StandardCharsets.US_ASCII).split("\\r?\\n",-1)) {
                if (line.isEmpty() || line.matches("#[ -~]*")) continue;
                if (!line.matches("[A-Za-z][A-Za-z0-9]*=[-a-zA-Z0-9_:]+")) throw new IllegalArgumentException();
                int i=line.indexOf('=');
                if (p.putIfAbsent(line.substring(0,i),line.substring(i+1))!=null) throw new IllegalArgumentException();
            }
            if (!p.stringPropertyNames().equals(Set.of(("format mode run world firstPlayer expiresAt entity pokemon "+
                "ticket group realm site minimumLevel minX minY minZ maxX maxY maxZ").split(" "))) ||
                !"canonical_starter".equals(p.getProperty("mode"))) throw new IllegalArgumentException();
            for(String n:"expiresAt ticket group realm site minimumLevel minX minY minZ maxX maxY maxZ".split(" "))
                if (!p.getProperty(n).matches("[1-9][0-9]{0,10}")) throw new IllegalArgumentException();
            var c=parse(p,now);
            if (Set.of(c.first(),c.binding.guardian(),c.binding.pokemon()).size()!=3) throw new IllegalArgumentException();
            return c;
        }
        static Config parse(Properties p,Instant now) {
            if (!"origins-guardian-private-v1".equals(p.getProperty("format"))) throw new IllegalArgumentException();
            String run=p.getProperty("run"), world=p.getProperty("world");
            if (run==null || !run.matches("[0-9a-f]{32}") || !"minecraft:overworld".equals(world))
                throw new IllegalArgumentException();
            var a=id(p,"firstPlayer");
            var mode=switch(p.getProperty("mode","duo_lab")) {
                case "duo_lab" -> SeatMode.DUO_LAB;
                case "canonical_starter" -> SeatMode.CANONICAL_STARTER;
                default -> throw new IllegalArgumentException("unsupported private seat contract");
            };
            if (mode==SeatMode.CANONICAL_STARTER && p.containsKey("secondPlayer"))
                throw new IllegalArgumentException("native canonical trial is one seat only");
            var b=mode==SeatMode.DUO_LAB ? id(p,"secondPlayer") : null;
            var expires=Instant.ofEpochSecond(Long.parseLong(p.getProperty("expiresAt")));
            if (!expires.isAfter(now) || expires.isAfter(now.plusSeconds(3600))) throw new IllegalArgumentException();
            var binding=new GuardianEvidence.Binding(run,world,id(p,"entity"),id(p,"pokemon"),b==null?Set.of(a):Set.of(a,b),expires);
            int x=num(p,"minX",-29_999_900,29_999_900),y=num(p,"minY",-63,318),z=num(p,"minZ",-29_999_900,29_999_900);
            int x2=num(p,"maxX",x+1,x+48),y2=num(p,"maxY",y+1,Math.min(y+24,319)),
                z2=num(p,"maxZ",z+1,z+48);
            int realm=num(p,"realm",1,3), site=num(p,"site",1,3);
            if (realm!=site) throw new IllegalArgumentException();
            if (mode==SeatMode.CANONICAL_STARTER &&
                (site!=2 || x<1491 || x>1499 || x2<1500 || x2>1508
                    || y<65 || y>69 || y2<71 || y2>75
                    || z<665 || z>673 || z2<674 || z2>682))
                throw new IllegalArgumentException("not the reviewed Reedglass guardian pocket");
            return new Config(binding,mode,num(p,"ticket",1,Integer.MAX_VALUE),num(p,"group",1,Integer.MAX_VALUE),
                realm,site,num(p,"minimumLevel",mode==SeatMode.CANONICAL_STARTER?3:1,10),a,b,x,y,z,x2,y2,z2);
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
        String roomControl() { return switch(site) {
            case 1 -> "#room_moraine"; case 2 -> "#room_reedglass"; case 3 -> "#room_cinderline";
            default -> throw new IllegalArgumentException("invalid starter site");
        }; }
    }
    /** Exact support coordinates from the hash-bound Reedglass sparse job. */
    record Pad(int x,int y,int z,String floor) {}
    static final Pad REEDGLASS_RETURN=new Pad(1503,69,681,"minecraft:polished_tuff");
    static final List<Pad> REEDGLASS = List.of(
        new Pad(1499,69,673,"minecraft:polished_tuff"),
        REEDGLASS_RETURN,
        new Pad(1509,69,672,"minecraft:stone_bricks"));
    @FunctionalInterface interface BlockReader { String at(int x,int y,int z) throws ReflectiveOperationException; }
    static boolean exactWitnesses(BlockReader reader) throws ReflectiveOperationException {
        for (var p:REEDGLASS) if (!exactPad(reader,p)) return false;
        return true;
    }
    static boolean exactPad(BlockReader reader,Pad p) throws ReflectiveOperationException {
        return p.floor.equals(reader.at(p.x,p.y-1,p.z))
            && "minecraft:air".equals(reader.at(p.x,p.y,p.z))
            && "minecraft:air".equals(reader.at(p.x,p.y+1,p.z));
    }
    static final class NativeBlocks {
        private final Constructor<?> pos;
        private final Method chunks, loaded, state, block, id;
        private final Object registry;
        NativeBlocks() throws ReflectiveOperationException {
            var position=Class.forName("net.minecraft.class_2338");
            pos=position.getConstructor(int.class,int.class,int.class);
            chunks=Class.forName("net.minecraft.class_3218").getMethod("method_14178");
            loaded=Class.forName("net.minecraft.class_3215").getMethod("method_21730",int.class,int.class);
            state=Class.forName("net.minecraft.class_2818").getMethod("method_8320",position);
            block=Class.forName("net.minecraft.class_2680").getMethod("method_26204");
            registry=Class.forName("net.minecraft.class_7923").getField("field_41175").get(null);
            id=Class.forName("net.minecraft.class_2378").getMethod("method_10221",Object.class);
        }
        String at(Object world,int x,int y,int z) throws ReflectiveOperationException {
            var chunk=loaded.invoke(chunks.invoke(world),x>>4,z>>4);
            if (chunk==null) return null; // getChunkNow must never acquire tickets or generate terrain.
            var identifier=id.invoke(registry,block.invoke(state.invoke(chunk,pos.newInstance(x,y,z))));
            return identifier==null ? null : identifier.toString();
        }
    }
    @FunctionalInterface interface LateSource {
        ReceiptAuthority.ServerView read(Instant now) throws IOException, ReflectiveOperationException;
    }
    /** Main-thread-only, one accepted trusted binding for this process. No event supplies a binding. */
    static final class LateView implements ReceiptAuthority.ServerView {
        private final java.util.function.Supplier<Instant> clock;
        private final java.util.function.BooleanSupplier main;
        private final LateSource source;
        private ReceiptAuthority.ServerView accepted;
        LateView(java.util.function.Supplier<Instant> clock,java.util.function.BooleanSupplier main,LateSource source) {
            this.clock=clock;this.main=main;this.source=source;
        }
        @Override public Instant now(){ return clock.get(); }
        @Override public boolean onServerThread(){ return main.getAsBoolean(); }
        @Override public Optional<GuardianEvidence.Binding> active(UUID guardian,UUID pokemon) {
            return onServerThread() && accepted!=null ? accepted.active(guardian,pokemon) : Optional.empty();
        }
        @Override public Optional<GuardianEvidence.Binding> activeAtStart(GuardianEvidence.NativeStart start,
                java.util.function.Predicate<GuardianEvidence.Binding> policy) {
            if (!onServerThread()) return Optional.empty();
            if (accepted!=null) return accepted.activeAtStart(start,policy);
            try {
                var candidate=source.read(now());
                // A rejected proof, wrong native object or unauthenticated
                // owner never freezes the late private file's view.
                var result=candidate.activeAtStart(start,policy);
                if (result.isPresent()) accepted=candidate;
                return result;
            } catch (IOException | ReflectiveOperationException | RuntimeException | LinkageError rejected) {
                return Optional.empty();
            }
        }
        @Override public Optional<ReceiptAuthority.Seat> currentSeat(UUID id){
            return onServerThread() && accepted!=null ? accepted.currentSeat(id) : Optional.empty();
        }
    }
    static final class View implements ReceiptAuthority.ServerView {
        private final Object server, board;
        private final Config config;
        private final Method getScore, fromName;
        private final NativeBlocks blocks;
        View(Object server,Config cfg) throws ReflectiveOperationException {
            this.server=server;config=cfg;
            blocks=config.mode==SeatMode.CANONICAL_STARTER ? new NativeBlocks() : null;
            board=call(server,"method_3845");
            var holder=Class.forName("net.minecraft.class_9015");
            var objective=Class.forName("net.minecraft.class_266");
            getScore=board.getClass().getMethod("method_55430",holder,objective);
            fromName=holder.getMethod("method_55422",String.class);
        }
        @Override public Instant now(){ return Instant.now(); }
        @Override public boolean onServerThread(){return serverThread(server);}
        static boolean serverThread(Object server){
            try { return Boolean.TRUE.equals(call(server,"method_18854")); }
            catch (ReflectiveOperationException|LinkageError e) { return false; }
        }
        @Override public Optional<GuardianEvidence.Binding> active(UUID guardian,UUID pokemon){
            var b=config.binding;
            if (!onServerThread() || !b.expires().isAfter(now()) || !b.guardian().equals(guardian)
                || !b.pokemon().equals(pokemon) || currentSeat(config.first).isEmpty()
                || (config.second!=null && currentSeat(config.second).isEmpty())) return Optional.empty();
            return Optional.of(b);
        }
        @Override public boolean matchStart(GuardianEvidence.Binding binding,GuardianEvidence.NativeStart start) {
            if (!onServerThread() || !config.binding.equals(binding)) return false;
            try {
                var w=call(server,"method_30002");
                var e=w.getClass().getMethod("method_14190",UUID.class).invoke(w,binding.guardian());
                return e!=null && start.matches(e,w) && Boolean.TRUE.equals(call(e,"method_5805"))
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
                if (!world.equals(config.binding.world())
                    || score(p,"owz_realm")!=config.realm || score(p,"owz_entry_safe")!=0
                    || Boolean.TRUE.equals(call(p,"method_7325")) || Boolean.TRUE.equals(call(p,"method_7337"))
                    || !Boolean.TRUE.equals(call(p,"method_5805"))
                    || !config.contains((double)call(p,"method_23317"),(double)call(p,"method_23318"),(double)call(p,"method_23321")))
                    return Optional.empty();
                int role=config.role(id);
                if (!eligibleScores(config,role,(h,k) -> {
                    try { return score(h==null?p:fake(h), k); }
                    catch (ReflectiveOperationException e) { throw new IllegalStateException(e); }
                })) return Optional.empty();
                if (blocks!=null && !exactWitnesses((x,y,z) -> blocks.at(call(server,"method_30002"),x,y,z)))
                    return Optional.empty();
                return Optional.of(new ReceiptAuthority.Seat(config.binding.encounterId(),world,true,false,true,true));
            } catch (ReflectiveOperationException|RuntimeException|LinkageError fail) { return Optional.empty(); }
        }
        private Object fake(String holder) throws ReflectiveOperationException {
            return fromName.invoke(null,holder);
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
    @FunctionalInterface interface Scores { int read(String holder,String objective); }
    static boolean eligibleScores(Config c,int role,Scores get) {
        if (role<1 || role>c.binding.enrolled().size()) return false;
        java.util.function.ToIntFunction<String> p=o->get.read(null,o);
        if (c.mode==SeatMode.DUO_LAB) {
            int now=get.read("#now","ogp_clock");
            int cl=p.applyAsInt("owzp_class");
            return get.read("#build","owz_state")==2 && now>=0 && p.applyAsInt("ogp_expires")>now && cl>=1 && cl<=6
                && p.applyAsInt("owzp_lv")>=c.minimumLevel
                && p.applyAsInt("ogp_seen")==c.ticket && p.applyAsInt("ogp_run")==c.ticket
                && p.applyAsInt("ogp_group")==c.group && p.applyAsInt("ogp_boundg")==c.group
                && p.applyAsInt("ogp_site")==c.site && p.applyAsInt("ogp_bounds")==c.site
                && p.applyAsInt("ogp_role")==role && p.applyAsInt("ogp_boundr")==role
                && p.applyAsInt("ogp_stage")==3;
        }
        int now=get.read("#now","ocs_clock");
        int size=c.binding.enrolled().size();
        // A held capability plus frozen seat snapshot is mandatory; stage 4 is
        // control readiness only. It cannot confer native victory or an egg.
        return now>=0 && p.applyAsInt("ocs_exp")>now
            && get.read("#armed","ocs_ctl")==1 && get.read("#geometry","ocs_ctl")==1
            && get.read(c.roomControl(),"ocs_ctl")==1 && get.read("#r"+c.ticket,"ocs_live")==1
            && get.read("#armed","owca_gate")==1 && get.read("#armed","owpa_gate")==1
            && p.applyAsInt("owpa_home")==c.realm && p.applyAsInt("owpa_slot1")==1
            && p.applyAsInt("owzp_class")>=1 && p.applyAsInt("owzp_class")<=6
            && p.applyAsInt("owzp_lv")>=c.minimumLevel && p.applyAsInt("owzp_lv")<=10
            && p.applyAsInt("owca_death")==0
            && p.applyAsInt("ocs_level")>=c.minimumLevel && p.applyAsInt("ocs_level")<=p.applyAsInt("owzp_lv")
            && p.applyAsInt("ocs_nonce")==c.ticket && p.applyAsInt("ocs_seen")==c.ticket
            && p.applyAsInt("ocs_group")==c.group && p.applyAsInt("ocs_bg")==c.group
            && p.applyAsInt("ocs_size")==size && p.applyAsInt("ocs_bz")==size
            && p.applyAsInt("ocs_role")==role && p.applyAsInt("ocs_br")==role
            && p.applyAsInt("ocs_site")==c.site && p.applyAsInt("ocs_bs")==c.site
            && p.applyAsInt("ocs_deaths")==p.applyAsInt("ocs_dm") && p.applyAsInt("ocs_stage")==4;
    }
    static final String REEDGLASS_CLEAR_TAG = "origins.reedglass_solo_clear";
    static final String REEDGLASS_DEBRIEF_TAG = "origins.reedglass_solo_debrief";
    private static final String DEBRIEF_MESSAGE="Reedglass Sluice: regresaste por la salida seca. "
        + "Expedition Brief registra tu regreso tras la victoria en solitario.";
    record ReturnSeat(UUID player,Object entity,Object listener,Object channel,Object world,
                      int ticket,int group,int death,int worldExpiry) {
        boolean same(ReturnSeat other) {
            return other!=null && player.equals(other.player) && entity==other.entity
                && listener==other.listener && channel==other.channel && world==other.world
                && ticket==other.ticket && group==other.group && death==other.death && worldExpiry==other.worldExpiry;
        }
    }
    static final class ReturnDebrief {
        record Pending(GuardianEvidence.Binding victory,ReturnSeat seat) {}
        private Pending pending;
        Pending pending(){return pending;}
        void earned(GuardianEvidence.Binding victory,ReturnSeat seat,boolean canDebrief,boolean alreadyStamped,Instant now){
            if (canDebrief && !alreadyStamped && pending==null && seat!=null
                && victory.enrolled().equals(Set.of(seat.player)) && victory.expires().isAfter(now)) {
                pending=new Pending(victory,seat);
            }
        }
        boolean ready(ReturnSeat seat,Instant now,int tick,boolean grounded,boolean exactReturn,int stampedTicket){
            return pending!=null && pending.seat.same(seat) && now.isBefore(pending.victory.expires())
                && tick>=0 && tick<seat.worldExpiry && grounded && exactReturn && stampedTicket==seat.ticket;
        }
        void completed(Pending claim){if (pending==claim)pending=null;}
    }

    /** One fixed, idempotent vanilla player tag. No generic commands or rewards. */
    static final class NativeFlag {
        private final Object server;
        private final Field handler, connection, interactionManager;
        private final Method local, open, addTag, literal, chat, objective, score, readScore, namedHolder;
        private final Object board;
        private final NativeBlocks blocks;
        private final ReturnDebrief debrief=new ReturnDebrief();
        NativeFlag(Object server) throws ReflectiveOperationException {
            this.server=server;
            if (!Class.forName("net.minecraft.class_3176").isInstance(server)
                || !Boolean.TRUE.equals(View.call(server,"method_3828"))) throw new IllegalStateException("online dedication required");
            var playerClass=Class.forName("net.minecraft.class_3222");
            handler=playerClass.getField("field_13987");
            interactionManager=playerClass.getField("field_13974");
            connection=Class.forName("net.minecraft.class_8609").getDeclaredField("field_45013");
            if (!connection.trySetAccessible()) throw new IllegalAccessException("connection evidence unavailable");
            var conn=Class.forName("net.minecraft.class_2535");
            local=conn.getMethod("method_10756");
            open=conn.getMethod("method_10758");
            addTag=playerClass.getMethod("method_5780",String.class);
            var text=Class.forName("net.minecraft.class_2561");
            literal=text.getMethod("method_43470",String.class);
            chat=playerClass.getMethod("method_7353",text,boolean.class);
            blocks=new NativeBlocks();
            board=View.call(server,"method_3845");
            var holders=Class.forName("net.minecraft.class_9015");
            namedHolder=holders.getMethod("method_55422",String.class);
            objective=board.getClass().getMethod("method_1170",String.class);
            score=board.getClass().getMethod("method_55430",holders,Class.forName("net.minecraft.class_266"));
            readScore=Class.forName("net.minecraft.class_9013").getMethod("method_55397");
        }
        private Object authenticatedPlayer(UUID id) throws ReflectiveOperationException {
            if (!View.serverThread(server) || !Boolean.TRUE.equals(View.call(server,"method_3828"))) return null;
            var players=View.call(server,"method_3760");
            var player=players.getClass().getMethod("method_14602",UUID.class).invoke(players,id);
            if (player==null || !id.equals(View.call(player,"method_5667"))) return null;
            var mode=View.call(interactionManager.get(player),"method_14257");
            if (!Integer.valueOf(2).equals(View.call(mode,"method_8379"))) return null; // Adventure.
            var listener=handler.get(player);
            if (listener==null || View.call(listener,"method_32311")!=player) return null;
            var channel=connection.get(listener);
            return channel!=null && Boolean.FALSE.equals(local.invoke(channel)) && Boolean.TRUE.equals(open.invoke(channel))
                ? player : null;
        }
        boolean authenticated(UUID id) {
            try { return authenticatedPlayer(id)!=null; }
            catch (ReflectiveOperationException | RuntimeException | LinkageError rejected) { return false; }
        }
        void mark(GuardianEvidence.Binding victory,UUID id) {
            try {
                var player=authenticatedPlayer(id);
                if (player==null) return;
                var tags=(Set<?>)View.call(player,"method_5752");
                boolean clear=tags.contains(REEDGLASS_CLEAR_TAG)
                    || Boolean.TRUE.equals(addTag.invoke(player,REEDGLASS_CLEAR_TAG));
                var seat=currentReturnSeat(id,player);
                // An ordinary survey stamp acquired before the native
                // victory cannot be relabeled as a post-battle return.
                debrief.earned(victory,seat,clear && !tags.contains(REEDGLASS_DEBRIEF_TAG),
                    seat!=null && scoreValue(player,"ocs_exit")==seat.ticket,Instant.now());
            } catch (ReflectiveOperationException | RuntimeException | LinkageError rejected) { fail(); }
        }
        private int scoreValue(Object holder,String criterion) throws ReflectiveOperationException {
            var obj=objective.invoke(board,criterion);
            if (obj==null) return Integer.MIN_VALUE;
            var val=score.invoke(board,holder,obj);
            return val==null?Integer.MIN_VALUE:(Integer)readScore.invoke(val);
        }
        private int flag(String holder,String criterion) throws ReflectiveOperationException {
            return scoreValue(namedHolder.invoke(null,holder),criterion);
        }
        private ReturnSeat currentReturnSeat(UUID id,Object p) throws ReflectiveOperationException {
            var world=View.call(server,"method_30002");
            if (p==null || View.call(p,"method_37908")!=world ||
                    !Boolean.TRUE.equals(View.call(p,"method_5805")))return null;
            int ticket=scoreValue(p,"ocs_nonce"),group=scoreValue(p,"ocs_group");
            int death=scoreValue(p,"ocs_deaths"),expiry=scoreValue(p,"ocs_exp");
            int tick=flag("#now","ocs_clock");
            if (ticket<1 || group<1 || death<0 || tick<0 || expiry<=tick
                || scoreValue(p,"ocs_seen")!=ticket || scoreValue(p,"ocs_bg")!=group || scoreValue(p,"ocs_dm")!=death
                || scoreValue(p,"ocs_role")!=1 || scoreValue(p,"ocs_br")!=1
                || scoreValue(p,"ocs_size")!=1 || scoreValue(p,"ocs_bz")!=1
                || scoreValue(p,"ocs_site")!=2 || scoreValue(p,"ocs_bs")!=2 || scoreValue(p,"ocs_stage")!=4
                || scoreValue(p,"owz_realm")!=2 || scoreValue(p,"owpa_home")!=2 || scoreValue(p,"owpa_slot1")!=1
                || scoreValue(p,"owz_entry_safe")!=0 || scoreValue(p,"owca_death")!=0
                || scoreValue(p,"owzp_class")<1 || scoreValue(p,"owzp_class")>6
                || scoreValue(p,"ocs_level")<3 || scoreValue(p,"ocs_level")>scoreValue(p,"owzp_lv")
                || scoreValue(p,"owzp_lv")>10 || flag("#armed","owca_gate")!=1 || flag("#armed","owpa_gate")!=1 || flag("#armed","ocs_ctl")!=1
                || flag("#geometry","ocs_ctl")!=1 || flag("#room_reedglass","ocs_ctl")!=1
                || flag("#r"+ticket,"ocs_live")!=1) return null;
            var listener=handler.get(p);
            var channel=listener==null?null:connection.get(listener);
            return channel==null?null:new ReturnSeat(id,p,listener,channel,world,ticket,group,death,expiry);
        }
        void visitReturn(Object eventServer) {
            var claim=debrief.pending();
            if (eventServer!=server || claim==null) return;
            try {
                var now=Instant.now();
                var id=claim.seat.player;
                var player=authenticatedPlayer(id);
                var seat=currentReturnSeat(id,player);
                if (seat==null || !claim.seat.same(seat) || !claim.victory.expires().isAfter(now)) {
                    debrief.completed(claim);return;
                }
                // This event is every END_SERVER_TICK: the original
                // signed command may stamp and release a seat on adjacent
                // ticks. Do not rely on a later coarse periodic check.
                if (scoreValue(player,"ocs_exit")!=seat.ticket || !Boolean.TRUE.equals(View.call(player,"method_24828")))
                    return;
                var p=REEDGLASS_RETURN;
                if (!foot(View.call(player,"method_23317"),p.x) || !height(View.call(player,"method_23318"),p.y)
                    || !foot(View.call(player,"method_23321"),p.z)) return;
                var tags=(Set<?>)View.call(player,"method_5752");
                if (!tags.contains(REEDGLASS_CLEAR_TAG) || !debrief.ready(seat,now,flag("#now","ocs_clock"),true,
                    exactPad((x,y,z)->blocks.at(seat.world,x,y,z),p),seat.ticket)) return;
                boolean hadDebrief=tags.contains(REEDGLASS_DEBRIEF_TAG);
                if (hadDebrief || Boolean.TRUE.equals(addTag.invoke(player,REEDGLASS_DEBRIEF_TAG))) {
                    debrief.completed(claim);
                    if (!hadDebrief) chat.invoke(player,literal.invoke(null,DEBRIEF_MESSAGE),false);
                }
            } catch (ReflectiveOperationException | RuntimeException | LinkageError rejected) { fail(); }
        }
    }
    static boolean height(Object coordinate,int block) {
        return coordinate instanceof Double d && Double.isFinite(d) && Math.abs(d-block)<=.075;
    }
    static boolean foot(Object coordinate,int block) {
        return coordinate instanceof Double d && Double.isFinite(d) && d>=block && d<block+1;
    }
    static final class Spool implements ReceiptAuthority.Handoff {
        private final Path dir;
        Spool(Path d) throws IOException {
            dir=d;
            if (!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS)
                || !Files.getPosixFilePermissions(dir).equals(Set.of(PosixFilePermission.OWNER_EXECUTE,
                    PosixFilePermission.OWNER_READ,PosixFilePermission.OWNER_WRITE))) throw new IOException("private inbox required");
        }
        @Override public void persist(byte[] raw,String mac) { persistFresh(raw,mac); }
        boolean persistFresh(byte[] raw,String mac) {
            if (raw.length>4096) return false;
            Path t=null;
            try {
                String[] payload=new String(raw,StandardCharsets.US_ASCII).split("\n");
                if (payload.length!=9 || !payload[1].matches("[0-9a-f]{32}") || !mac.matches("[0-9a-f]{64}")) return false;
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
                    return false; // Never award from a pre-existing receipt, even an exact repeat.
                }
                Files.delete(t);
                t=null;
                try (FileChannel d=FileChannel.open(dir,StandardOpenOption.READ)) { d.force(true); }
                return true;
            } catch(IOException|UnsupportedOperationException ex) { fail(); return false; }
            finally { if(t!=null) try { Files.deleteIfExists(t); } catch(IOException ex) { fail(); } }
        }
    }
}
