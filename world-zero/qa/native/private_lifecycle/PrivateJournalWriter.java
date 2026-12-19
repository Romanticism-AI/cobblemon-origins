package origins.qa.lifecycle;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.nio.file.attribute.PosixFileAttributes;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.Map;
import java.util.List;
import java.util.Set;
import java.util.TreeMap;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Unregistered bounded OPEN/JOIN/LEAVE writer. Neither an authority nor a completion writer. */
final class PrivateJournalWriter implements PrivateLifecycle.Sink, AutoCloseable {
    private static final LinkOption NOFOLLOW=LinkOption.NOFOLLOW_LINKS;
    private static final int MAX_EVENTS=129; // one OPEN, at most 64 paired JOIN/LEAVE
    private static final long MAX_TICK=9_007_199_254_740_991L;
    private static final String ZERO="0".repeat(64);
    private static final String PLAYER_SOURCE="server-authenticated-player";
    record Run(String run,String sourceRevision,String worldSha,String packsetSha,String collector,String mode) {
        Run {
            if(!hex(run,32) || !hex(sourceRevision,40) || !hex(worldSha,64) || !hex(packsetSha,64)
                    || !hex(collector,32) || !("fixture".equals(mode) || "authenticated".equals(mode)))
                throw new IllegalArgumentException("invalid private trust scope");
        }
    }
    /** External native runtime/launch authority supplies these facts; the writer does not attest them. */
    record OpenEvidence(Run observed,boolean online,boolean secure,boolean isolated,boolean rcon,boolean network) {}
    @FunctionalInterface interface Append { void write(FileChannel output,ByteBuffer fullRecord) throws IOException; }

    private final Run scope;
    private final FileChannel output;
    private final byte[] key;
    private final Append append;
    private final Map<String,String> active=new HashMap<>();
    private final Set<String> sessions=new HashSet<>();
    private int sequence;
    private long tick=-1;
    private String prev=ZERO;
    private boolean stopped;

    static PrivateJournalWriter open(Path path,Run configured,OpenEvidence proof,long tick,byte[] key) throws IOException {
        return create(path,configured,proof,tick,key,PrivateJournalWriter::writeExactly,null);
    }
    /** Fault injection permitted only for explicitly non-authenticated test data. */
    static PrivateJournalWriter fixtureWithAppend(Path path,Run configured,OpenEvidence proof,long tick,byte[] key,Append append)
            throws IOException {
        if(configured==null || !"fixture".equals(configured.mode())) throw new IOException("fixture only");
        return create(path,configured,proof,tick,key,append,null);
    }
    private static PrivateJournalWriter create(Path path,Run scope,OpenEvidence proof,long tick,byte[] key,Append append,String pilotPreflight)
            throws IOException {
        if(path==null || scope==null || proof==null || !scope.equals(proof.observed()) || !proof.online() || !proof.secure()
            || !proof.isolated() || proof.rcon() || !proof.network() || !clock(tick) || append==null
            || key==null || key.length!=32 || Arrays.equals(key,new byte[32])) throw new IOException("unverified private OPEN scope");
        var file=path.toAbsolutePath().normalize();
        var parent=file.getParent();
        if(parent==null || !parent.equals(parent.toRealPath())) throw new IOException("invalid private journal directory");
        var attrs=Files.readAttributes(parent,PosixFileAttributes.class,NOFOLLOW);
        if(!attrs.isDirectory() || !attrs.permissions().equals(PosixFilePermissions.fromString("rwx------")))
            throw new IOException("private journal directory must be POSIX 0700");
        var output=FileChannel.open(file,Set.of(StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE,NOFOLLOW),
                PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
        var writer=new PrivateJournalWriter(scope,output,key,append);
        try {
            var opened=new HashMap<String,Object>(Map.of(
                "source_revision",scope.sourceRevision(),"world_sha256",scope.worldSha(),"packset_sha256",scope.packsetSha(),
                "collector",scope.collector(),"mode",scope.mode(),"online_mode",proof.online(),"secure_profiles",proof.secure(),
                "isolated",proof.isolated(),"rcon",proof.rcon(),"network_players",proof.network()));
            if(pilotPreflight!=null) {
                opened.put("preflight_sha256",pilotPreflight);
                opened.put("scenario",ArrivalPilot.SCENARIO);
            }
            writer.record(tick,"open","server-runtime-config",opened);
        } catch(IOException | RuntimeException failure) {
            writer.stop();
            throw new IOException("private OPEN write refused"); // no raw input path, values, or key in diagnostic
        }
        return writer;
    }
    private PrivateJournalWriter(Run scope,FileChannel output,byte[] key,Append append) {
        this.scope=scope; this.output=output; this.key=key.clone(); this.append=append;
    }
    @Override public synchronized void observe(PrivateLifecycle.Event event) {
        if(stopped) throw new IllegalStateException("private journal stopped");
        try {
            if(event==null || event.payload()==null || !clock(event.tick()) || event.tick()<tick)
                throw new IOException("invalid lifecycle clock");
            var p=Map.copyOf(event.payload());
            if(!(p.get("actor") instanceof String actor) || !(p.get("session") instanceof String session)
                    || !hex(actor,32) || !hex(session,32)) throw new IOException("invalid pseudonym");
            switch(event.type()) {
                case "join" -> {
                    if(!p.keySet().equals(Set.of("actor","session","mojang_verified","transport","operator"))
                        || p.get("mojang_verified")!=Boolean.TRUE || p.get("operator")!=Boolean.FALSE
                        || !"network".equals(p.get("transport")) || active.containsKey(actor) || sessions.contains(session)
                        || sessions.size()>=64 || active.size()>=4) throw new IOException("invalid private JOIN");
                    record(event.tick(),"join",PLAYER_SOURCE,p);
                    active.put(actor,session); sessions.add(session);
                }
                case "leave" -> {
                    if(!p.keySet().equals(Set.of("actor","session")) || !session.equals(active.get(actor)))
                        throw new IOException("invalid private LEAVE");
                    record(event.tick(),"leave",PLAYER_SOURCE,p);
                    active.remove(actor);
                }
                default -> throw new IOException("unsupported collector event");
            }
        } catch(IOException | RuntimeException failed) {
            stop();
            throw new IllegalStateException("private journal aborted");
        }
    }
    /** One unregistered, OFF-by-default consumer. A trusted runtime still has to supply real
     * admitted callback events and the genuine dispatch lineage; this class does not install them. */
    static final class ArrivalPilot implements PrivateLifecycle.Sink,AutoCloseable {
        private static final String SCENARIO="arrival-choice/articuno";
        private static final String COMMAND="trigger owca_input set 10";
        private static final String OVERWORLD="minecraft:overworld";
        private static final String TRANSFER="canonical-arrival-transfer";
        private final PrivateJournalWriter writer;
        private final Thread owner;
        private ArrivalClassSnapshot.Session seat;
        private ArrivalClassWitness witness;
        private String token;
        private boolean finished;

        private ArrivalPilot(PrivateJournalWriter writer) {
            this.writer=writer;
            this.owner=Thread.currentThread();
        }
        /** The host must compare an externally approved manifest with its independently measured
         * actual running build before calling. Hash equality is scope custody, not authentication. */
        static java.util.Optional<ArrivalPilot> candidateOnly(boolean armed,Path target,Run reviewed,
            OpenEvidence observed,String reviewedPreflight,String observedPreflight,long tick,byte[] key) throws IOException {
            if(!armed) return java.util.Optional.empty();
            if(!hex(reviewedPreflight,64) || !reviewedPreflight.equals(observedPreflight))
                throw new IOException("private pilot preflight differs from reviewed scope");
            return java.util.Optional.of(new ArrivalPilot(create(target,reviewed,observed,tick,key,
                                                              PrivateJournalWriter::writeExactly,reviewedPreflight)));
        }

        @Override public synchronized void observe(PrivateLifecycle.Event event) {
            ensure();
            try {
                if(writer.sequence==1 && event!=null && "join".equals(event.type())) {
                    writer.observe(event);
                    seat=new ArrivalClassSnapshot.Session((String)event.payload().get("actor"),
                                                          (String)event.payload().get("session"));
                } else if(writer.sequence==6 && event!=null && "leave".equals(event.type())) {
                    writer.observe(event); // exact lifecycle seat/handler enforced upstream and by writer
                } else throw new IOException("pilot lifecycle interrupted");
            } catch(IOException | RuntimeException e) { throw abort(); }
        }

        synchronized void challenge(ArrivalClassWitness.Request request,String token) {
            ensure();
            try {
                if(writer.sequence!=2 || request==null || !seat.equals(request.admitted()) || !hex(token,32)
                        || request.operation()!=ArrivalClassWitness.Operation.ARRIVAL_CHOICE
                        || request.home()!=ArrivalClassSnapshot.Realm.ARTICUNO
                        || request.command()!=PlainTriggerIntent.Action.ARRIVAL_ARTICUNO)
                    throw new IOException("invalid exact pilot challenge");
                witness=ArrivalClassWitness.issue(request);
                this.token=token;
                writer.record(request.issuedTick(),"challenge","server-challenge",
                    Map.of("actor",seat.actor(),"session",seat.session(),"token",token,"scenario",SCENARIO));
            } catch(IOException | RuntimeException e) { throw abort(); }
        }

        synchronized void intent(ArrivalClassWitness.Before before,PlainTriggerIntent.Intent intent,long ordinal) {
            ensure();
            try {
                if(writer.sequence!=3 || ordinal<=0 || witness.observeIntent(before,intent,ordinal)
                        !=ArrivalClassWitness.Status.INTENT_BOUND)
                    throw new IOException("invalid pilot packet predecessor");
                writer.record(intent.elapsedTick(),"intent","player-network-command",
                    payload(ordinal,"command",COMMAND,"before",snapshot(before.snapshot(),false)));
            } catch(IOException | RuntimeException e) { throw abort(); }
        }

        synchronized void dispatch(ArrivalClassWitness.NativeOutcome outcome) {
            ensure();
            try {
                if(writer.sequence!=4 || witness.observeSource(outcome)!=ArrivalClassWitness.Status.SOURCE_BOUND)
                    throw new IOException("invalid pilot canonical dispatch");
                writer.record(outcome.elapsedTick(),"transfer","server-canonical-arrival-dispatch",
                    payload(outcome.ordinal(),"operation",TRANSFER));
            } catch(IOException | RuntimeException e) { throw abort(); }
        }

        synchronized void readback(ArrivalClassWitness.After after) {
            ensure();
            try {
                if(writer.sequence!=5 || witness.finish(after)!=ArrivalClassWitness.Status.CORRELATED_ARRIVAL)
                    throw new IOException("unqualified pilot readback");
                writer.record(after.snapshot().elapsedTick(),"result","server-readonly-observer",
                    payload(after.ordinal(),"observed",snapshot(after.snapshot(),true)));
            } catch(IOException | RuntimeException e) { throw abort(); }
        }

        /** Called by the trusted host for any unclassified actor event/stream loss. Terminal and unsealed. */
        synchronized void interrupt() {
            if(!finished) throw abort();
        }

        synchronized String seal(long tick) {
            ensure();
            try {
                if(writer.sequence!=7 || !writer.active.isEmpty()) throw new IOException("pilot not complete");
                writer.record(tick,"checkpoint","server-run-seal",Map.of("final",true,"scenario",SCENARIO));
                String finalDigest=writer.prev;
                close();
                return finalDigest; // custody must be independent; it is never inferred from the input journal
            } catch(IOException | RuntimeException e) { throw abort(); }
        }

        private Map<String,Object> payload(long ordinal,Object... pairs) {
            var p=new HashMap<String,Object>(Map.of("actor",seat.actor(),"session",seat.session(),
                                                  "token",token,"ordinal",ordinal));
            for(int i=0;i<pairs.length;i+=2) p.put((String)pairs[i],pairs[i+1]);
            return p;
        }
        private static Map<String,Object> snapshot(ArrivalClassSnapshot.Snapshot s,boolean arrived) throws IOException {
            var point=s.feet();
            var rounded=new ArrivalClassSnapshot.Feet(half(point.x()),half(point.y()),half(point.z()));
            var realm=arrived?ArrivalClassSnapshot.Realm.ARTICUNO:ArrivalClassSnapshot.Realm.ARCHIVE;
            if(!rounded.near(realm,arrived?1.65:6.1)) throw new IOException("redacted position outside pilot");
            var scores=s.scores();
            var p=new HashMap<String,Object>(Map.of("world",OVERWORLD,
                 "feet",new PilotFeet(rounded),"realm",(long)scores.realm().orElseThrow(),
                 "arrival_armed",(long)scores.arrivalArmed().orElseThrow(),"protection",(long)scores.protection().orElseThrow()));
            if(arrived) p.put("class_unchanged",true); // correlated witness already compared class/profile scores
            return p;
        }
        private static double half(double value) { return Math.rint(value*2)/2; }
        private void ensure() {
            if(finished || Thread.currentThread()!=owner) throw abort();
        }
        private IllegalStateException abort() {
            close();
            return new IllegalStateException("private arrival pilot stopped");
        }
        @Override public synchronized void close() { finished=true; witness=null; token=null; seat=null; writer.stop(); }
    }

    /** Coordinates are redacted to half-block precision; Python canonicalizes these exactly. */
    private record PilotFeet(ArrivalClassSnapshot.Feet points) {}

    private void record(long now,String type,String source,Map<String,Object> payload) throws IOException {
        if(stopped || sequence>=MAX_EVENTS || !clock(now) || now<tick) throw new IOException("journal event limit reached");
        var event=Map.of("seq",(long)sequence+1,"run",scope.run(),"prev",prev,"tick",now,
                         "type",type,"source",source,"payload",payload);
        byte[] bytes=canonical(event).getBytes(StandardCharsets.UTF_8);
        var mac=mac(bytes);
        var envelope=canonical(Map.of("event",event,"mac",mac)).getBytes(StandardCharsets.UTF_8);
        var line=ByteBuffer.allocate(envelope.length+1).put(envelope).put((byte)'\n').flip();
        append.write(output,line);
        if(line.hasRemaining()) throw new IOException("incomplete append");
        output.force(false);
        // A future writer may not recover or advance an ambiguous chain in this file.
        prev=digest(envelope);
        sequence++;
        tick=now;
    }
    private String mac(byte[] bytes) throws IOException {
        try {
            var h=Mac.getInstance("HmacSHA256");
            h.init(new SecretKeySpec(key,"HmacSHA256"));
            return HexFormat.of().formatHex(h.doFinal(bytes));
        } catch(GeneralSecurityException unavailable) { throw new IOException("HMAC unavailable"); }
    }
    private static String digest(byte[] bytes) throws IOException {
        try { return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes)); }
        catch(GeneralSecurityException unavailable) { throw new IOException("SHA-256 unavailable"); }
    }
    /** Exact Python raw() for this restricted schema. Never accept arbitrary JSON strings or floats. */
    private static String canonical(Object obj) throws IOException {
        if(obj instanceof Map<?,?> map) {
            var sorted=new TreeMap<String,Object>();
            for(var item:map.entrySet()) {
                if(!(item.getKey() instanceof String s)) throw new IOException("non-string key");
                sorted.put(s,item.getValue());
            }
            var json=new StringBuilder("{");
            boolean end=false;
            for(var e:sorted.entrySet()) {
                if(end) json.append(',');
                json.append(canonical(e.getKey())).append(':').append(canonical(e.getValue()));
                end=true;
            }
            return json.append('}').toString();
        }
        if(obj instanceof PilotFeet f) {
            var pt=f.points();
            return "["+Double.toString(pt.x())+","+Double.toString(pt.y())+","+Double.toString(pt.z())+"]";
        }
        if(obj instanceof String s && (s.matches("[a-z0-9_-]+") || List.of(
                ArrivalPilot.SCENARIO,ArrivalPilot.COMMAND,ArrivalPilot.OVERWORLD).contains(s))) return "\""+s+"\"";
        if(obj instanceof Long n && clock(n)) return n.toString();
        if(obj instanceof Boolean b) return b.toString();
        throw new IOException("non-schema JSON value");
    }
    private static boolean hex(String s,int n) {
        return s!=null && s.length()==n && s.matches("[0-9a-f]+");
    }
    private static boolean clock(long n) { return n>=0 && n<=MAX_TICK; }
    static void writeExactly(FileChannel out,ByteBuffer bytes) throws IOException {
        while(bytes.hasRemaining()) if(out.write(bytes)<=0) throw new IOException("journal write stalled");
    }
    private void stop() {
        stopped=true;
        Arrays.fill(key,(byte)0);
        active.clear();
        sessions.clear();
        try { output.close(); } catch(IOException ignored) { /* absorbing failure; never repair or append */ }
    }
    @Override public synchronized void close() { stop(); }
}
