package origins.nativeproof;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.util.*;
import java.lang.StackWalker.StackFrame;
import java.security.*;
import java.nio.charset.StandardCharsets;
import javax.crypto.*;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1937;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;

/** Passive exact native entity-flush boundary, not saved absence by itself.
 * No save call, chunk load, entity remove, spawn, file I/O or payout. */
public final class ModeCaptureNativeSaveBoundary implements AutoCloseable {
    static final String DOMAIN="ORIGINS-STAGE33-MODE-CAPTURE-NATIVE-SAVE-FLUSH-V2";
    public interface SaveMounted{}
    private static final StackWalker WALK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
    record Frame(Class<?> owner,String method,String descriptor){}
    private static final Frame WORLD_SAVE=new Frame(class_3218.class,"method_14176","(Lnet/minecraft/class_3536;ZZ)V");
    private static final Frame SERVER_SAVE=new Frame(MinecraftServer.class,"method_3723","(ZZZ)Z");
    static boolean exactPath(List<Frame> stack){
        for(int i=0;i<stack.size();i++){
            var f=stack.get(i);
            if(f.owner()==WORLD_SAVE.owner()&&f.method().equals(WORLD_SAVE.method()))
                return f.equals(WORLD_SAVE)&&i+1<stack.size()&&stack.get(i+1).equals(SERVER_SAVE);
            if(f.owner()==SERVER_SAVE.owner()&&f.method().equals(SERVER_SAVE.method()))return false;
        }
        return false;
    }
    private static boolean nativePath(){return WALK.walk(s->exactPath(s.limit(24).map(ModeCaptureNativeSaveBoundary::frame).toList()));}
    private static Frame frame(StackFrame f){return new Frame(f.getDeclaringClass(),f.getMethodName(),f.getDescriptor());}
    private static final IdentityHashMap<MinecraftServer,ModeCaptureNativeSaveBoundary> ACTIVE=new IdentityHashMap<>();
    public record Pending(String slot,long generation,UUID entity,UUID pokemon,UUID actor,UUID session,UUID reservation,String terminalSerial,long terminalTick,String reason){
        boolean exact(){
            return FiftyStage33Roster.exact(slot)!=null&&generation>0&&real(entity)&&real(pokemon)&&!entity.equals(pokemon)&&terminalSerial!=null
                &&terminalSerial.matches("[0-9a-f]{64}")&&terminalTick>=0&&real(actor)&&real(session)&&real(reservation)
                &&new HashSet<>(List.of(entity,pokemon,actor,session,reservation)).size()==5&&Set.of("NATIVE_CAPTURE","NATIVE_CAPTURE_FAILED","NATIVE_CAPTURE_MISSED_RETURN").contains(reason);
        }
    }
    public interface Host {
        default FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return null;}
        default UUID independentlyReviewedServerBoot(MinecraftServer s,class_3218 w){return null;}
        default FiftyRegionalAdmission.StageReview currentStageReview(MinecraftServer s,class_3218 w,long tick){return null;}
        default byte[] stageReviewTag(FiftyRegionalAdmission.StageReview review){return null;}
        /** Exact actual durable terminal generations from separately reviewed ledger. */
        default List<Pending> pendingNativeTerminals(MinecraftServer s,class_3218 w,long savedTick){return List.of();}
        /** Off-thread worker must read and verify complete immutable saved-world artifact, not only seal. */
        default void observedFlush(FlushToken token){}
    }
    public static final class FlushToken {
        private final FiftyRegionalAdmission.Scope scope;private final UUID boot;private final Pending pending;private final long tick;private final byte[] stageKeyDigest;
        private byte[] sealed;
        private FlushToken(FiftyRegionalAdmission.Scope scope,UUID boot,Pending pending,long tick,byte[] stageKeyDigest){this.scope=scope;this.boot=boot;this.pending=pending;this.tick=tick;this.stageKeyDigest=stageKeyDigest.clone();}
        public Map<String,Object> receiptScope(){return ModeCaptureNativeObserver.modeScope(scope);}
        public Map<String,Object> receiptFields(){return Map.ofEntries(Map.entry("slot",pending.slot()),Map.entry("generation",pending.generation()),
            Map.entry("entity",RenewableBattleReceiptSeal.hex(pending.entity())),Map.entry("pokemon",RenewableBattleReceiptSeal.hex(pending.pokemon())),
            Map.entry("capture_actor",RenewableBattleReceiptSeal.hex(pending.actor())),Map.entry("capture_session",RenewableBattleReceiptSeal.hex(pending.session())),Map.entry("ball_reservation",RenewableBattleReceiptSeal.hex(pending.reservation())),
            Map.entry("terminal_serial",pending.terminalSerial()),Map.entry("terminal_tick",pending.terminalTick()),Map.entry("reason",pending.reason()),
            Map.entry("saved_tick",tick),Map.entry("boot",RenewableBattleReceiptSeal.hex(boot)));}
        public long tick(){return tick;}
        private synchronized byte[] remember(byte[] v){
            if(sealed==null)sealed=v.clone();else if(!MessageDigest.isEqual(sealed,v))throw new IllegalStateException("save boundary key/bytes changed");return sealed.clone();
        }
    }
    public static byte[] seal(FlushToken token,SecretKey key)throws GeneralSecurityException{
        if(token==null||!ModeCaptureSpawnProof.key(key))
            throw new IllegalStateException("exact opaque native flush and separate key required");
        if(MessageDigest.isEqual(token.stageKeyDigest,MessageDigest.getInstance("SHA-256").digest(key.getEncoded())))throw new IllegalStateException("independent flush signer required");
        String ctx=RenewableBattleReceiptSeal.context("NATIVE_SAVE_FLUSH",token.receiptScope(),token.receiptFields());
        String serial=RenewableBattleReceiptSeal.sha(DOMAIN+"\u0000"+ctx);
        String body=String.join("\t",DOMAIN,serial,ctx,Long.toString(token.tick()));
        Mac mac=Mac.getInstance("HmacSHA256");mac.init(key);byte[] raw=body.getBytes(StandardCharsets.US_ASCII);
        return token.remember((body+"\t"+HexFormat.of().formatHex(mac.doFinal(raw))+"\n").getBytes(StandardCharsets.US_ASCII));
    }
    private final MinecraftServer server;private final class_3218 world;private final Host host;
    private final FiftyRegionalAdmission.Scope scope;private final UUID boot;private final FiftyRegionalAdmission.StageReview stageReview;private final byte[] stageTag;private final SecretKey stageKey;private final FiftyStage33NativeInventory.Witness files;
    private boolean closed,reading;
    private ModeCaptureNativeSaveBoundary(MinecraftServer s,class_3218 w,Host h,FiftyRegionalAdmission.Scope scope,UUID boot,FiftyRegionalAdmission.StageReview review,byte[] stageTag,SecretKey stageKey,FiftyStage33NativeInventory.Witness files){server=s;world=w;host=h;this.scope=scope;this.boot=boot;this.stageReview=review;this.stageTag=stageTag.clone();this.stageKey=stageKey;this.files=files;}
    public static synchronized ModeCaptureNativeSaveBoundary armPrivate(boolean requested,MinecraftServer s,class_3218 w,Host h,FiftyRegionalAdmission.StageReview review,byte[] stageTag,SecretKey stageKey,FiftyStage33NativeInventory.Witness files){
        if(!requested||s==null||w==null||h==null||!runtime(s,w)||!versions()||!SaveMounted.class.isAssignableFrom(class_3218.class)||ACTIVE.containsKey(s))return null;
        var scope=h.independentlyReviewedScope(s,w);var boot=h.independentlyReviewedServerBoot(s,w);
        if(scope==null||!scope.exact()||!real(boot)||boot.equals(scope.deployment())||boot.equals(scope.world())||!scope.equals(h.independentlyReviewedScope(s,w))||!boot.equals(h.independentlyReviewedServerBoot(s,w)))return null;
        try{
        if(!FiftyRegionalAdmission.trustedStage(s,w,scope,review,stageTag,stageKey,files,w.method_8510()))return null;
        var x=new ModeCaptureNativeSaveBoundary(s,w,h,scope,boot,review,stageTag,stageKey,files);ACTIVE.put(s,x);return x;
        }catch(Exception|LinkageError denied){return null;}
    }
    private static synchronized ModeCaptureNativeSaveBoundary active(MinecraftServer s){return ACTIVE.get(s);}
    private static synchronized void forget(MinecraftServer s,ModeCaptureNativeSaveBoundary x){if(ACTIVE.get(s)==x)ACTIVE.remove(s);}
    @Override public void close(){if(!server.method_18854())throw new IllegalStateException("close on server thread");closed=true;forget(server,this);}
    /** Called exclusively by candidate Mixin at real native ServerWorld.save RETURN. */
    public static void onFlushed(class_3218 w,boolean flush,boolean disabled){
        CorrectedCaptureNativeSaveBoundary.onFlushed(w,flush,disabled);
        if(w==null||!flush||disabled||!nativePath())return;
        var x=active(w.method_8503());if(x!=null&&x.world==w)x.observe();
    }
    private boolean scopeCurrent(){
        try{
            long tick=world.method_8510();var current=host.currentStageReview(server,world,tick);
            // Historical manual fixture may retain its exact initial short
            // review, while concrete mode runtime provides a fresh separately
            // signed current stage view. Never extend an expired old review.
            var review=current==null?stageReview:current;byte[] tag=current==null?stageTag:host.stageReviewTag(review);
            return !closed&&active(server)==this&&runtime(server,world)&&scope.equals(host.independentlyReviewedScope(server,world))&&boot.equals(host.independentlyReviewedServerBoot(server,world))
                &&FiftyRegionalAdmission.trustedStage(server,world,scope,review,tag,stageKey,files,tick)
                &&(current==null?host.currentStageReview(server,world,tick)==null:current.equals(host.currentStageReview(server,world,tick)))&&world.method_8510()==tick;
        }catch(Exception|LinkageError denied){return false;}
    }
    private void observe(){
        if(closed||reading||!server.method_18854())return;
        reading=true;
        try{
            if(!scopeCurrent())return;
            long tick=world.method_8510();var requests=List.copyOf(host.pendingNativeTerminals(server,world,tick));
            if(requests.size()>FiftyStage33Roster.SITES.size())return;
            var seen=new HashSet<String>();var aliases=new HashSet<UUID>();
            for(var p:requests)if(p==null||!p.exact()||p.terminalTick()>=tick||!ModeCaptureSpawnHost.retainedCaptureIdentity(server,scope,p)||!seen.add(p.slot())||!aliases.add(p.entity())||(!p.pokemon().equals(p.entity())&&!aliases.add(p.pokemon())))return;
            var first=nativeAliases();if(first==null)return;
            if(!List.copyOf(host.pendingNativeTerminals(server,world,tick)).equals(requests)||!scopeCurrent()||world.method_8510()!=tick)return;
            var second=nativeAliases();if(second==null||!first.equals(second))return;
            var tokens=new ArrayList<FlushToken>();
            for(var p:requests)if(!second.contains(p.entity())&&!second.contains(p.pokemon())&&loadedLookupsAbsent(p)&&ModeCaptureSpawnHost.retainedSaved(server,scope,p))
                tokens.add(new FlushToken(scope,boot,p,tick,stageKeyDigest()));
            if(!scopeCurrent()||world.method_8510()!=tick)return;
            for(var token:tokens)host.observedFlush(token);
        }catch(RuntimeException|LinkageError unavailable){/* no save boundary proof */}
        finally{reading=false;}
    }
    private Set<UUID> nativeAliases(){
        int examined=0;var seen=new HashSet<UUID>();
        for(var dimension:server.method_3738()){
            for(var e:dimension.method_27909()){
                if(++examined>8192||!real(e.method_5667()))return null; // bounded, never loads disk or chunks
                seen.add(e.method_5667());
                if(e instanceof PokemonEntity pokemon){
                    var original=pokemon.getPokemon();if(original==null||!real(original.getUuid()))return null;
                    seen.add(original.getUuid());
                }
            }
        }
        return Set.copyOf(seen);
    }
    private byte[] stageKeyDigest(){try{return MessageDigest.getInstance("SHA-256").digest(stageKey.getEncoded());}catch(GeneralSecurityException e){throw new IllegalStateException(e);}}
    private boolean loadedLookupsAbsent(Pending p){
        for(var w:server.method_3738())if(w.method_14190(p.entity())!=null||w.method_14190(p.pokemon())!=null)return false;
        return true;
    }
    private static boolean real(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static boolean versions(){return release("minecraft","1.21.1")&&release("fabricloader","0.20.1")&&release("fabric-api","0.116.19+1.21.1")&&release("cobblemon","1.8.4+1.21.1");}
    private static boolean release(String id,String v){return FabricLoader.getInstance().getModContainer(id).map(m->v.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);}
    private static boolean runtime(MinecraftServer s,class_3218 w){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()
            ||!s.method_43500()||s.method_30002()!=w||w.method_8503()!=s||!w.method_27983().equals(class_1937.field_25179))return false;
        var p=d.method_16705();
        return p.field_16813&&p.field_39018&&p.field_16805&&!p.field_16818&&!p.field_16819&&!p.field_16806
            &&!p.field_44985&&"127.0.0.1".equals(p.field_16829)&&"127.0.0.1".equals(s.method_3819())
            &&"ORIGINS-Private-Rehearsal".equals(p.field_16820)&&s.method_3760().method_14614();
    }
}
