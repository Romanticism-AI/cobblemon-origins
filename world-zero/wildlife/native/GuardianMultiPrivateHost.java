package origins.nativeproof;

import java.time.Instant;
import java.security.*;
import java.util.*;
import net.minecraft.class_3218;

/** Explicit unregistered join between signed original reservation, exact map
 * and native bridge. Draft signature is not production admission/boss approval:
 * an independent currently reviewed provider is required at every decision. */
final class GuardianMultiPrivateHost implements GuardianMultiSeatAuthority.Upstream,GuardianMultiNativeBridge.Host {
    enum Check { DEPLOYMENT,PREPARED_START,TERMINAL_REVIEW }
    interface IndependentApproval {
        /** Real native access/installed-world scope, specific run, both human
         * channels, both creatures/loadouts and deployment approval. No provider shipped. */
        boolean reviewed(Check phase,GuardianMultiEvidence.Reservation exact,GuardianMultiArena.Scope scope);
        boolean linked(GuardianMultiEvidence.Reservation exact,GuardianMultiRoster.Lead lead);
        boolean scopeCurrent(class_3218 world,GuardianMultiArena.Scope scope);
        String approvalKeyPin();
        String installationKeyPin();
    }
    private final GuardianMultiArena arena;
    private final GuardianMultiEvidence.Reservation reservation;
    private final IndependentApproval approval;
    private final byte[] key,payload;
    private final String mac,reviewKeyPin;
    private final GuardianMultiSignedDraft.Draft pinned;
    private GuardianMultiSession ownedSession;
    private GuardianMultiPrivateHost(GuardianMultiArena arena,GuardianMultiEvidence.Reservation reservation,
            IndependentApproval approval,byte[] key,byte[] payload,String mac,String reviewKeyPin,GuardianMultiSignedDraft.Draft pinned){
        this.arena=arena;this.reservation=reservation;this.approval=approval;
        this.key=key.clone();this.payload=payload.clone();this.mac=mac;this.reviewKeyPin=reviewKeyPin;this.pinned=pinned;
    }
    static boolean independentPins(byte[] draftKey,String draftPin,String reviewPin){
        if(draftKey==null||draftKey.length<32||draftPin==null||reviewPin==null||!draftPin.matches("[a-f0-9]{64}")
            ||!reviewPin.matches("[a-f0-9]{64}")||draftPin.equals(reviewPin))return false;
        try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(draftKey)).equals(draftPin);}
        catch(NoSuchAlgorithmException denied){return false;}
    }
    /** The signed packet must be immutable, exact scope and native identity,
     * but supplying it still does not install native approval or subscriptions. */
    static Optional<GuardianMultiPrivateHost> reviewedCandidateOnly(boolean explicit,GuardianMultiArena arena,
        GuardianMultiEvidence.Reservation reservation,IndependentApproval approval,byte[] key,byte[] payload,String mac,
        String draftKeyPin,String reviewKeyPin){
        if(!explicit||arena==null||arena.scope().equals(GuardianMultiArena.STAGE33_PAIR)||reservation==null||reservation.world()==null||!(approval instanceof GuardianMultiApprovalProvider operator)||payload==null
            ||!independentPins(key,draftKeyPin,reviewKeyPin)||approval.approvalKeyPin()==null
            ||!approval.approvalKeyPin().matches("[a-f0-9]{64}")||approval.approvalKeyPin().equals(draftKeyPin)
            ||approval.approvalKeyPin().equals(reviewKeyPin)||approval.installationKeyPin()==null
            ||!approval.installationKeyPin().matches("[a-f0-9]{64}")||Set.of(draftKeyPin,reviewKeyPin,approval.approvalKeyPin())
                .contains(approval.installationKeyPin()))return Optional.empty();
        try{
            var now=Instant.now();long t=reservation.world().method_8510();
            if(t<0||t>Integer.MAX_VALUE||!reservation.world().method_8503().method_18854())return Optional.empty();
            var draft=decode(arena,key,payload,mac,now,(int)t).orElse(null);
            if(draft==null||!GuardianMultiSignedDraft.matches(draft,reservation)||!draft.scope().equals(arena.scope())||!operator.approvedDraft(draft)||!operator.acceptsReviewKey(reviewKeyPin)
                ||!approval.scopeCurrent(reservation.world(),arena.scope())
                ||!approval.reviewed(Check.DEPLOYMENT,reservation,arena.scope()))return Optional.empty();
            return Optional.of(new GuardianMultiPrivateHost(arena,reservation,approval,key,payload,mac,reviewKeyPin,draft));
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    private static Optional<GuardianMultiSignedDraft.Draft> decode(GuardianMultiArena arena,byte[] key,byte[] raw,String mac,Instant now,int tick){
        return arena.scope().equals(GuardianMultiArena.ROOM_ONLY)?GuardianMultiSignedDraft.verify(key,raw,mac,now,tick)
            :GuardianMultiSignedDraft.verifyFull(key,raw,mac,now,tick,arena);
    }
    private boolean current(Check phase){
        try{
            var w=reservation.world();long t=w.method_8510();
            return t>=0&&t<=Integer.MAX_VALUE&&w.method_8503().method_18854()
                &&approval.scopeCurrent(w,arena.scope())&&approval.reviewed(phase,reservation,arena.scope())
                &&decode(arena,key,payload,mac,Instant.now(),(int)t).filter(pinned::equals).isPresent()
                &&approval instanceof GuardianMultiApprovalProvider operator&&operator.approvedDraft(pinned)&&operator.acceptsReviewKey(reviewKeyPin)
                &&GuardianMultiSignedDraft.matches(pinned,reservation);
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    boolean deploymentCurrent(){
        try{return world().method_8503().method_18854()&&approval.scopeCurrent(world(),scope());}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    boolean sameDeployment(GuardianMultiPrivateHost other){
        return other!=null&&world()==other.world()&&scope().equals(other.scope())
            &&reviewKeyPin.equals(other.reviewKeyPin)&&approval==other.approval;
    }
    String run(){return reservation.run();}
    GuardianMultiLateInstalledWorldTrust.Stage lateStage(){return approval instanceof GuardianMultiApprovalProvider operator?operator.stage():null;}
    @Override public class_3218 world(){return reservation.world();}
    @Override public GuardianMultiArena.Scope scope(){return arena.scope();}
    @Override public String reviewKeyPin(){return reviewKeyPin;}
    @Override public boolean openReviewed(){return current(Check.DEPLOYMENT);}
    @Override public Optional<GuardianMultiSeatAuthority.Ticket> current(GuardianMultiEvidence.Reservation exact){
        return exact==reservation&&current(Check.DEPLOYMENT)?Optional.of(pinned.ticket()):Optional.empty();
    }
    @Override public Optional<GuardianMultiArena.Scope> geometryScope(GuardianMultiEvidence.Reservation exact){
        return exact==reservation&&current(Check.DEPLOYMENT)?Optional.of(arena.scope()):Optional.empty();
    }
    @Override public boolean arena(GuardianMultiEvidence.Reservation exact,GuardianMultiSeatAuthority.Ticket ticket){
        // Actual block/position phase checks remain inside GuardianMultiSession.
        return exact==reservation&&pinned.ticket().equals(ticket)&&current(Check.DEPLOYMENT);
    }
    @Override public boolean linkedRoot(GuardianMultiEvidence.Reservation exact,GuardianMultiRoster.Lead lead){
        try{return exact==reservation&&current(Check.DEPLOYMENT)&&GuardianMultiSignedDraft.lead(pinned,exact,lead)
            &&approval.linked(exact,lead)&&current(Check.DEPLOYMENT);}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    @Override public boolean allowStart(GuardianMultiRoster.Prepared plan){
        try{return plan!=null&&plan.reservation()==reservation&&current(Check.PREPARED_START)
            &&linkedRoot(reservation,plan.first())&&linkedRoot(reservation,plan.second())
            &&current(Check.PREPARED_START);}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    @Override public boolean allowReview(GuardianMultiEvidence.Reservation exact,GuardianMultiEvidence.Review review){
        try{return exact==reservation&&review!=null&&current(Check.TERMINAL_REVIEW)
            &&review.scope().equals(arena.scope())&&review.site().equals(pinned.site())&&review.run().equals(pinned.run())
            &&review.first().equals(pinned.first())&&review.second().equals(pinned.second())
            &&review.guardianEntity().equals(pinned.guardianEntity())&&review.guardian().equals(pinned.guardian())
            &&review.supportEntity().equals(pinned.supportEntity())&&review.support().equals(pinned.support())
            &&!review.observed().isBefore(pinned.opened())&&review.observed().isBefore(pinned.expires())
            &&current(Check.TERMINAL_REVIEW);}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    /** Explicit checked session construction; no event or native action. */
    Optional<GuardianMultiSession> newSession(){
        if(!openReviewed())return Optional.empty();
        if(ownedSession==null)ownedSession=new GuardianMultiSession(reservation,arena,this);
        return Optional.of(ownedSession);
    }
    boolean owns(GuardianMultiSession candidate){return candidate!=null&&candidate==ownedSession;}
}
