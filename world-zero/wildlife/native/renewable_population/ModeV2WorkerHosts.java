package origins.nativeproof;

import java.util.Objects;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;

/** Explicit optional source adapters. Subclass must still implement all
 * independent world, current actor/region, native reservation and retirement
 * authorities; inherited defaults remain deny-only. No registration. */
public final class ModeV2WorkerHosts {
 private ModeV2WorkerHosts(){}
 private static void offered(boolean ok){if(!ok)throw new IllegalStateException("exact mode V2 receipt not accepted for transport");}
 public abstract static class OrdinarySpawn implements ModeOrdinarySpawnHost.Host{
  protected final ModeV2ReceiptWorker worker;
  protected OrdinarySpawn(ModeV2ReceiptWorker w){worker=Objects.requireNonNull(w);}
  @Override public final void observedPrepared(ModeOrdinarySpawnHost.Prepared p){offered(worker.submitPrepared(p));}
  @Override public final void observedBound(ModeOrdinarySpawnHost.Bound b){offered(worker.submitBound(b));}
  @Override public final ModeOrdinarySpawnAck.Seal preparedAck(MinecraftServer s,class_3218 w,ModeOrdinarySpawnHost.Prepared p,long t){return worker.durablePrepared(p);}
  @Override public final ModeOrdinarySpawnAck.Seal boundAck(MinecraftServer s,class_3218 w,ModeOrdinarySpawnHost.Bound b,long t){return worker.durableBound(b);}
  @Override public final void retired(ModeOrdinarySpawnHost.Prepared p,ModeOrdinarySpawnHost.Bound b){worker.retiredGeneration(p.receiptFields());}
 }
 public abstract static class CaptureSpawn implements ModeCaptureSpawnHost.Host {
  protected final ModeV2ReceiptWorker worker;
  protected CaptureSpawn(ModeV2ReceiptWorker w){worker=Objects.requireNonNull(w);}
  @Override public final void observedPrepared(ModeCaptureSpawnHost.Prepared p){offered(worker.submitPrepared(p));}
  @Override public final void observedBound(ModeCaptureSpawnHost.Bound b){offered(worker.submitBound(b));}
  @Override public final ModeCaptureSpawnProof.AckSeal preparedAck(MinecraftServer s,class_3218 w,ModeCaptureSpawnHost.Prepared p,long t){return worker.durablePrepared(p);}
  @Override public final ModeCaptureSpawnProof.AckSeal boundAck(MinecraftServer s,class_3218 w,ModeCaptureSpawnHost.Bound b,long t){return worker.durableBound(b);}
  @Override public final void outcome(ModeCaptureNativeObserver.Token token){offered(worker.submitCapture(token));}
  @Override public final void missedPickup(ModeCaptureNativeObserver.MissToken token){offered(worker.submitMiss(token));}
  @Override public final void observedFailedRemoval(ModeCaptureNativeObserver.RemovalToken token){offered(worker.submitRemoval(token));}
  @Override public final void observedMissRemoval(ModeCaptureNativeObserver.MissRemovalToken token){offered(worker.submitMissRemoval(token));}
  @Override public final void observedOnlineStore(ModeCaptureOnlineStoreWitness.Token token){offered(worker.submitOnlineStore(token));}
  @Override public final void retired(ModeCaptureSpawnHost.Prepared p,ModeCaptureSpawnHost.Bound b){worker.retiredGeneration(p.receiptFields());}
 }
 public abstract static class CaptureStockSpawn extends CaptureSpawn {
  protected CaptureStockSpawn(ModeV2ReceiptWorker worker){super(worker);}
  @Override public final void observedPaidDebit(ModeCaptureNativeObserver.PaidDebitToken token){offered(worker.submitPaidDebit(token));}
 }
 public abstract static class OrdinaryEngagement implements ModeOrdinaryFirstEngagementHost.Host {
  protected final ModeV2ReceiptWorker worker;
  protected OrdinaryEngagement(ModeV2ReceiptWorker w){worker=Objects.requireNonNull(w);}
  @Override public final void observedReservation(ModeOrdinaryFirstEngagementHost.Claim c){offered(worker.submitClaim(c));}
  @Override public final boolean durableReservation(MinecraftServer s,class_3218 w,ModeOrdinaryFirstEngagementHost.Claim c,long t){return worker.durableClaim(c);}
  @Override public final boolean acceptedBattleRecorded(MinecraftServer s,class_3218 w,ModeOrdinaryFirstEngagementHost.Claim c,long t){return worker.acceptedClaim(c);}
  @Override public final void observedExpired(ModeOrdinaryFirstEngagementHost.Expired e){offered(worker.submitExpired(e));}
  @Override public final boolean expiredReleaseRecorded(MinecraftServer s,class_3218 w,ModeOrdinaryFirstEngagementHost.Expired e,long t){if(!worker.durableExpired(e))return false;worker.forget(e.claim());worker.forget(e);return true;}
 }
 public abstract static class OrdinaryBattle implements ModeOrdinaryNativeBattleBridge.Host {
  protected final ModeV2ReceiptWorker worker;
  protected OrdinaryBattle(ModeV2ReceiptWorker w){worker=Objects.requireNonNull(w);}
  @Override public final void observedStart(ModeOrdinaryNativeBattleBridge.Started x){offered(worker.submitStarted(x));}
  @Override public final void observedTerminal(ModeOrdinaryNativeBattleBridge.Terminal x){offered(worker.submitTerminal(x));}
  @Override public final void observedSurvived(ModeOrdinaryNativeBattleBridge.Survived x){offered(worker.submitSurvived(x));}
  @Override public final boolean durableAcceptedBattle(MinecraftServer s,class_3218 w,ModeOrdinaryNativeBattleBridge.Started x,long t){return worker.durableStarted(x);}
  @Override public final boolean durableTerminalRecorded(MinecraftServer s,class_3218 w,ModeOrdinaryNativeBattleBridge.Terminal x,long t){if(!worker.durableTerminal(x))return false;worker.finishBattle(x.started(),x);return true;}
  @Override public final boolean durableSurvivedRecorded(MinecraftServer s,class_3218 w,ModeOrdinaryNativeBattleBridge.Survived x,long t){if(!worker.durableSurvived(x))return false;worker.finishBattle(x.started(),x);return true;}
 }
 public abstract static class CaptureRestart implements ModeCaptureNativeRestartReadback.Host {
  protected final ModeV2ReceiptWorker worker;
  protected CaptureRestart(ModeV2ReceiptWorker w){worker=Objects.requireNonNull(w);}
  @Override public final void observedRestart(ModeCaptureNativeRestartReadback.Token token){offered(worker.submitRestart(token));}
 }
 public abstract static class CaptureSave implements ModeCaptureNativeSaveBoundary.Host {
  protected final ModeV2ReceiptWorker worker;
  protected CaptureSave(ModeV2ReceiptWorker w){worker=Objects.requireNonNull(w);}
  @Override public final void observedFlush(ModeCaptureNativeSaveBoundary.FlushToken token){offered(worker.submitCaptureFlush(token));}
 }
 public abstract static class OrdinarySave implements ModeOrdinaryNativeSaveBoundary.Host {
  protected final ModeV2ReceiptWorker worker;
  protected OrdinarySave(ModeV2ReceiptWorker w){worker=Objects.requireNonNull(w);}
  @Override public final void observedFlush(ModeOrdinaryNativeSaveBoundary.FlushToken token){offered(worker.submitFlush(token));}
 }
}
