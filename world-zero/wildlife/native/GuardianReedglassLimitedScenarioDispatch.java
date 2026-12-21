package origins.nativeproof;

import com.cobblemon.mod.common.battles.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.security.*;
import java.time.Instant;
import java.util.*;

/** Separate dormant stock singles F003 finite scenario. Shares canonical
 * solo run burn, never canonical receipt or native XP. */
final class GuardianReedglassLimitedScenarioDispatch implements AutoCloseable {
    static final String FORMAT="ORIGINS-REEDGLASS-LIMITED-SOLO-SCENARIO-APPROVAL-1";
    static final String LATE_FORMAT="ORIGINS-REEDGLASS-LIMITED-SOLO-SCENARIO-LATE-STAGE-APPROVAL-1";
    enum Result { REFUSED,CANCELLED,STARTED_REVIEW_CANDIDATE,HOLD_NATIVE_MAY_HAVE_STARTED }
    record Approval(UUID deployment,String run,String map,String manifest,List<UUID> ids,Instant expiry,String reviewKeyPin,GuardianMultiLateInstalledWorldTrust.Stage stage){}
    private final GuardianReedglassSoloRoster roster;
    private final GuardianReedglassSoloRoster.LimitedScenarioPlan plan;
    private final Path root;
    private final byte[] reviewKey;
    private final Approval approval;
    private AutoCloseable subscription;
    private boolean closed,attempted,pending,seenStart;
    private UUID battle;
    private GuardianSoloDamageEvidence damage;
    private long dispatchEpoch=-1,dispatchTick=-1;
    private GuardianReedglassLimitedScenarioDispatch(GuardianReedglassSoloRoster r,GuardianReedglassSoloRoster.LimitedScenarioPlan p,Path root,byte[] key,Approval a){
        roster=r;plan=p;this.root=root;reviewKey=key.clone();approval=a;
    }
    private static UUID id(String s){var u=UUID.fromString(s);if(!u.toString().equals(s)||u.equals(new UUID(0,0)))throw new IllegalArgumentException();return u;}
    static Approval verify(byte[] key,byte[] raw,String mac,Instant now,GuardianMultiLateInstalledWorldTrust.Stage stage){
        try{
            if(key==null||key.length<32||raw==null||raw.length>4096||mac==null||!mac.matches("[a-f0-9]{64}")||now==null||
                !MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            var v=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            var map=stage==null?GuardianReedglassSoloRoster.MAP:GuardianReedglassSoloRoster.LATE_MAP;
            var manifest=stage==null?GuardianReedglassSoloRoster.PIN:GuardianReedglassSoloRoster.LATE_PIN;
            if(stage==null&&(v.length!=14||!v[0].equals(FORMAT)||!v[13].equals("explicit-clone-solo-no-native-xp-no-reward")))return null;
            if(stage!=null&&(v.length!=17||!v[0].equals(LATE_FORMAT)||!v[13].equals("explicit-clone-solo-exact-stage-no-native-xp-no-reward")||
                !v[14].equals(stage.code)||!v[15].equals(stage.archive)||!v[16].equals(stage.packset)))return null;
            if(!v[2].matches("[a-f0-9]{32}")||!v[3].equals(map)||!v[4].equals(manifest)||!v[10].equals("F003:tackle:5")||
                !v[11].matches("[1-9][0-9]{0,10}")||!v[12].matches("[a-f0-9]{64}"))return null;
            var ids=new ArrayList<UUID>();for(int i=5;i<=9;i++)ids.add(id(v[i]));var dep=id(v[1]);var exp=Instant.ofEpochSecond(Long.parseLong(v[11]));
            if(new HashSet<>(ids).size()!=5||ids.contains(dep)||!exp.isAfter(now)||exp.isAfter(now.plusSeconds(900)))return null;
            return new Approval(dep,v[2],map,manifest,List.copyOf(ids),exp,v[12],stage);
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    private static boolean matches(Approval a,GuardianReedglassSoloRoster.LimitedScenarioPlan p){
        try{
            var k=p.permit();var ids=List.of(k.player(),k.lead(),p.scenario().copy().clonePokemon().getUuid(),k.guardianEntity(),k.guardian());
            return a!=null&&a.deployment().equals(k.deployment())&&a.run().equals(k.run())&&a.map().equals(k.map())&&a.manifest().equals(k.manifest())&&
                a.ids().equals(ids)&&a.stage()==k.stage()&&a.expiry().isAfter(Instant.now())&&!a.expiry().isAfter(k.expires())&&
                !a.expiry().isAfter(p.scenario().permit().expires());
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    static Optional<GuardianReedglassLimitedScenarioDispatch> openReviewed(boolean explicit,GuardianReedglassSoloRoster roster,
        GuardianReedglassSoloRoster.LimitedScenarioPlan plan,Path root,byte[] approvalKey,String approvalPin,byte[] raw,String mac,byte[] reviewKey,String reviewPin){
        GuardianReedglassLimitedScenarioDispatch d=null;
        try{
            if(!explicit||roster==null||plan==null||approvalKey==null||reviewKey==null||reviewKey.length<32||
                approvalPin==null||reviewPin==null||approvalPin.equals(reviewPin)||!roster.scenarioKeyDistinct(plan,approvalPin)||
                !roster.scenarioKeyDistinct(plan,reviewPin)||!GuardianReedglassSoloDispatch.privateRoot(root)||!roster.scenarioReady(plan)||
                !HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(approvalKey)).equals(approvalPin)||
                !HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(reviewKey)).equals(reviewPin))return Optional.empty();
            var a=verify(approvalKey,raw,mac,Instant.now(),plan.permit().stage());
            if(!matches(a,plan)||!a.reviewKeyPin().equals(reviewPin))return Optional.empty();
            d=new GuardianReedglassLimitedScenarioDispatch(roster,plan,root,reviewKey,a);
            d.subscription=GuardianEvidence.openPrivateObservation(d.policy(),GuardianReedglassLimitedScenarioDispatch.class.getClassLoader(),d::review);
            return Optional.of(d);
        }catch(IOException|NoSuchAlgorithmException|ReflectiveOperationException|RuntimeException|LinkageError denied){
            if(d!=null)d.close();return Optional.empty();
        }
    }
    private String identity(){
        return String.join("\n",approval.deployment().toString(),approval.run(),approval.map(),approval.manifest(),
            String.join(",",approval.ids().stream().map(UUID::toString).toList()),"F003:tackle:5")+
            (approval.stage()==null?"":"\n"+String.join("|",approval.stage().code,approval.stage().archive,approval.stage().packset));
    }
    private byte[] signed(String data){var raw=data.getBytes(StandardCharsets.US_ASCII);return (data+"\n"+GuardianMultiReviewReceipt.mac(reviewKey,raw)+"\n").getBytes(StandardCharsets.US_ASCII);}
    Result dispatch(){
        if(closed||attempted||!matches(approval,plan)||!roster.scenarioReady(plan))return Result.REFUSED;
        attempted=true;boolean called=false;
        try{
            var domain=approval.stage()==null?"ORIGINS-REEDGLASS-LIMITED-SOLO-SCENARIO-DISPATCH-1":"ORIGINS-REEDGLASS-LIMITED-SOLO-SCENARIO-LATE-STAGE-DISPATCH-1";
            dispatchEpoch=Instant.now().getEpochSecond();dispatchTick=roster.world().method_8510();
            if(dispatchEpoch<=0||dispatchTick<0||dispatchEpoch>=approval.expiry().getEpochSecond()||
                !GuardianReedglassSoloDispatch.fresh(root,approval.run(),".dispatch",signed(domain+"\n"+identity()+"\n"+approval.expiry().getEpochSecond()+"\n"+dispatchEpoch+"\n"+dispatchTick))||
                !matches(approval,plan)||!roster.scenarioReady(plan))return Result.REFUSED;
            pending=true;called=true;
            var result=BattleRegistry.startBattle(plan.format(),plan.human(),plan.wild(),true);
            if(result instanceof SuccessfulBattleStart ok){
                var b=ok.getBattle();
                if(seenStart&&BattleRegistry.getBattle(b.getBattleId())==b&&b.getFormat()==plan.format()&&b.getSide1()==plan.human()&&b.getSide2()==plan.wild()){
                    battle=b.getBattleId();damage=GuardianSoloDamageEvidence.attach(b,plan.human(),plan.wild());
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
                if(!serverThread()||!pending||seenStart||start==null||!matches(approval,plan)||!roster.scenarioCurrent(plan)||
                    !plan.binding().guardian().equals(start.guardian())||!plan.binding().pokemon().equals(start.pokemon())||
                    !plan.binding().enrolled().equals(start.participants())||!start.matches(plan.guardian().entity(),roster.world())||
                    GuardianLoadoutObservation.inspect("reedglass",plan.guardian().pokemon())!=GuardianLoadoutObservation.Result.MATCH)return Optional.empty();
                seenStart=true;return Optional.of(plan.binding());
            }
            @Override public Optional<GuardianEvidence.Binding> lookup(UUID g,UUID p){
                return serverThread()&&seenStart&&battle!=null&&matches(approval,plan)&&roster.scenarioCurrent(plan)&&
                    plan.binding().guardian().equals(g)&&plan.binding().pokemon().equals(p)?Optional.of(plan.binding()):Optional.empty();
            }
            @Override public boolean eligible(GuardianEvidence.Binding b,UUID player){
                return serverThread()&&b.equals(plan.binding())&&plan.binding().enrolled().equals(Set.of(player))&&matches(approval,plan)&&roster.scenarioCurrent(plan);
            }
            @Override public void submit(GuardianEvidence.Binding ignored,GuardianEvidence.Proof proof){throw new IllegalStateException("scenario direct receipt disabled");}
        };
    }
    private void review(GuardianEvidence.NativeVictoryObservation v){
        if(closed||battle==null||v==null||!battle.equals(v.battle()))return;
        try{
        if(damage==null||damage.total()<=0||!plan.binding().equals(v.binding())||
            v.world()!=roster.world()||!matches(approval,plan)||!roster.scenarioCurrent(plan)||
            dispatchEpoch<=0||dispatchTick<0||v.worldTick()<dispatchTick||v.proof().observedAt().getEpochSecond()<dispatchEpoch||
            v.proof().observedAt().getEpochSecond()>=approval.expiry().getEpochSecond()||
            !v.proof().actor().equals(plan.permit().player())||!v.proof().participants().equals(plan.binding().enrolled()))return;
        var seat=v.seats().get(plan.permit().player());
        if(seat==null||seat.nativePlayer()!=plan.player()||seat.connection()!=plan.session())return;
        var domain=approval.stage()==null?"ORIGINS-REEDGLASS-LIMITED-SOLO-SCENARIO-REVIEW-1":"ORIGINS-REEDGLASS-LIMITED-SOLO-SCENARIO-LATE-STAGE-REVIEW-1";
        try{GuardianReedglassSoloDispatch.freshScenarioReview(root,approval.run(),signed(domain+"\n"+identity()+"\n"+battle+"\n"+v.worldTick()+"\n"+
            v.proof().observedAt().getEpochSecond()+"\n"+damage.total()+"\nreview-only-no-canonical-guardian-receipt"));}
        catch(IOException|RuntimeException denied){}
        }finally{close();}
    }
    @Override public void close(){
        if(closed)return;closed=true;if(damage!=null)damage.close();if(subscription!=null)try{subscription.close();}catch(Exception ignored){}Arrays.fill(reviewKey,(byte)0);
    }
}
