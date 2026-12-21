package origins.nativeproof;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
/** Explicit composition of independently approved stage/region authority and
 * bounded proof worker. No native data is handed to the off-thread worker. */
public final class FiftySpawnWorkerHost implements FiftyManagedSpawnHost.Host {
 private final FiftyManagedSpawnHost.Host authority;private final FiftySpawnReceiptWorker worker;
 public FiftySpawnWorkerHost(FiftyManagedSpawnHost.Host authority,FiftySpawnReceiptWorker worker){if(authority==null||worker==null)throw new IllegalArgumentException("independent stage/region authority and worker required");this.authority=authority;this.worker=worker;}
 @Override public FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return authority.independentlyReviewedScope(s,w);}
 @Override public boolean noLegacyOrPilotNativeAuthority(MinecraftServer s,class_3218 w){return !worker.failed()&&authority.noLegacyOrPilotNativeAuthority(s,w);}
 @Override public FiftyRegionalAdmission.StageReview currentStageReview(MinecraftServer s,class_3218 w,long t){return authority.currentStageReview(s,w,t);}
 @Override public byte[] stageReviewTag(FiftyRegionalAdmission.StageReview r){return authority.stageReviewTag(r);}
 @Override public long exactNextGeneration(MinecraftServer s,class_3218 w,String slot,long t){return authority.exactNextGeneration(s,w,slot,t);}
 @Override public FiftyRegionalAdmission.Gate currentGate(MinecraftServer s,class_3218 w,class_3222 a,String slot,long gen,long t){return authority.currentGate(s,w,a,slot,gen,t);}
 @Override public void observedPrepared(FiftyManagedSpawnHost.Prepared p){if(!worker.submitPrepared(p))throw new IllegalStateException("bounded native prepare queue refused");}
 @Override public boolean durablePrepared(MinecraftServer s,class_3218 w,FiftyManagedSpawnHost.Prepared p,long t){return worker.durablePrepared(p);}
 @Override public void observedBound(FiftyManagedSpawnHost.Bound b){if(!worker.submitBound(b))throw new IllegalStateException("bounded native B queue refused");}
 @Override public boolean durableBound(MinecraftServer s,class_3218 w,FiftyManagedSpawnHost.Bound b,long t){if(!worker.durableBound(b))return false;worker.forget(b);worker.forget(b.prepared());return true;}
 @Override public boolean durablePriorRetired(MinecraftServer s,class_3218 w,FiftyManagedSpawnHost.Bound b,long t){return authority.durablePriorRetired(s,w,b,t);}
 @Override public void uncertain(FiftyManagedSpawnHost.Prepared p){worker.forget(p);authority.uncertain(p);}
}
