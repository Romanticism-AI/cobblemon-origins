package origins.nativeproof;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
/** Explicit independent managed-seat/read authority plus immutable stage33 worker. */
public final class FiftyChallengeWorkerHost implements FiftyFirstEngagementHost.Host{
 private final FiftyFirstEngagementHost.Host authority;private final FiftySpawnReceiptWorker worker;
 public FiftyChallengeWorkerHost(FiftyFirstEngagementHost.Host authority,FiftySpawnReceiptWorker worker){if(authority==null||worker==null)throw new IllegalArgumentException("exact independent managed authority and worker required");this.authority=authority;this.worker=worker;}
 @Override public FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return authority.independentlyReviewedScope(s,w);}
 @Override public boolean noLegacyOrPilotNativeAuthority(MinecraftServer s,class_3218 w){return !worker.failed()&&authority.noLegacyOrPilotNativeAuthority(s,w);}
 @Override public FiftyRegionalAdmission.StageReview currentStageReview(MinecraftServer s,class_3218 w,long t){return authority.currentStageReview(s,w,t);}
 @Override public byte[] stageReviewTag(FiftyRegionalAdmission.StageReview r){return authority.stageReviewTag(r);}
 @Override public FiftyFirstEngagementHost.ManagedSeat managed(MinecraftServer s,class_3218 w,PokemonEntity e,long t){return authority.managed(s,w,e,t);}
 @Override public boolean durableBoundOriginal(MinecraftServer s,class_3218 w,FiftyFirstEngagementHost.ManagedSeat p,long t){return authority.durableBoundOriginal(s,w,p,t);}
 @Override public FiftyRegionalAdmission.Gate currentGate(MinecraftServer s,class_3218 w,class_3222 a,String slot,long gen,long t){return authority.currentGate(s,w,a,slot,gen,t);}
 @Override public void observedReservation(FiftyFirstEngagementHost.Claim c){if(!worker.submitClaim(c))throw new IllegalStateException("native claim queue refused");}
 @Override public boolean durableReservation(MinecraftServer s,class_3218 w,FiftyFirstEngagementHost.Claim c,long t){return worker.durableClaim(c);}
 @Override public boolean acceptedBattleRecorded(MinecraftServer s,class_3218 w,FiftyFirstEngagementHost.Claim c,long t){if(!worker.acceptedClaim(c))return false;worker.forget(c);return true;}
 @Override public boolean nativeChallengeRejected(MinecraftServer s,class_3218 w,FiftyFirstEngagementHost.Claim c,long t){return authority.nativeChallengeRejected(s,w,c,t);}
 @Override public void observedExpired(FiftyFirstEngagementHost.Expired i){if(!worker.submitExpired(i))throw new IllegalStateException("native idle queue refused");}
 @Override public boolean expiredReleaseRecorded(MinecraftServer s,class_3218 w,FiftyFirstEngagementHost.Expired i,long t){if(!worker.durableExpired(i))return false;worker.forget(i);worker.forget(i.claim());return true;}
 @Override public void retainedUncertain(FiftyFirstEngagementHost.Claim c){worker.forget(c);authority.retainedUncertain(c);}
}
