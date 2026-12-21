package origins.nativeproof;

import com.cobblemon.mod.common.battles.*;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.security.*;
import java.time.Instant;
import java.util.*;

/** Explicit dormant canonical solo native start; exact independent permit,
 * installed world and room authority; review-only durable result. */
final class GuardianReedglassSoloDispatch implements AutoCloseable {
    enum Result { REFUSED,CANCELLED,STARTED_REVIEW_CANDIDATE,HOLD_NATIVE_MAY_HAVE_STARTED }
    private static final Set<PosixFilePermission> DIR=PosixFilePermissions.fromString("rwx------");
    private static final Set<PosixFilePermission> FILE=PosixFilePermissions.fromString("rw-------");
    private final GuardianReedglassSoloRoster roster;
    private final GuardianReedglassSoloRoster.Prepared p;
    private final Path root;
    private final byte[] key;
    private AutoCloseable subscription;
    private boolean closed,attempted,pending,seenStart;
    private UUID battle;
    private GuardianSoloDamageEvidence damage;
    private long dispatchEpoch=-1,dispatchTick=-1;
    private GuardianReedglassSoloDispatch(GuardianReedglassSoloRoster roster,GuardianReedglassSoloRoster.Prepared plan,Path root,byte[] key){
        this.roster=roster;p=plan;this.root=root;this.key=key.clone();
    }
    static boolean privateRoot(Path p)throws IOException{
        return p!=null&&p.isAbsolute()&&p.equals(p.normalize())&&p.equals(p.toRealPath())&&Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS)
            &&DIR.equals(Files.getPosixFilePermissions(p,LinkOption.NOFOLLOW_LINKS));
    }
    static Optional<GuardianReedglassSoloDispatch> openReviewed(boolean explicit,GuardianReedglassSoloRoster roster,
        GuardianReedglassSoloRoster.Prepared plan,Path root,byte[] reviewKey,String reviewPin){
        try{
            if(!explicit||roster==null||plan==null||reviewKey==null||reviewKey.length<32||reviewPin==null||
                reviewPin.equals(roster.approvalKeyPin())||reviewPin.equals(roster.installationKeyPin())||!roster.acceptsReviewKey(reviewPin)||
                !HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(reviewKey)).equals(reviewPin)||
                !privateRoot(root)||!roster.stillReady(plan))return Optional.empty();
            var d=new GuardianReedglassSoloDispatch(roster,plan,root,reviewKey);
            d.subscription=GuardianEvidence.openPrivateObservation(d.policy(),GuardianReedglassSoloDispatch.class.getClassLoader(),d::review);
            return Optional.of(d);
        }catch(ReflectiveOperationException|IOException|NoSuchAlgorithmException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    /** No-clobber, fsynced private one-way claim. A partial disk error
     * consumes this run rather than allowing a second native call. */
    static boolean fresh(Path root,String run,String suffix,byte[] raw)throws IOException{return freshNamed(root,run,suffix,raw,"reedglass-solo-");}
    static boolean freshScenarioReview(Path root,String run,byte[] raw)throws IOException{return freshNamed(root,run,".review",raw,"reedglass-solo-limited-scenario-");}
    private static boolean freshNamed(Path root,String run,String suffix,byte[] raw,String prefix)throws IOException{
        if(!privateRoot(root)||run==null||!run.matches("[a-f0-9]{32}")||!Set.of(".dispatch",".review").contains(suffix)||
            raw==null||raw.length==0||raw.length>4096)throw new IOException("invalid private solo review");
        var at=root.resolve(prefix+run+suffix);
        try(var fd=FileChannel.open(at,Set.of(StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS),PosixFilePermissions.asFileAttribute(FILE))){
            if(!FILE.equals(Files.getPosixFilePermissions(at,LinkOption.NOFOLLOW_LINKS)))throw new IOException("nonprivate solo claim");
            var buf=ByteBuffer.wrap(raw);while(buf.hasRemaining())fd.write(buf);fd.force(true);
        }catch(FileAlreadyExistsException repeat){return false;}
        try(var dir=FileChannel.open(root,StandardOpenOption.READ)){dir.force(true);}
        return true;
    }
    private static String stageSuffix(GuardianReedglassSoloRoster.Permit p){
        return p.stage()==null?"":"\n"+String.join("|",p.stage().code,p.stage().archive,p.stage().packset);
    }
    private byte[] signed(String value){
        var raw=value.getBytes(StandardCharsets.US_ASCII);
        return (value+"\n"+GuardianMultiReviewReceipt.mac(key,raw)+"\n").getBytes(StandardCharsets.US_ASCII);
    }
    Result dispatch(){
        if(closed||attempted||!roster.stillReady(p))return Result.REFUSED;
        attempted=true;
        boolean called=false;
        try{
            var k=p.permit();
            var domain=k.stage()==null?"ORIGINS-REEDGLASS-SOLO-DISPATCH-1":"ORIGINS-REEDGLASS-SOLO-LATE-STAGE-DISPATCH-1";
            dispatchEpoch=Instant.now().getEpochSecond();dispatchTick=roster.world().method_8510();
            if(dispatchEpoch<=0||dispatchTick<0||dispatchEpoch>=k.expires().getEpochSecond())return Result.REFUSED;
            var claim=signed(String.join("\n",domain,k.deployment().toString(),k.run(),
                k.map(),k.manifest()+stageSuffix(k),k.player().toString(),k.lead().toString(),
                k.guardianEntity().toString(),k.guardian().toString(),Long.toString(k.expires().getEpochSecond()),Long.toString(dispatchEpoch),Long.toString(dispatchTick)));
            if(!fresh(root,k.run(),".dispatch",claim)||!roster.stillReady(p))return Result.REFUSED;
            pending=true;called=true;
            var result=BattleRegistry.startBattle(p.format(),p.human(),p.wild(),true);
            if(result instanceof SuccessfulBattleStart ok){
                var b=ok.getBattle();
                if(seenStart&&BattleRegistry.getBattle(b.getBattleId())==b&&b.getFormat()==p.format()&&b.getSide1()==p.human()&&b.getSide2()==p.wild()){
                    battle=b.getBattleId();damage=GuardianSoloDamageEvidence.attach(b,p.human(),p.wild());
                    return damage==null?Result.HOLD_NATIVE_MAY_HAVE_STARTED:Result.STARTED_REVIEW_CANDIDATE;
                }
                return Result.HOLD_NATIVE_MAY_HAVE_STARTED;
            }
            return seenStart?Result.HOLD_NATIVE_MAY_HAVE_STARTED:Result.CANCELLED;
        }catch(IOException|RuntimeException|LinkageError denied){return called?Result.HOLD_NATIVE_MAY_HAVE_STARTED:Result.REFUSED;}
        finally{pending=false;if(battle==null||damage==null)close();}
    }
    private GuardianEvidence.Authority policy(){
        return new GuardianEvidence.Authority(){
            @Override public boolean serverThread(){return !closed&&roster.world().method_8503().method_18854();}
            @Override public Instant now(){return Instant.now();}
            @Override public Optional<GuardianEvidence.Binding> lookupAtStart(GuardianEvidence.NativeStart start){
                if(!serverThread()||!pending||seenStart||start==null||!roster.terminalCurrent(p)||
                    !p.binding().guardian().equals(start.guardian())||!p.binding().pokemon().equals(start.pokemon())||
                    !p.binding().enrolled().equals(start.participants())||!start.matches(p.guardian().entity(),roster.world())||
                    GuardianLoadoutObservation.inspect("reedglass",p.guardian().pokemon())!=GuardianLoadoutObservation.Result.MATCH)return Optional.empty();
                seenStart=true;return Optional.of(p.binding());
            }
            @Override public Optional<GuardianEvidence.Binding> lookup(UUID guardian,UUID pokemon){
                return serverThread()&&seenStart&&battle!=null&&roster.terminalCurrent(p)&&p.binding().guardian().equals(guardian)
                    &&p.binding().pokemon().equals(pokemon)?Optional.of(p.binding()):Optional.empty();
            }
            @Override public boolean eligible(GuardianEvidence.Binding binding,UUID player){
                return serverThread()&&binding.equals(p.binding())&&p.binding().enrolled().equals(Set.of(player))&&roster.terminalCurrent(p);
            }
            @Override public void submit(GuardianEvidence.Binding ignored,GuardianEvidence.Proof proof){
                // Observer-only route must never invoke a canonical progression sink.
                throw new IllegalStateException("solo draft direct receipt disabled");
            }
        };
    }
    private void review(GuardianEvidence.NativeVictoryObservation v){
        if(closed||battle==null||v==null||!battle.equals(v.battle()))return;
        try{
        if(damage==null||damage.total()<=0||!p.binding().equals(v.binding())||v.world()!=roster.world()||
            !roster.terminalCurrent(p)||dispatchEpoch<=0||dispatchTick<0||v.worldTick()<dispatchTick||
            v.proof().observedAt().getEpochSecond()<dispatchEpoch||v.proof().observedAt().getEpochSecond()>=p.permit().expires().getEpochSecond()||
            !v.proof().actor().equals(p.permit().player())||
            !v.proof().participants().equals(p.binding().enrolled()))return;
        var seat=v.seats().get(p.permit().player());
        if(seat==null||seat.nativePlayer()!=p.player()||seat.connection()!=p.session())return;
        var k=p.permit();var domain=k.stage()==null?"ORIGINS-REEDGLASS-SOLO-REVIEW-1":"ORIGINS-REEDGLASS-SOLO-LATE-STAGE-REVIEW-1";
        var data=signed(String.join("\n",domain,k.deployment().toString(),k.run(),
            k.map(),k.manifest()+stageSuffix(k),battle.toString(),k.player().toString(),
            p.permit().lead().toString(),p.permit().guardianEntity().toString(),p.permit().guardian().toString(),
            Long.toString(v.worldTick()),Long.toString(v.proof().observedAt().getEpochSecond()),Integer.toString(damage.total()),"review-only-no-reward"));
        try{fresh(root,p.permit().run(),".review",data);}
        catch(IOException|RuntimeException denied){/* no retry or gameplay grant */}
        }finally{close();}
    }
    @Override public void close(){
        if(closed)return;closed=true;
        if(damage!=null)damage.close();
        if(subscription!=null)try{subscription.close();}catch(Exception ignored){}
        Arrays.fill(key,(byte)0);
    }
}
