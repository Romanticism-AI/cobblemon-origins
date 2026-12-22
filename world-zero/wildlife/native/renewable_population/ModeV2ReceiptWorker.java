package origins.nativeproof;

import com.google.gson.JsonParser;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFileAttributes;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import javax.crypto.SecretKey;

/** Bounded off-thread immutable source transport for both exact V2 roles.
 * The native thread offers private-construction tokens and reads exact signed
 * cached ACKs only. No native API, registry/player reads, item/XP grants or
 * reinstallation. Flush and missed return are evidence-only separate spool. */
public final class ModeV2ReceiptWorker implements AutoCloseable {
    static final String P="SAFE_NATIVE_SPAWN_PREPARE",CP="SAFE_NATIVE_CAPTURE_PREPARE",B="EXACT_NATIVE_ADD_AND_LOAD",
        CLAIM="FIRST_NATIVE_ENGAGEMENT",START="ACTUAL_NATIVE_BATTLE_ACCEPTED",TERM="EXACT_NATIVE_TERMINAL",
        IDLE="NATIVE_ORIGINAL_STILL_ALIVE_IDLE",CAPTURED="EXACT_NATIVE_CAPTURE_TERMINAL",FAILED="EXACT_NATIVE_CAPTURE_FAILED",
        MISS="MISSED_NATIVE_RETURN_PICKUP",FLUSH="NATIVE_SAVE_FLUSH",CAPTURE_FLUSH="NATIVE_CAPTURE_SAVE_FLUSH",REMOVAL="EXACT_RELEASED_ORIGINAL_REMOVAL",RESTART="EXACT_CAPTURE_RESTART_READBACK",PAID_DEBIT="EXACT_NATIVE_PAID_DEBIT",MISS_REMOVAL="EXACT_MISSED_ORIGINAL_REMOVAL",PAID_PREVIEW="EXACT_NATIVE_PAID_PREVIEW",ONLINE_STORE="NATIVE_CAPTURE_ONLINE_STORE_SAVE";
    static final String ACK="ORIGINS-STAGE33-MODE-V2-WORKER-ACK-V1";
    private record Work(String kind,Object token){}
    private record Pending(Work work,String serial,String context,Map<String,Object> scope,Map<String,Object> fields){}
    private record Accepted(ModeOrdinarySpawnAck.Seal ordinary,ModeCaptureSpawnProof.AckSeal capture){}
    private final Path dir,evidence;private final FiftyRegionalAdmission.Scope scope;
    private final SecretKey nativeKey,regionalKey,ordinaryOutcome,captureOutcome,lifecycleAck,ledgerAck,missKey,flushKey,captureFlushKey,removalKey,restartKey,debitKey,previewKey,onlineStoreKey;
    private final ArrayBlockingQueue<Work> queue=new ArrayBlockingQueue<>(300);
    private final ConcurrentMap<Object,Boolean> submitted=new ConcurrentHashMap<>();
    private final ConcurrentMap<Object,Accepted> durable=new ConcurrentHashMap<>();
    private final Set<Object> evidenceOnly=ConcurrentHashMap.newKeySet();
    private final Set<Object> claimedStarts=ConcurrentHashMap.newKeySet(),completedStarts=ConcurrentHashMap.newKeySet();
    private final AtomicBoolean closed=new AtomicBoolean(),poisoned=new AtomicBoolean();
    private final Thread thread;
    private ModeV2ReceiptWorker(Path dir,Path evidence,FiftyRegionalAdmission.Scope scope,SecretKey n,SecretKey r,SecretKey o,SecretKey c,SecretKey a,SecretKey l,SecretKey m,SecretKey f,SecretKey cf,SecretKey remove,SecretKey restart,SecretKey debit,SecretKey preview,SecretKey onlineStore){
        this.dir=dir;this.evidence=evidence;this.scope=scope;nativeKey=n;regionalKey=r;ordinaryOutcome=o;captureOutcome=c;lifecycleAck=a;ledgerAck=l;missKey=m;flushKey=f;captureFlushKey=cf;removalKey=remove;restartKey=restart;debitKey=debit;previewKey=preview;onlineStoreKey=onlineStore;
        thread=new Thread(this::run,"origins-stage33-mode-v2-proof-worker");thread.setDaemon(true);
    }
    public static ModeV2ReceiptWorker open(boolean independentlyReviewed,Path dir,Path evidence,FiftyRegionalAdmission.Scope scope,
            SecretKey nativeKey,SecretKey regionalKey,SecretKey ordinaryOutcome,SecretKey captureOutcome,SecretKey lifecycleAck,SecretKey ledgerAck,SecretKey missKey,SecretKey flushKey)throws IOException{
        if(!independentlyReviewed||scope==null||!scope.exact()||!ModeCaptureSpawnProof.distinct(nativeKey,regionalKey,ordinaryOutcome,captureOutcome,lifecycleAck,ledgerAck,missKey,flushKey)
            ||!safeDirectory(dir)||!safeDirectory(evidence)||dir.equals(evidence))return null;
        var out=new ModeV2ReceiptWorker(dir,evidence,scope,nativeKey,regionalKey,ordinaryOutcome,captureOutcome,lifecycleAck,ledgerAck,missKey,flushKey,null,null,null,null,null,null);
        out.thread.start();return out;
    }
    public static ModeV2ReceiptWorker openCaptureSave(boolean independentlyReviewed,Path dir,Path evidence,FiftyRegionalAdmission.Scope scope,
            SecretKey nativeKey,SecretKey regionalKey,SecretKey ordinaryOutcome,SecretKey captureOutcome,SecretKey lifecycleAck,SecretKey ledgerAck,SecretKey missKey,SecretKey ordinaryFlushKey,SecretKey captureFlushKey,SecretKey removalKey,SecretKey restartKey)throws IOException{
        if(!independentlyReviewed||scope==null||!scope.exact()||!ModeCaptureSpawnProof.distinct(nativeKey,regionalKey,ordinaryOutcome,captureOutcome,lifecycleAck,ledgerAck,missKey,ordinaryFlushKey,captureFlushKey,removalKey,restartKey)
            ||!safeDirectory(dir)||!safeDirectory(evidence)||dir.equals(evidence))return null;
        var out=new ModeV2ReceiptWorker(dir,evidence,scope,nativeKey,regionalKey,ordinaryOutcome,captureOutcome,lifecycleAck,ledgerAck,missKey,ordinaryFlushKey,captureFlushKey,removalKey,restartKey,null,null,null);
        out.thread.start();return out;
    }
    public static ModeV2ReceiptWorker openCaptureStock(boolean independentlyReviewed,Path dir,Path evidence,FiftyRegionalAdmission.Scope scope,
            SecretKey nativeKey,SecretKey regionalKey,SecretKey ordinaryOutcome,SecretKey captureOutcome,SecretKey lifecycleAck,SecretKey ledgerAck,SecretKey missKey,SecretKey ordinaryFlushKey,SecretKey captureFlushKey,SecretKey removalKey,SecretKey restartKey,SecretKey debitKey)throws IOException{
        if(!independentlyReviewed||scope==null||!scope.exact()||!ModeCaptureSpawnProof.distinct(nativeKey,regionalKey,ordinaryOutcome,captureOutcome,lifecycleAck,ledgerAck,missKey,ordinaryFlushKey,captureFlushKey,removalKey,restartKey,debitKey)
            ||!safeDirectory(dir)||!safeDirectory(evidence)||dir.equals(evidence))return null;
        var out=new ModeV2ReceiptWorker(dir,evidence,scope,nativeKey,regionalKey,ordinaryOutcome,captureOutcome,lifecycleAck,ledgerAck,missKey,ordinaryFlushKey,captureFlushKey,removalKey,restartKey,debitKey,null,null);
        out.thread.start();return out;
    }
    public static ModeV2ReceiptWorker openCaptureRuntime(boolean independentlyReviewed,Path dir,Path evidence,FiftyRegionalAdmission.Scope scope,
            SecretKey nativeKey,SecretKey regionalKey,SecretKey ordinaryOutcome,SecretKey captureOutcome,SecretKey lifecycleAck,SecretKey ledgerAck,SecretKey missKey,SecretKey ordinaryFlushKey,SecretKey captureFlushKey,SecretKey removalKey,SecretKey restartKey,SecretKey debitKey,SecretKey previewKey)throws IOException{
        if(!independentlyReviewed||scope==null||!scope.exact()||!ModeCaptureSpawnProof.distinct(nativeKey,regionalKey,ordinaryOutcome,captureOutcome,lifecycleAck,ledgerAck,missKey,ordinaryFlushKey,captureFlushKey,removalKey,restartKey,debitKey,previewKey)
            ||!safeDirectory(dir)||!safeDirectory(evidence)||dir.equals(evidence))return null;
        var out=new ModeV2ReceiptWorker(dir,evidence,scope,nativeKey,regionalKey,ordinaryOutcome,captureOutcome,lifecycleAck,ledgerAck,missKey,ordinaryFlushKey,captureFlushKey,removalKey,restartKey,debitKey,previewKey,null);
        out.thread.start();return out;
    }
    public static ModeV2ReceiptWorker openCaptureOnlineRuntime(boolean independentlyReviewed,Path dir,Path evidence,FiftyRegionalAdmission.Scope scope,
            SecretKey nativeKey,SecretKey regionalKey,SecretKey ordinaryOutcome,SecretKey captureOutcome,SecretKey lifecycleAck,SecretKey ledgerAck,SecretKey missKey,SecretKey ordinaryFlushKey,SecretKey captureFlushKey,SecretKey removalKey,SecretKey restartKey,SecretKey debitKey,SecretKey previewKey,SecretKey onlineStoreKey)throws IOException{
        if(!independentlyReviewed||scope==null||!scope.exact()||!ModeCaptureSpawnProof.distinct(nativeKey,regionalKey,ordinaryOutcome,captureOutcome,lifecycleAck,ledgerAck,missKey,ordinaryFlushKey,captureFlushKey,removalKey,restartKey,debitKey,previewKey,onlineStoreKey)
            ||!safeDirectory(dir)||!safeDirectory(evidence)||dir.equals(evidence))return null;
        var out=new ModeV2ReceiptWorker(dir,evidence,scope,nativeKey,regionalKey,ordinaryOutcome,captureOutcome,lifecycleAck,ledgerAck,missKey,ordinaryFlushKey,captureFlushKey,removalKey,restartKey,debitKey,previewKey,onlineStoreKey);
        out.thread.start();return out;
    }
    private static boolean safeDirectory(Path dir)throws IOException{
        return dir!=null&&dir.isAbsolute()&&dir.equals(dir.toRealPath())&&Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS)
            &&Files.readAttributes(dir,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS).permissions().equals(PosixFilePermissions.fromString("rwx------"));
    }
    boolean exactScope(FiftyRegionalAdmission.Scope s){return scope.equals(s)&&!closed.get()&&!poisoned.get()&&ModeCaptureSpawnProof.key(debitKey);}
    boolean independentNativeHostKeys(SecretKey stage,SecretKey scheduler,SecretKey ball,SecretKey ledger,SecretKey witness,SecretKey epoch){
        return ModeCaptureSpawnProof.key(ledger)&&MessageDigest.isEqual(ledgerAck.getEncoded(),ledger.getEncoded())
            &&ModeCaptureSpawnProof.distinct(nativeKey,regionalKey,ordinaryOutcome,captureOutcome,lifecycleAck,ledgerAck,missKey,flushKey,captureFlushKey,removalKey,restartKey,debitKey,previewKey,onlineStoreKey,stage,scheduler,ball,witness,epoch);
    }
    private Map<String,Object> scopeFields(){return ModeCaptureNativeObserver.modeScope(scope);}
    public boolean submitPrepared(ModeOrdinarySpawnHost.Prepared p){return p!=null&&scopeFields().equals(p.receiptScope())&&submit(new Work(P,p));}
    public boolean submitPrepared(ModeCaptureSpawnHost.Prepared p){return p!=null&&scope.equals(p.identity().scope())&&submit(new Work(CP,p));}
    public boolean submitBound(ModeOrdinarySpawnHost.Bound b){return b!=null&&scopeFields().equals(b.receiptScope())&&submit(new Work(B,b));}
    public boolean submitBound(ModeCaptureSpawnHost.Bound b){return b!=null&&scope.equals(b.identity().scope())&&submit(new Work(B,b));}
    public boolean submitClaim(ModeOrdinaryFirstEngagementHost.Claim c){return c!=null&&scopeFields().equals(c.receiptScope())&&submit(new Work(CLAIM,c));}
    public boolean submitExpired(ModeOrdinaryFirstEngagementHost.Expired e){return e!=null&&scopeFields().equals(e.receiptScope())&&submit(new Work(IDLE,e));}
    public boolean submitStarted(ModeOrdinaryNativeBattleBridge.Started x){return x!=null&&scopeFields().equals(x.receiptScope())&&submit(new Work(START,x));}
    public boolean submitTerminal(ModeOrdinaryNativeBattleBridge.Terminal x){return x!=null&&scopeFields().equals(x.receiptScope())&&submit(new Work(TERM,x));}
    public boolean submitSurvived(ModeOrdinaryNativeBattleBridge.Survived x){return x!=null&&scopeFields().equals(x.receiptScope())&&submit(new Work(IDLE,x));}
    public boolean submitCapture(ModeCaptureNativeObserver.Token x){return x!=null&&scopeFields().equals(x.receiptScope())&&submit(new Work(x.receiptKind(),x));}
    public boolean submitMiss(ModeCaptureNativeObserver.MissToken x){return x!=null&&scopeFields().equals(x.evidence().get("scope"))&&submit(new Work(MISS,x));}
    public boolean submitFlush(ModeOrdinaryNativeSaveBoundary.FlushToken x){return x!=null&&scopeFields().equals(x.receiptScope())&&submit(new Work(FLUSH,x));}
    public boolean submitOnlineStore(ModeCaptureOnlineStoreWitness.Token x){return ModeCaptureSpawnProof.key(onlineStoreKey)&&x!=null&&scopeFields().equals(x.fields().get("scope"))&&submit(new Work(ONLINE_STORE,x));}
    public boolean submitPaidPreview(ModeCapturePaidPreview.Token x){return ModeCaptureSpawnProof.key(previewKey)&&x!=null&&scopeFields().equals(x.fields().get("scope"))&&submit(new Work(PAID_PREVIEW,x));}
    public boolean submitPaidDebit(ModeCaptureNativeObserver.PaidDebitToken x){return ModeCaptureSpawnProof.key(debitKey)&&x!=null&&scopeFields().equals(x.fields().get("scope"))&&submit(new Work(PAID_DEBIT,x));}
    public boolean submitMissRemoval(ModeCaptureNativeObserver.MissRemovalToken x){return ModeCaptureSpawnProof.key(removalKey)&&x!=null&&scopeFields().equals(x.fields().get("scope"))&&submit(new Work(MISS_REMOVAL,x));}
    public boolean submitRemoval(ModeCaptureNativeObserver.RemovalToken x){return ModeCaptureSpawnProof.key(removalKey)&&x!=null&&scopeFields().equals(x.fields().get("scope"))&&submit(new Work(REMOVAL,x));}
    public boolean submitRestart(ModeCaptureNativeRestartReadback.Token x){return ModeCaptureSpawnProof.key(restartKey)&&x!=null&&scopeFields().equals(x.fields().get("scope"))&&submit(new Work(RESTART,x));}
    public boolean submitCaptureFlush(ModeCaptureNativeSaveBoundary.FlushToken x){return ModeCaptureSpawnProof.key(captureFlushKey)&&x!=null&&scopeFields().equals(x.receiptScope())&&submit(new Work(CAPTURE_FLUSH,x));}
    public ModeOrdinarySpawnAck.Seal durablePrepared(ModeOrdinarySpawnHost.Prepared x){var a=accepted(x);return a==null?null:a.ordinary;}
    public ModeCaptureSpawnProof.AckSeal durablePrepared(ModeCaptureSpawnHost.Prepared x){var a=accepted(x);return a==null?null:a.capture;}
    public ModeOrdinarySpawnAck.Seal durableBound(ModeOrdinarySpawnHost.Bound x){var a=accepted(x);return a==null?null:a.ordinary;}
    public ModeCaptureSpawnProof.AckSeal durableBound(ModeCaptureSpawnHost.Bound x){var a=accepted(x);return a==null?null:a.capture;}
    private Accepted accepted(Object x){return x==null||poisoned.get()||closed.get()?null:durable.get(x);}
    public boolean durableClaim(ModeOrdinaryFirstEngagementHost.Claim x){return accepted(x)!=null;}
    public boolean durableExpired(ModeOrdinaryFirstEngagementHost.Expired x){return accepted(x)!=null;}
    public boolean durableStarted(ModeOrdinaryNativeBattleBridge.Started x){return accepted(x)!=null;}
    public boolean durableTerminal(ModeOrdinaryNativeBattleBridge.Terminal x){return accepted(x)!=null;}
    public boolean durableSurvived(ModeOrdinaryNativeBattleBridge.Survived x){return accepted(x)!=null;}
    public boolean durableCapture(ModeCaptureNativeObserver.Token x){return accepted(x)!=null;}
    public boolean evidencePublished(Object x){return x!=null&&!poisoned.get()&&!closed.get()&&evidenceOnly.contains(x);}
    public boolean acceptedClaim(ModeOrdinaryFirstEngagementHost.Claim c){
        if(c==null||accepted(c)==null)return false;var fields=c.receiptFields();
        for(var v:durable.keySet())if(v instanceof ModeOrdinaryNativeBattleBridge.Started x){
            var f=x.receiptFields();
            if(exactClaimSerial(c,x)&&List.of("slot","generation","entity","pokemon","actor","session","mode").stream().allMatch(k->Objects.equals(fields.get(k),f.get(k)))
                &&f.get("now") instanceof Long t&&fields.get("now") instanceof Long start&&t>=start&&t-start<60){
                claimedStarts.add(x);if(completedStarts.remove(x)){claimedStarts.remove(x);forget(x);forget(c);}return true;
            }
        }return false;
    }
    private static boolean exactClaimSerial(ModeOrdinaryFirstEngagementHost.Claim c,ModeOrdinaryNativeBattleBridge.Started x){
        try{return c.serial().equals(x.claimSerial());}catch(GeneralSecurityException denied){return false;}
    }
    public void finishBattle(ModeOrdinaryNativeBattleBridge.Started x,Object outcome){
        if(x==null||accepted(outcome)==null)return;forget(outcome);completedStarts.add(x);
        if(claimedStarts.remove(x)){completedStarts.remove(x);forget(x);forget(x.claimToken());}
    }
    /** Actual native host retirement callback only. Transport cache eviction has
     * no ledger or native mutation; persistent source/ACK file remains intact. */
    void retiredGeneration(Map<String,Object> id){
        var all=new HashSet<Object>(submitted.keySet());all.addAll(durable.keySet());all.addAll(evidenceOnly);
        all.addAll(claimedStarts);all.addAll(completedStarts);
        for(var x:all){
            var f=fieldsOf(x);
            if(f!=null&&List.of("slot","generation","entity","pokemon").stream().allMatch(k->Objects.equals(id.get(k),f.get(k)))){
                forget(x);claimedStarts.remove(x);completedStarts.remove(x);
            }
        }
    }
    private static Map<String,Object> fieldsOf(Object x){
        if(x instanceof ModeOrdinarySpawnHost.Prepared p)return p.receiptFields();
        if(x instanceof ModeOrdinarySpawnHost.Bound p)return p.receiptFields();
        if(x instanceof ModeCaptureSpawnHost.Prepared p)return p.receiptFields();
        if(x instanceof ModeCaptureSpawnHost.Bound p)return p.receiptFields();
        if(x instanceof ModeOrdinaryFirstEngagementHost.Claim p)return p.receiptFields();
        if(x instanceof ModeOrdinaryFirstEngagementHost.Expired p)return p.receiptFields();
        if(x instanceof ModeOrdinaryNativeBattleBridge.Started p)return p.receiptFields();
        if(x instanceof ModeOrdinaryNativeBattleBridge.Terminal p)return p.receiptFields();
        if(x instanceof ModeOrdinaryNativeBattleBridge.Survived p)return p.receiptFields();
        if(x instanceof ModeCaptureNativeObserver.Token p)return p.receiptFields();
        if(x instanceof ModeCaptureNativeObserver.MissToken p)return p.evidence();
        if(x instanceof ModeCaptureNativeObserver.RemovalToken p)return p.fields();
        if(x instanceof ModeCaptureOnlineStoreWitness.Token p)return p.fields();
        if(x instanceof ModeCaptureNativeObserver.MissRemovalToken p)return p.fields();
        if(x instanceof ModeCaptureNativeObserver.PaidDebitToken p)return p.fields();
        if(x instanceof ModeCaptureNativeSaveBoundary.FlushToken p)return p.receiptFields();
        if(x instanceof ModeCaptureNativeRestartReadback.Token p)return p.fields();
        if(x instanceof ModeOrdinaryNativeSaveBoundary.FlushToken p)return p.receiptFields();
        return null;
    }
    /** Only repeated persistence observations may evict superseded transport
     * cache objects. Immutable receipt bytes already published remain on disk.
     * No paid debit, preview, outcome, ACK, removal or other kind is evicted. */
    static boolean supersedesPersistence(Object newer,Object older){
        if(newer==older||newer==null||older==null||newer.getClass()!=older.getClass())return false;
        boolean store=newer instanceof ModeCaptureOnlineStoreWitness.Token;
        if(!store&&!(newer instanceof ModeCaptureNativeSaveBoundary.FlushToken)&&!(newer instanceof ModeOrdinaryNativeSaveBoundary.FlushToken))return false;
        return supersedesPersistenceFields(fieldsOf(newer),fieldsOf(older),store);
    }
    static boolean supersedesPersistenceFields(Map<String,Object> newer,Map<String,Object> older,boolean store){
        if(newer==null||older==null)return false;
        var ids=store?List.of("scope","slot","generation","entity","pokemon","actor","session","terminalSerial","terminalTick","store"):List.of("slot","generation","entity","pokemon","terminal_serial","terminal_tick","reason","boot");
        for(String key:ids)if(newer.get(key)==null||!Objects.equals(newer.get(key),older.get(key)))return false;
        String tick=store?"queuedTick":"saved_tick";
        return newer.get(tick) instanceof Number n&&older.get(tick) instanceof Number o&&n.longValue()>=o.longValue();
    }
    public void forget(Object x){if(x!=null){durable.remove(x);submitted.remove(x);evidenceOnly.remove(x);}}
    private boolean submit(Work w){
        if(closed.get()||poisoned.get())return false;
        if(durable.containsKey(w.token)||submitted.containsKey(w.token)||evidenceOnly.contains(w.token))return true;
        if(submitted.size()>=300||submitted.putIfAbsent(w.token,Boolean.TRUE)!=null)return false;
        if(queue.offer(w))return true;submitted.remove(w.token);return false;
    }
    private static String sha(Object x)throws GeneralSecurityException{return ModeCaptureSpawnProof.serial(FiftyRegionalAdmission.canonical(x));}
    private static String hex(byte[] b){return b==null?"null":"\""+HexFormat.of().formatHex(b)+"\"";}
    static byte[] envelope(String kind,Map<String,Object> scope,Map<String,Object> fields,byte[] nativeTag,byte[] regional,byte[] rtag,byte[] ball,byte[] btag){
        String raw="{\"ballPayload\":"+hex(ball)+",\"ballTag\":"+hex(btag)+",\"fields\":"+new String(FiftyRegionalAdmission.canonical(fields),StandardCharsets.US_ASCII)
            +",\"kind\":\""+kind+"\",\"nativeTag\":"+hex(nativeTag)+",\"regionalPayload\":"+hex(regional)+",\"regionalTag\":"+hex(rtag)
            +",\"scope\":"+new String(FiftyRegionalAdmission.canonical(scope),StandardCharsets.US_ASCII)+"}";
        return raw.getBytes(StandardCharsets.US_ASCII);
    }
    static byte[] captureEnvelope(String kind,Map<String,Object> sc,Map<String,Object> fields,byte[] tag,Map<String,Object> actual){
        String raw="{\"ballPayload\":null,\"ballTag\":null,\"captureEvidence\":"+new String(FiftyRegionalAdmission.canonical(actual),StandardCharsets.US_ASCII)
            +",\"fields\":"+new String(FiftyRegionalAdmission.canonical(fields),StandardCharsets.US_ASCII)+",\"kind\":\""+kind+"\",\"nativeTag\":"+hex(tag)
            +",\"regionalPayload\":null,\"regionalTag\":null,\"scope\":"+new String(FiftyRegionalAdmission.canonical(sc),StandardCharsets.US_ASCII)+"}";
        return raw.getBytes(StandardCharsets.US_ASCII);
    }
    private Pending publish(Work w)throws Exception{
        Map<String,Object> sc,f;byte[] n,regional=null,rt=null,ball=null,bt=null;
        if(w.token instanceof ModeOrdinarySpawnHost.Prepared p){
            sc=p.receiptScope();f=p.receiptFields();var seal=p.seal(nativeKey,regionalKey);n=seal.nativeTag();regional=seal.regionalPayload();rt=seal.regionalTag();
        }else if(w.token instanceof ModeCaptureSpawnHost.Prepared p){
            sc=ModeCaptureNativeObserver.modeScope(p.identity().scope());f=p.receiptFields();var seal=p.seal(nativeKey,regionalKey);n=seal.nativeTag();regional=seal.regional();rt=seal.regionalTag();ball=seal.ball();bt=seal.ballTag();
        }else if(w.token instanceof ModeOrdinarySpawnHost.Bound b){
            sc=b.receiptScope();f=b.receiptFields();n=b.seal(nativeKey);
        }else if(w.token instanceof ModeCaptureSpawnHost.Bound b){
            sc=ModeCaptureNativeObserver.modeScope(b.identity().scope());f=b.receiptFields();n=b.seal(nativeKey).nativeTag();
        }else if(w.token instanceof ModeOrdinaryFirstEngagementHost.Claim c){
            sc=c.receiptScope();f=c.receiptFields();var seal=c.seal(nativeKey,regionalKey);n=seal.nativeTag();regional=seal.regionalPayload();rt=seal.regionalTag();
        }else if(w.token instanceof ModeOrdinaryFirstEngagementHost.Expired e){sc=e.receiptScope();f=e.receiptFields();n=e.seal(nativeKey);}
        else if(w.token instanceof ModeOrdinaryNativeBattleBridge.Started x){sc=x.receiptScope();f=x.receiptFields();n=x.seal(nativeKey);}
        else if(w.token instanceof ModeOrdinaryNativeBattleBridge.Terminal x){sc=x.receiptScope();f=x.receiptFields();n=x.seal(ordinaryOutcome);}
        else if(w.token instanceof ModeOrdinaryNativeBattleBridge.Survived x){sc=x.receiptScope();f=x.receiptFields();n=x.seal(nativeKey);}
        else if(w.token instanceof ModeCaptureNativeObserver.Token x){sc=x.receiptScope();f=x.receiptFields();n=x.seal(captureOutcome);}
        else if(w.token instanceof ModeCaptureNativeObserver.MissToken x){
            sc=scopeFields();f=x.evidence();n=x.seal(missKey);
            if(!sc.equals(f.get("scope"))||!safeDirectory(evidence))throw new IOException("miss evidence scope unavailable");
            RenewableNativeReceiptSpool.publishModeV2Exact(evidence,x.proofSha(),envelope(MISS,sc,f,n,null,null,null,null));
            return null; // no mode-ledger ACK, no refund/retirement
        }else if(w.token instanceof ModeCaptureOnlineStoreWitness.Token x){
            sc=scopeFields();f=x.fields();n=x.seal(onlineStoreKey);
            if(!sc.equals(f.get("scope"))||!safeDirectory(evidence))throw new IOException("online native store completion scope unavailable");
            RenewableNativeReceiptSpool.publishModeV2Exact(evidence,x.proofSha(),envelope(ONLINE_STORE,sc,f,n,null,null,null,null));
            return null;
        }else if(w.token instanceof ModeCapturePaidPreview.Token x){
            sc=scopeFields();f=x.fields();n=x.seal(previewKey);
            if(!sc.equals(f.get("scope"))||!safeDirectory(evidence))throw new IOException("capture native paid preview scope unavailable");
            RenewableNativeReceiptSpool.publishModeV2Exact(evidence,x.proofSha(),envelope(PAID_PREVIEW,sc,f,n,null,null,null,null));
            return null;
        }else if(w.token instanceof ModeCaptureNativeObserver.PaidDebitToken x){
            sc=scopeFields();f=x.fields();n=x.seal(debitKey);
            if(!sc.equals(f.get("scope"))||!safeDirectory(evidence))throw new IOException("capture actual paid debit evidence scope unavailable");
            RenewableNativeReceiptSpool.publishModeV2Exact(evidence,x.proofSha(),envelope(PAID_DEBIT,sc,f,n,null,null,null,null));
            return null; // evidence only; stock journal must independently settle its same-file native sidecar
        }else if(w.token instanceof ModeCaptureNativeRestartReadback.Token x){
            sc=scopeFields();f=x.fields();n=x.seal(restartKey);
            if(!sc.equals(f.get("scope"))||!safeDirectory(evidence))throw new IOException("capture restart evidence scope unavailable");
            RenewableNativeReceiptSpool.publishModeV2Exact(evidence,x.proofSha(),envelope(RESTART,sc,f,n,null,null,null,null));
            return null; // actual restart proof still requires independent stopped export review
        }else if(w.token instanceof ModeCaptureNativeObserver.MissRemovalToken x){
            sc=scopeFields();f=x.fields();n=x.seal(removalKey);
            if(!sc.equals(f.get("scope"))||!safeDirectory(evidence))throw new IOException("missed original removal evidence scope unavailable");
            RenewableNativeReceiptSpool.publishModeV2Exact(evidence,x.proofSha(),envelope(MISS_REMOVAL,sc,f,n,null,null,null,null));
            return null;
        }else if(w.token instanceof ModeCaptureNativeObserver.RemovalToken x){
            sc=scopeFields();f=x.fields();n=x.seal(removalKey);
            if(!sc.equals(f.get("scope"))||!safeDirectory(evidence))throw new IOException("capture removal evidence scope unavailable");
            RenewableNativeReceiptSpool.publishModeV2Exact(evidence,x.proofSha(),envelope(REMOVAL,sc,f,n,null,null,null,null));
            return null; // actual native removal not saved absence
        }else if(w.token instanceof ModeCaptureNativeSaveBoundary.FlushToken x){
            sc=x.receiptScope();f=x.receiptFields();n=ModeCaptureNativeSaveBoundary.seal(x,captureFlushKey);
            var parts=new String(n,StandardCharsets.US_ASCII).split("\\t");
            if(!scopeFields().equals(sc)||parts.length!=5||!safeDirectory(evidence))throw new IOException("capture flush evidence scope unavailable");
            RenewableNativeReceiptSpool.publishModeV2Exact(evidence,parts[1],envelope(CAPTURE_FLUSH,sc,f,n,null,null,null,null));
            return null; // not owned storage/restart proof
        }else if(w.token instanceof ModeOrdinaryNativeSaveBoundary.FlushToken x){
            sc=x.receiptScope();f=x.receiptFields();n=ModeOrdinaryNativeSaveBoundary.seal(x,flushKey);
            var parts=new String(n,StandardCharsets.US_ASCII).split("\\t");
            if(!scopeFields().equals(sc)||parts.length!=5||!safeDirectory(evidence))throw new IOException("flush evidence scope unavailable");
            RenewableNativeReceiptSpool.publishModeV2Exact(evidence,parts[1],envelope(FLUSH,sc,f,n,null,null,null,null));
            return null; // native flush still requires independent stopped export
        }else throw new IOException("not an opaque typed V2 token");
        if(!scopeFields().equals(sc)||!safeDirectory(dir))throw new IOException("wrong exact V2 worker scope");
        boolean outcome=Set.of(TERM,CAPTURED,FAILED).contains(w.kind);
        String serial=sha(outcome?List.of("ORIGINS-STAGE33-MODE-CAPABLE-OUTCOME-V2",w.kind,sc,f):
            Arrays.asList(ModeCaptureSpawnProof.NATIVE,w.kind,sc,f,regional==null?null:ModeCaptureSpawnProof.serial(regional),ball==null?null:ModeCaptureSpawnProof.serial(ball)));
        String context=sha(List.of(w.kind,sc,f));
        RenewableNativeReceiptSpool.publishModeV2Exact(dir,serial,w.token instanceof ModeCaptureNativeObserver.Token capture?captureEnvelope(w.kind,sc,f,n,capture.evidence()):envelope(w.kind,sc,f,n,regional,rt,ball,bt));
        return new Pending(w,serial,context,sc,f);
    }
    static byte[] ackPayload(String kind,String serial,String context,Map<String,Object> scope,Map<String,Object> f){
        String phase=switch(kind){case P,CP->"PENDING";case B->"BOUND";case CLAIM->"RESERVED";case START->"BATTLE";case TERM,CAPTURED,FAILED->"TERMINAL";case IDLE->"BOUND_IDLE";default->throw new IllegalArgumentException("wrong V2 lifecycle ACK");};
        return FiftyRegionalAdmission.canonical(List.of(ACK,kind,serial,context,phase,scope,f));
    }
    private static String expectedAck(byte[] p,byte[] t,byte[] custody,byte[] tag){
        return "{\"ackPayload\":"+hex(p)+",\"ackTag\":"+hex(t)+",\"custodyPayload\":"+hex(custody)+",\"custodyTag\":"+hex(tag)+"}";
    }
    private Accepted verifyAck(Pending p,byte[] raw)throws Exception{
        var obj=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();
        if(!obj.keySet().equals(Set.of("ackPayload","ackTag","custodyPayload","custodyTag")))return null;
        var h=HexFormat.of();byte[] payload=ackPayload(p.work.kind,p.serial,p.context,p.scope,p.fields);
        byte[] tag=ModeCaptureSpawnProof.mac(lifecycleAck,payload);
        if(!obj.get("ackPayload").getAsString().equals(h.formatHex(payload))||!obj.get("ackTag").getAsString().equals(h.formatHex(tag)))return null;
        byte[] custody=null,ct=null;ModeOrdinarySpawnAck.Seal oa=null;ModeCaptureSpawnProof.AckSeal ca=null;
        if(p.work.token instanceof ModeOrdinarySpawnHost.Prepared x){
            var a=new ModeOrdinarySpawnAck.Ack(x.identity(),"PENDING",x.serial(),null,num(p.fields,"now"),num(p.fields,"planned"));custody=a.payload();ct=ModeCaptureSpawnProof.mac(ledgerAck,custody);oa=new ModeOrdinarySpawnAck.Seal(a,ct);
        }else if(p.work.token instanceof ModeCaptureSpawnHost.Prepared x){
            var a=new ModeCaptureSpawnProof.Ack(x.identity(),"PENDING",x.serial(),null,num(p.fields,"now"),num(p.fields,"planned"));custody=a.payload();ct=ModeCaptureSpawnProof.mac(ledgerAck,custody);ca=new ModeCaptureSpawnProof.AckSeal(a,ct);
        }else if(p.work.token instanceof ModeOrdinarySpawnHost.Bound x){
            long now=num(p.fields,"now");var a=new ModeOrdinarySpawnAck.Ack(x.identity(),"BOUND",x.preparedSerial(),x.serial(),now,now+20);custody=a.payload();ct=ModeCaptureSpawnProof.mac(ledgerAck,custody);oa=new ModeOrdinarySpawnAck.Seal(a,ct);
        }else if(p.work.token instanceof ModeCaptureSpawnHost.Bound x){
            long now=num(p.fields,"now");var a=new ModeCaptureSpawnProof.Ack(x.identity(),"BOUND",x.preparedSerial(),x.serial(),now,now+20);custody=a.payload();ct=ModeCaptureSpawnProof.mac(ledgerAck,custody);ca=new ModeCaptureSpawnProof.AckSeal(a,ct);
        }
        // Exact reconstructed canonical envelope prevents duplicate JSON keys,
        // forged custody fields or a generic ACK replacing signed P/B.
        return MessageDigest.isEqual(raw,expectedAck(payload,tag,custody,ct).getBytes(StandardCharsets.US_ASCII))?new Accepted(oa,ca):null;
    }
    private static long num(Map<String,Object> f,String k){Object x=f.get(k);if(!(x instanceof Long||x instanceof Integer))throw new IllegalArgumentException("wrong native clock");return ((Number)x).longValue();}
    private Accepted readAck(Pending p)throws Exception{
        Path a=dir.resolve(p.serial+".ack");if(!Files.exists(a,LinkOption.NOFOLLOW_LINKS))return null;
        var parent=Files.readAttributes(dir,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        var before=Files.readAttributes(a,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        if(!safeDirectory(dir)||!before.isRegularFile()||before.fileKey()==null||!before.owner().equals(parent.owner())||!before.permissions().equals(PosixFilePermissions.fromString("rw-------"))
            ||before.size()<1||before.size()>8192||((Number)Files.getAttribute(a,"unix:nlink",LinkOption.NOFOLLOW_LINKS)).longValue()!=1)return null;
        byte[] raw;try(var in=Files.newInputStream(a,LinkOption.NOFOLLOW_LINKS)){raw=in.readNBytes(8193);}var after=Files.readAttributes(a,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        if(!before.fileKey().equals(after.fileKey())||before.size()!=after.size()||before.size()!=raw.length||!before.lastModifiedTime().equals(after.lastModifiedTime())
            ||!parent.fileKey().equals(Files.readAttributes(dir,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey()))return null;
        return verifyAck(p,raw);
    }
    private void run(){
        Map<Object,Pending> pending=new IdentityHashMap<>();
        try{
            while(!closed.get()||!queue.isEmpty()){
                Work w=queue.poll(20,TimeUnit.MILLISECONDS);
                if(w!=null&&submitted.containsKey(w.token)){var p=publish(w);if(p==null){evidenceOnly.removeIf(old->supersedesPersistence(w.token,old));if(evidenceOnly.size()>=300)throw new IOException("bounded evidence cache");evidenceOnly.add(w.token);submitted.remove(w.token);}else pending.put(w.token,p);}
                for(var it=pending.entrySet().iterator();it.hasNext();){
                    var entry=it.next();if(!submitted.containsKey(entry.getKey())){it.remove();continue;}
                    var ack=readAck(entry.getValue());if(ack!=null){
                        if(durable.size()>=300)throw new IOException("bounded durable ACK cache");
                        durable.put(entry.getKey(),ack);submitted.remove(entry.getKey());it.remove();
                    }
                }
                if(pending.size()>300)throw new IOException("bounded pending mode V2 overflow");
            }
        }catch(Exception|LinkageError denied){poisoned.set(true);}
    }
    public boolean failed(){return poisoned.get();}
    @Override public void close(){closed.set(true);}
}
