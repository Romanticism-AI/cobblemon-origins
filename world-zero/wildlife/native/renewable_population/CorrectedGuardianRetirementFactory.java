package origins.nativeproof;

import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;

/** Optional typed exact native failure-retirement file transport. Review
 * reads and completed flush publication are exclusively off native thread.
 * No registration or authority from constructing this file. */
public final class CorrectedGuardianRetirementFactory {
    private static final String REVIEW_PREFIX="origins-guardian-failure-review/",FLUSH_PREFIX="origins-guardian-failure-flush/",NOTICE_PREFIX="origins-guardian-failure-notice/",NOTICE="ORIGINS-CORRECTED-GUARDIAN-NATIVE-FAILURE-NOTICE-V1";
    private record Root(Path path,Object id,UserPrincipal owner){
        static Root read(Path p)throws Exception{if(p==null||!p.isAbsolute()||!p.equals(p.normalize())||!p.equals(p.toRealPath()))return null;var a=attrs(p);return a.isDirectory()&&a.fileKey()!=null&&a.permissions().equals(PosixFilePermissions.fromString("rwx------"))?new Root(p,a.fileKey(),a.owner()):null;}
        boolean exact()throws Exception{var a=attrs(path);return a.isDirectory()&&id.equals(a.fileKey())&&owner.equals(a.owner())&&a.permissions().equals(PosixFilePermissions.fromString("rwx------"))&&path.equals(path.toRealPath());}
    }
    public record Keys(byte[] review,String reviewPin,byte[] flush,String flushPin){
        public Keys{review=review.clone();flush=flush.clone();}
        @Override public byte[] review(){return review.clone();}@Override public byte[] flush(){return flush.clone();}
        boolean exact(){return valid(review,reviewPin)&&valid(flush,flushPin)&&!reviewPin.equals(flushPin);}
        private static boolean valid(byte[] k,String p){return k!=null&&k.length==32&&!Arrays.equals(k,new byte[32])&&Stage33SoloGuardianEventExporter.sha(k).equals(p);}
    }
    private record Review(String id,String run,long issued,long expires,byte[] raw,String tag){Review{raw=raw.clone();}public byte[] raw(){return raw.clone();}}
    public static final class Prepared implements AutoCloseable{
        final Root reviews,flushes;final Thread game;final CorrectedOriginScope scope;final UUID boot;final String runtime;final Keys keys;boolean consumed;volatile boolean closed;
        private Prepared(Root r,Root f,Thread game,CorrectedOriginScope scope,UUID boot,String runtime,Keys k){reviews=r;flushes=f;this.game=game;this.scope=scope;this.boot=boot;this.runtime=runtime;keys=new Keys(k.review(),k.reviewPin(),k.flush(),k.flushPin());}
        Path reviewPath(){return reviews.path();}Path flushPath(){return flushes.path();}
        boolean stagePathCompatible(Path path){return path!=null&&!path.equals(reviews.path())&&!path.equals(flushes.path())&&!path.startsWith(reviews.path())&&!path.startsWith(flushes.path())&&!reviews.path().startsWith(path)&&!flushes.path().startsWith(path);}
        public synchronized boolean exact(Thread thread,CorrectedOriginScope sc,UUID b,String rt,String rp,String fp){return !closed&&!consumed&&game==thread&&scope.equals(sc)&&boot.equals(b)&&runtime.equals(rt)&&keys.reviewPin().equals(rp)&&keys.flushPin().equals(fp);}
        @Override public synchronized void close(){closed=true;Arrays.fill(keys.review,(byte)0);Arrays.fill(keys.flush,(byte)0);}
    }
    public static Prepared prepare(boolean explicit,Path reviews,Path flushes,Thread game,CorrectedOriginScope scope,UUID boot,String runtime,Keys keys){
        if(!explicit||game==null||Thread.currentThread()==game||scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||!FiftyRegionalAdmission.digest(runtime)||keys==null||!keys.exact())return null;
        try{var r=Root.read(reviews);var f=Root.read(flushes);return r!=null&&f!=null&&!r.path().equals(f.path())&&!r.path().startsWith(f.path())&&!f.path().startsWith(r.path())&&r.owner().equals(f.owner())?new Prepared(r,f,game,scope,boot,runtime,keys):null;}catch(Exception|LinkageError refused){return null;}
    }
    public static Active bind(boolean explicit,Prepared p,CorrectedPartyDungeonFactory.Assembly a,MinecraftServer s,class_3218 w){
        if(!explicit||p==null||a==null||s==null||w==null||Thread.currentThread()!=p.game||!s.method_18854()||s.method_30002()!=w||!p.scope.equals(a.failureScope())||!p.boot.equals(a.failureBoot())||!p.runtime.equals(a.failureRuntime()))return null;
        synchronized(p){if(p.closed||p.consumed)return null;p.consumed=true;return new Active(p,a,s,w);}
    }
    public static final class Active implements AutoCloseable{
        private final Prepared p;private final CorrectedPartyDungeonFactory.Assembly assembly;private final MinecraftServer server;private final class_3218 world;
        private final ExecutorService io=Executors.newSingleThreadExecutor(r->{var t=new Thread(r,"origins-guardian-saved-retirement");t.setDaemon(true);return t;});
        private final AtomicBoolean queued=new AtomicBoolean(),stageQueued=new AtomicBoolean();private volatile List<Review> frame=List.of();private volatile boolean closed;private volatile long gameNow=-1;private long lastPump=Long.MIN_VALUE,lastStage=Long.MIN_VALUE;
        private final Set<String> attempted=new HashSet<>(),noticed=new HashSet<>();private final Map<String,byte[]> pending=new ConcurrentHashMap<>();
        private Active(Prepared p,CorrectedPartyDungeonFactory.Assembly a,MinecraftServer s,class_3218 w){this.p=p;assembly=a;server=s;world=w;}
        public boolean tick(MinecraftServer s){
            if(closed||s!=server||!server.method_18854()||server.method_30002()!=world||Thread.currentThread()!=p.game)return false;
            long n=world.method_8510();gameNow=n;if(attempted.size()>=4096||noticed.size()>=4096||pending.size()>18)return false;
            for(var failure:assembly.retainedFailures())if(assembly.failureCurrent(failure,world,n)){
                var b=failure.bound();var permit=b.prepared().permit();if(noticed.contains(permit.run()))continue;
                var v=new TreeMap<String,Object>();v.put("scope",new TreeMap<>(permit.scope()));v.put("boot",FiftyRegionalAdmission.hex(p.boot));v.put("run",permit.run());v.put("nonce",FiftyRegionalAdmission.hex(permit.nonce()));v.put("permitSha",permit.permitSha());v.put("reason",failure.reason());v.put("seats",permit.seats().stream().map(x->List.of(FiftyRegionalAdmission.hex(x.actor()),FiftyRegionalAdmission.hex(x.session()),FiftyRegionalAdmission.hex(x.lead()))).toList());v.put("specimens",b.prepared().identities().stream().map(x->List.of(FiftyRegionalAdmission.hex(x.entity()),FiftyRegionalAdmission.hex(x.pokemon()))).toList());v.put("observed",n);
                byte[] raw=Stage33PairGuardianEventExporter.canonical(List.of(NOTICE,v));String id=Stage33SoloGuardianEventExporter.sha(raw);var el=new JsonObject();el.addProperty("raw",HexFormat.of().formatHex(raw));el.addProperty("tag",GuardianMultiReviewReceipt.mac(p.keys.flush(),raw));
                if(pending.putIfAbsent(serial(NOTICE_PREFIX,id),canonical(el))==null)noticed.add(permit.run());
            }
            for(var v:frame)if(n>=v.issued()&&n<v.expires()&&!attempted.contains(v.id())){
                var a=GuardianFailedRetirementAuthority.candidate(true,assembly,server,world,p.boot,v.run(),v.issued(),v.expires(),v.raw(),v.tag(),p.keys.review(),p.keys.reviewPin(),p.keys.flush(),p.keys.flushPin());
                if(a==null)continue;var wire=a.execute();if(a.attempted())attempted.add(v.id());if(wire!=null){byte[] raw=wire.raw();String id=Stage33SoloGuardianEventExporter.sha(raw);var el=new JsonObject();el.addProperty("raw",HexFormat.of().formatHex(raw));el.addProperty("tag",wire.tag());byte[] bytes=canonical(el);pending.putIfAbsent(serial(FLUSH_PREFIX,id),bytes);}if(a.attempted())break;
            }
            if((lastPump==Long.MIN_VALUE||n-lastPump>=4||!pending.isEmpty())&&queued.compareAndSet(false,true))try{lastPump=n;io.execute(()->{try{refresh();}catch(Exception|LinkageError refused){frame=List.of();}finally{queued.set(false);}});}catch(RejectedExecutionException refused){queued.set(false);}
            return true;
        }
        boolean publishStage(CorrectedGuardianRetirementStageSpool stage,origins.qa.lifecycle.CorrectedNativeOwnerFence fence,CorrectedWoodlandRuntimeComposition.Token token,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code){
            if(closed||Thread.currentThread()!=p.game||!server.method_18854()||stage==null)return false;
            long now=world.method_8510();if(lastStage!=Long.MIN_VALUE&&now-lastStage<20)return true;if(!stageQueued.compareAndSet(false,true))return true;
            var write=stage.observeActive(server,world,fence,token,permit,files,code);if(write==null){stageQueued.set(false);return false;}
            try{lastStage=now;io.execute(()->{try{if(!closed)write.run();}finally{stageQueued.set(false);}});return true;}catch(RejectedExecutionException refused){stageQueued.set(false);return false;}
        }
        private void refresh()throws Exception{
            if(closed||!p.reviews.exact()||!p.flushes.exact())throw new IllegalStateException("retirement roots changed");
            var out=new HashMap<String,Review>();int count=0;long now=gameNow;
            try(var files=Files.newDirectoryStream(p.reviews.path(),"*.receipt")){for(Path path:files){if(++count>4096)throw new IllegalStateException("review history bound");var v=readReview(p,path);if(v!=null&&v.issued()<=now&&now<v.expires())out.merge(v.run(),v,(a,b)->a.issued()>b.issued()?a:b);}}
            if(!p.reviews.exact())throw new IllegalStateException("review root changed");frame=out.values().stream().sorted(Comparator.comparingLong(Review::issued).thenComparing(Review::run)).limit(18).toList();
            for(var e:pending.entrySet()){if(closed)return;if(!p.flushes.exact())throw new IllegalStateException("flush root changed");RenewableNativeReceiptSpool.publishCorrectedGuardianExact(p.flushes.path(),e.getKey(),e.getValue());pending.remove(e.getKey(),e.getValue());}
        }
        @Override public void close(){closed=true;frame=List.of();io.shutdown();p.close();}
    }
    private static Review readReview(Prepared p,Path path)throws Exception{
            if(p.closed||Thread.currentThread()==p.game||!p.reviews.exact()||!path.getParent().equals(p.reviews.path()))return null;
            var a=attrs(path);if(!a.isRegularFile()||!a.owner().equals(p.reviews.owner())||!a.permissions().equals(PosixFilePermissions.fromString("rw-------"))||a.size()<1||a.size()>32768||!Integer.valueOf(1).equals(Files.getAttribute(path,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
            byte[] bytes;try(var reader=Files.newByteChannel(path,Set.of(StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS))){var b=java.nio.ByteBuffer.allocate((int)a.size()+1);while(b.hasRemaining()&&reader.read(b)!=-1){}if(b.position()!=a.size())return null;bytes=Arrays.copyOf(b.array(),b.position());}
            var after=attrs(path);if(!Objects.equals(a.fileKey(),after.fileKey())||a.size()!=after.size()||!a.lastModifiedTime().equals(after.lastModifiedTime()))return null;
            var wrap=JsonParser.parseString(new String(bytes,StandardCharsets.US_ASCII)).getAsJsonObject();if(!wrap.keySet().equals(Set.of("raw","tag"))||!Arrays.equals(bytes,canonical(wrap)))return null;
            byte[] raw=HexFormat.of().parseHex(wrap.get("raw").getAsString());String tag=wrap.get("tag").getAsString();String id=Stage33SoloGuardianEventExporter.sha(raw);
            if(raw.length>8192||!tag.matches("[a-f0-9]{64}")||!path.getFileName().toString().equals(serial(REVIEW_PREFIX,id)+".receipt")||!MessageDigest.isEqual(tag.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(p.keys.review(),raw).getBytes(StandardCharsets.US_ASCII)))return null;
            var j=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(j.size()!=2||!GuardianFailedRetirementAuthority.DOMAIN.equals(j.get(0).getAsString())||!Arrays.equals(raw,canonical(j)))return null;
            var v=j.get(1).getAsJsonObject();String run=v.get("run").getAsString();long issued=v.get("issued").getAsLong(),expires=v.get("expires").getAsLong();
            if(!v.getAsJsonObject("scope").equals(new Gson().toJsonTree(p.scope.fields()))||!FiftyRegionalAdmission.hex(p.boot).equals(v.get("boot").getAsString())||!run.matches("[a-f0-9]{32}")||issued<0||expires<=issued||expires-issued>120)return null;
            return new Review(id,run,issued,expires,raw,tag);
        }
    /** Exact detached file cache verification; does not create a native
     * authority, activate a unit or call cleanup. */
    static boolean reviewFileFixture(Prepared p,Path path){try{return p!=null&&readReview(p,path)!=null;}catch(Exception|LinkageError refused){return false;}}
    private static PosixFileAttributes attrs(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
    private static byte[] canonical(JsonElement x){return CorrectedCaptureBallFingerprint.canonical(x).getBytes(StandardCharsets.US_ASCII);}
    private static String serial(String prefix,String id){return Stage33SoloGuardianEventExporter.sha((prefix+id).getBytes(StandardCharsets.US_ASCII));}
}
