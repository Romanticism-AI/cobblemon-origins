package origins.nativeproof;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import java.util.UUID;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
/** Explicit stage33 exact native battle custody plus bounded immutable proof worker. */
public final class FiftyBattleWorkerHost implements FiftyNativeBattleBridge.Host{
 private final FiftyNativeBattleBridge.Host authority;private final FiftySpawnReceiptWorker worker;
 public FiftyBattleWorkerHost(FiftyNativeBattleBridge.Host authority,FiftySpawnReceiptWorker worker){if(authority==null||worker==null)throw new IllegalArgumentException("exact independent battle custody and worker required");this.authority=authority;this.worker=worker;}
 @Override public FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return authority.independentlyReviewedScope(s,w);}
 @Override public boolean independentNoHistoricalOrPilotAuthority(MinecraftServer s,class_3218 w){return !worker.failed()&&authority.independentNoHistoricalOrPilotAuthority(s,w);}
 @Override public FiftyRegionalAdmission.StageReview currentStageReview(MinecraftServer s,class_3218 w,long t){return authority.currentStageReview(s,w,t);}
 @Override public byte[] stageReviewTag(FiftyRegionalAdmission.StageReview r){return authority.stageReviewTag(r);}
 @Override public boolean durableRegionalEngagement(MinecraftServer s,class_3218 w,FiftyNativeBattleBridge.Seat seat,UUID battle,long t){return authority.durableRegionalEngagement(s,w,seat,battle,t);}
 @Override public FiftyNativeBattleBridge.Seat currentReservation(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity e,PokemonBattle b,long t){return authority.currentReservation(s,w,a,e,b,t);}
 @Override public void observedStart(FiftyNativeBattleBridge.Started x){if(!worker.submitStarted(x))throw new IllegalStateException("native start queue refused");}
 @Override public boolean durableAcceptedBattle(MinecraftServer s,class_3218 w,FiftyNativeBattleBridge.Started x,long t){return worker.durableStarted(x);}
 @Override public void observedTerminal(FiftyNativeBattleBridge.Terminal x){if(!worker.submitTerminal(x))throw new IllegalStateException("native terminal queue refused");}
 @Override public void observedSurvived(FiftyNativeBattleBridge.Survived x){if(!worker.submitSurvived(x))throw new IllegalStateException("native survivor queue refused");}
 @Override public boolean durableTerminalRecorded(MinecraftServer s,class_3218 w,FiftyNativeBattleBridge.Terminal x,long t){if(!worker.durableTerminal(x))return false;worker.finishBattle(x.started(),x);return true;}
 @Override public boolean durableSurvivedRecorded(MinecraftServer s,class_3218 w,FiftyNativeBattleBridge.Survived x,long t){if(!worker.durableSurvived(x))return false;worker.finishBattle(x.started(),x);return true;}
}
