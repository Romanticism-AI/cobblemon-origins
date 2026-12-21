package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.events.CobblemonEvents;
import com.cobblemon.mod.common.api.events.battles.*;
import com.cobblemon.mod.common.api.reactive.*;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.interpreter.instructions.WinInstruction;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.Instant;
import java.util.*;
import java.util.function.Consumer;

/** Distinct dormant no-native-XP scenario start and review. Its internal
 * native evidence carrier never escapes into canonical receipt/dispatch. */
final class GuardianLimitedScenarioPairDispatch implements AutoCloseable {
    static final String FORMAT="ORIGINS-LIMITED-SCENARIO-PAIR-APPROVAL-1";
    static final String LATE_FORMAT="ORIGINS-LIMITED-SCENARIO-PAIR-LATE-STAGE-APPROVAL-1";
    enum Result { REFUSED,CANCELLED,STARTED_REVIEW_CANDIDATE,HOLD_NATIVE_MAY_HAVE_STARTED }
    record Approval(UUID deployment,String run,String site,GuardianMultiArena.Scope scope,List<UUID> ids,
                    String firstMode,String secondMode,Instant expiry,GuardianMultiLateInstalledWorldTrust.Stage stage){}
    private final GuardianLimitedScenarioPairRoster roster;
    private final GuardianLimitedScenarioPairRoster.ScenarioPlan plan;
    private final GuardianMultiReviewSpool spool;
    private final Approval approval;
    private final byte[] reviewKey;
    private final GuardianMultiRoster.Prepared carrier;
    private final GuardianEvidence.Publishers publisher=new GuardianEvidence.Publishers(
        com.cobblemon.mod.common.api.reactive.Observable.class,ObservableSubscription.class,SimpleObservable.class,BattleRegistry.class,PokemonBattle.class,WinInstruction.class);
    private final List<ObservableSubscription<?>> subscriptions=new ArrayList<>();
    private boolean closed,attempted,pending,ended;
    private GuardianMultiEvidence evidence;
    private PokemonBattle battle;
    private GuardianLimitedScenarioPairDispatch(GuardianLimitedScenarioPairRoster roster,GuardianLimitedScenarioPairRoster.ScenarioPlan plan,
            GuardianMultiReviewSpool spool,Approval approval,byte[] key){
        this.roster=roster;this.plan=plan;this.spool=spool;this.approval=approval;reviewKey=key.clone();
        // Private evidence ABI carrier only; never returned to the original
        // canonical NativeBridge or any canonical review/receipt publisher.
        carrier=new GuardianMultiRoster.Prepared(plan.reservation(),plan.format(),plan.humans(),plan.wilds(),plan.first().lead(),plan.second().lead());
    }
    private static UUID id(String s){var x=UUID.fromString(s);if(!x.toString().equals(s)||x.equals(new UUID(0,0)))throw new IllegalArgumentException();return x;}
    static boolean mode(String m){return Set.of("unchanged-stock-copy","F003:tackle:5","F007:confusion:2").contains(m);}
    static Approval verify(byte[] key,byte[] raw,String mac,Instant now){return verifyScope(key,raw,mac,now,null);}
    static Approval verifyLate(byte[] key,byte[] raw,String mac,Instant now,GuardianMultiLateInstalledWorldTrust.Stage stage){
        return stage==null?null:verifyScope(key,raw,mac,now,stage);
    }
    private static Approval verifyScope(byte[] key,byte[] raw,String mac,Instant now,GuardianMultiLateInstalledWorldTrust.Stage stage){
        try{
            if(key==null||key.length<32||raw==null||raw.length>4096||mac==null||!mac.matches("[a-f0-9]{64}")||now==null||
                !MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            var v=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            if(stage==null&&(v.length!=20||!v[0].equals(FORMAT)||!v[19].equals("explicit-scenario-only-no-native-xp-no-reward")))return null;
            if(stage!=null&&(v.length!=23||!v[0].equals(LATE_FORMAT)||!v[19].equals("explicit-scenario-only-exact-stage-no-native-xp-no-reward")||
                !v[20].equals(stage.code)||!v[21].equals(stage.archive)||!v[22].equals(stage.packset)))return null;
            if(!v[2].matches("[a-f0-9]{32}")||!Set.of("moraine","fulgar","cinderline").contains(v[3])||
                !mode(v[16])||!mode(v[17])||v[16].equals("unchanged-stock-copy")&&v[17].equals("unchanged-stock-copy")||
                (!v[3].equals("moraine")&&(v[16].startsWith("F007")||v[17].startsWith("F007")))||
                !v[18].matches("[1-9][0-9]{0,10}"))return null;
            var scope=new GuardianMultiArena.Scope(v[4],v[5]);
            if(!GuardianLimitedScenarioPairRoster.scopeForStage(scope,stage))return null;
            var ids=new ArrayList<UUID>();for(int i=6;i<16;i++)ids.add(id(v[i]));
            var deployment=id(v[1]);var expiry=Instant.ofEpochSecond(Long.parseLong(v[18]));
            if(new HashSet<>(ids).size()!=10||ids.contains(deployment)||!expiry.isAfter(now)||expiry.isAfter(now.plusSeconds(900)))return null;
            return new Approval(deployment,v[2],v[3],scope,List.copyOf(ids),v[16],v[17],expiry,stage);
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    private static String mode(GuardianLimitedScenarioPairRoster.PlayerCopy p){
        if(p.limited()==null)return "unchanged-stock-copy";
        var r=p.limited().prepared().permit().rule();return r.root+":"+r.move+":"+r.charges;
    }
    private static boolean matches(Approval a,GuardianLimitedScenarioPairRoster.ScenarioPlan p){
        try{
            var r=p.reservation();
            var ids=List.of(r.first().player().method_5667(),r.second().player().method_5667(),p.first().lead().mon().getUuid(),p.second().lead().mon().getUuid(),
                p.first().actor().getPokemonList().getFirst().getUuid(),p.second().actor().getPokemonList().getFirst().getUuid(),
                r.guardian().entity().method_5667(),r.guardian().pokemon().getUuid(),r.support().entity().method_5667(),r.support().pokemon().getUuid());
            return a!=null&&a.deployment().equals(p.deployment())&&a.run().equals(r.run())&&a.site().equals(r.site())&&a.scope().equals(p.scope())&&a.stage()==p.stage()&&
                a.ids().equals(ids)&&a.firstMode().equals(mode(p.first()))&&a.secondMode().equals(mode(p.second()))&&
                a.expiry().isAfter(Instant.now())&&!a.expiry().isAfter(r.expires());
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    static Optional<GuardianLimitedScenarioPairDispatch> openReviewed(boolean explicit,GuardianLimitedScenarioPairRoster roster,
        GuardianLimitedScenarioPairRoster.ScenarioPlan plan,GuardianMultiReviewSpool sharedCanonicalRunSpool,byte[] approvalKey,String approvalPin,
        byte[] raw,String mac,byte[] reviewKey,String reviewPin){
        GuardianLimitedScenarioPairDispatch d=null;
        try{
            if(!explicit||roster==null||plan==null||sharedCanonicalRunSpool==null||approvalKey==null||reviewKey==null||
                approvalPin==null||reviewPin==null||reviewKey.length<32||!plan.scope().equals(sharedCanonicalRunSpool.scope())||plan.stage()!=sharedCanonicalRunSpool.stage()||
                approvalPin.equals(reviewPin)||approvalPin.equals(sharedCanonicalRunSpool.keyPin())||reviewPin.equals(sharedCanonicalRunSpool.keyPin())||
                !roster.keyDistinct(plan,approvalPin)||!roster.keyDistinct(plan,reviewPin)||
                !HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(approvalKey)).equals(approvalPin)||
                !HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(reviewKey)).equals(reviewPin)||!roster.dispatchReady(plan))return Optional.empty();
            var a=plan.stage()==null?verify(approvalKey,raw,mac,Instant.now()):verifyLate(approvalKey,raw,mac,Instant.now(),plan.stage());if(!matches(a,plan))return Optional.empty();
            d=new GuardianLimitedScenarioPairDispatch(roster,plan,sharedCanonicalRunSpool,a,reviewKey);
            var ready=d;
            d.subscriptions.add(CobblemonEvents.BATTLE_STARTED_POST.subscribe((Consumer<BattleStartedEvent.Post>)ready::started));
            d.subscriptions.add(CobblemonEvents.BATTLE_ENDED.subscribe((Consumer<BattleEndedEvent>)ready::ended));
            d.subscriptions.add(CobblemonEvents.BATTLE_VICTORY.subscribe((Consumer<BattleVictoryEvent>)ready::victory));
            return Optional.of(d);
        }catch(NoSuchAlgorithmException|RuntimeException|LinkageError denied){if(d!=null)d.close();return Optional.empty();}
    }
    private byte[] envelope(String text)throws IOException{
        byte[] data=text.getBytes(StandardCharsets.US_ASCII);
        return GuardianMultiReviewSpool.envelope(data,GuardianMultiReviewReceipt.mac(reviewKey,data));
    }
    private String identity(){
        return String.join("\n",approval.deployment().toString(),approval.run(),approval.site(),approval.scope().mapGeometry(),approval.scope().manifest(),
            String.join(",",approval.ids().stream().map(UUID::toString).toList()),approval.firstMode(),approval.secondMode())+
            (approval.stage()==null?"":"\n"+String.join("|",approval.stage().code,approval.stage().archive,approval.stage().packset));
    }
    Result dispatch(){
        if(closed||attempted||!matches(approval,plan)||!roster.dispatchReady(plan))return Result.REFUSED;
        attempted=true;boolean called=false;
        try{
            if(!spool.claimScenario(plan.scope(),plan.stage(),approval.run(),envelope((approval.stage()==null?"ORIGINS-LIMITED-SCENARIO-PAIR-DISPATCH-1":"ORIGINS-LIMITED-SCENARIO-PAIR-LATE-STAGE-DISPATCH-1")+"\n"+identity()))||
                !matches(approval,plan)||!roster.dispatchReady(plan))return Result.REFUSED;
            pending=true;called=true;
            var result=BattleRegistry.startBattle(plan.format(),plan.humans(),plan.wilds(),true);
            if(result instanceof SuccessfulBattleStart ok){
                if(battle!=null&&evidence!=null&&ok.getBattle()==battle&&BattleRegistry.getBattle(battle.getBattleId())==battle)return Result.STARTED_REVIEW_CANDIDATE;
                detach();return Result.HOLD_NATIVE_MAY_HAVE_STARTED;
            }
            boolean observed=battle!=null;detach();return observed?Result.HOLD_NATIVE_MAY_HAVE_STARTED:Result.CANCELLED;
        }catch(IOException|RuntimeException|LinkageError denied){detach();return called?Result.HOLD_NATIVE_MAY_HAVE_STARTED:Result.REFUSED;}
        finally{pending=false;}
    }
    private void started(BattleStartedEvent.Post e){
        try{
            if(closed||!pending||e==null||!publisher.current(GuardianEvidence.Phase.START)||!matches(approval,plan))return;
            var b=e.getBattle();
            if(b==null||b.getFormat()!=plan.format()||b.getSide1()!=plan.humans()||b.getSide2()!=plan.wilds())return;
            if(b==battle)return;
            if(battle!=null||!roster.continuing(plan))return;
            var candidate=new GuardianMultiEvidence(roster.isolatedAuthority(plan),plan.scope());
            if(!candidate.bind(e,carrier)||!GuardianMultiHpBoundary.attach(b,candidate)){candidate.retire();return;}
            battle=b;evidence=candidate;
        }catch(RuntimeException|LinkageError denied){detach();}
    }
    private void ended(BattleEndedEvent e){
        try{
            if(closed||e==null||e.getBattle()!=battle||evidence==null||ended||!publisher.current(GuardianEvidence.Phase.END))return;
            if(!matches(approval,plan)||!roster.continuing(plan)||!evidence.ended(e)){detach();return;}ended=true;
        }catch(RuntimeException|LinkageError denied){detach();}
    }
    private void victory(BattleVictoryEvent e){
        try{
            if(closed||e==null||e.getBattle()!=battle||evidence==null||!ended||!publisher.current(GuardianEvidence.Phase.VICTORY)||
                BattleRegistry.getBattle(battle.getBattleId())!=null)return;
            if(!matches(approval,plan)||!roster.continuing(plan)){detach();return;}
            var review=evidence.victory(e).orElse(null);
            if(review!=null&&review.run().equals(approval.run())&&review.scope().equals(plan.scope())&&review.battle().equals(battle.getBattleId())){
                var data=(approval.stage()==null?"ORIGINS-LIMITED-SCENARIO-PAIR-REVIEW-1":"ORIGINS-LIMITED-SCENARIO-PAIR-LATE-STAGE-REVIEW-1")+"\n"+identity()+"\n"+review.battle()+"\n"+review.guardianFaint()+
                    "\n"+review.supportFaint()+"\n"+review.firstMode()+"\n"+review.secondMode()+"\n"+review.observed().getEpochSecond()+
                    "\nreview-only-no-canonical-guardian-receipt";
                spool.publishScenario(plan.scope(),plan.stage(),approval.run(),envelope(data));
            }
            detach();
        }catch(IOException|RuntimeException|LinkageError denied){detach();}
    }
    private void detach(){
        if(battle!=null)GuardianMultiHpBoundary.detach(battle);
        if(evidence!=null)evidence.retire();battle=null;evidence=null;ended=false;
    }
    @Override public void close(){
        if(closed)return;closed=true;detach();
        for(var s:subscriptions)try{s.unsubscribe();}catch(RuntimeException|LinkageError ignored){}
        subscriptions.clear();Arrays.fill(reviewKey,(byte)0);
    }
}
