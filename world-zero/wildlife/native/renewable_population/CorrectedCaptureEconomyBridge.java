package origins.nativeproof;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import origins.workshop.CorrectedProfessionEconomyUnit;
/** Direct, same-composition CAPTURE/PROFESSION_ECONOMY join. No caller can
 * mint a stock token, and a captured/missed original never debits a second
 * independent lane. The external source supplies only its immutable plan. */
public final class CorrectedCaptureEconomyBridge {
 public interface Source {
  CorrectedCaptureThrowReady currentThrowReady(CorrectedCaptureNativeObserver.Seat seat,class_3222 actor,long tick);
  CorrectedCaptureReturnAuthorization currentReturnReady(CorrectedCaptureNativeObserver.Seat seat,class_3222 actor,class_1542 actual,long tick);
 }
 public record ReturnPlan(CorrectedOwnerPermit.Plan plan,String priorStockReceiptSha) {}
 private record Claim(CorrectedCaptureNativeObserver.Seat seat,class_3222 actor,boolean returned,CorrectedNativeOwnerFence.WriteToken token){}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;
 private final CorrectedWoodlandRuntimeComposition.Token active;private final CorrectedProfessionEconomyUnit economy;private final Source source;
 private final Map<UUID,Claim> claims=new HashMap<>();
 public CorrectedCaptureEconomyBridge(MinecraftServer server,class_3218 world,CorrectedNativeOwnerFence fence,CorrectedWoodlandRuntimeComposition.Token active,CorrectedProfessionEconomyUnit economy,Source source){
  this.server=Objects.requireNonNull(server);this.world=Objects.requireNonNull(world);this.fence=Objects.requireNonNull(fence);this.active=Objects.requireNonNull(active);this.economy=Objects.requireNonNull(economy);this.source=Objects.requireNonNull(source);
 }
 private boolean current(class_3222 actor,CorrectedCaptureNativeObserver.Seat seat,long tick){
  return server.method_18854()&&world.method_8503()==server&&active.current(server,fence.scope())&&actor!=null&&seat!=null&&economy.actorReady(actor,active)&&seat.valid()&&actor.method_37908()==world&&actor.method_5667().equals(seat.actor())&&tick==world.method_8510()&&seat.scope().world().equals(fence.scope().world())&&seat.scope().deployment().equals(fence.scope().deployment())&&seat.scope().archive().equals(fence.scope().geometry())&&seat.scope().stage().equals(fence.scope().stage())&&seat.scope().packset().equals(fence.scope().packset());
 }
 static boolean joins(CorrectedCaptureNativeObserver.Seat seat,CorrectedOwnerPermit.Plan p,boolean returned,long tick){
  if(seat==null||!seat.valid()||p==null||p.nonce()==null)return false;
  var s=seat.scope();return s.stage().equals(p.stage())&&s.archive().equals(p.geometry())&&s.packset().equals(p.packset())&&s.world().equals(p.world())&&s.deployment().equals(p.deployment())&&seat.actor().equals(p.owner())&&seat.session().equals(p.session())&&"CAPTURE_STOCK".equals(p.lane())&&p.revision()>0&&p.observed()<=tick&&tick<=p.expires()&&p.expires()-p.observed()<=80&&FiftyRegionalAdmission.digest(p.intent())&&(returned?!List.of(seat.actor(),seat.session(),seat.entity(),seat.pokemon(),seat.ballReservation()).contains(p.nonce()):seat.ballReservation().equals(p.nonce())&&seat.paidBallProofSha().equals(p.intent()));
 }
 private CorrectedNativeOwnerFence.WriteToken retainClaim(CorrectedCaptureNativeObserver.Seat seat,class_3222 actor,CorrectedOwnerPermit.Plan plan,boolean returned,CorrectedNativeOwnerFence.WriteToken token,long tick){
  if(token==null)return null;
  if(!current(actor,seat,tick)||!token.plan().equals(plan)||!joins(seat,plan,returned,tick)||!fence.stillFrozen(token)||claims.putIfAbsent(plan.nonce(),new Claim(seat,actor,returned,token))!=null){fence.quarantine(token);return null;}
  return token;
 }
 private CorrectedOwnerPermit.Plan throwReady(CorrectedCaptureNativeObserver.Seat seat,class_3222 actor,int selected,class_1799 stack,long tick){
  if(!current(actor,seat,tick)||selected<0||selected>8||stack==null||stack.method_7960()||actor.method_31548().field_7545!=selected||actor.method_31548().method_5438(selected)!=stack||actor.method_5998(class_1268.field_5808)!=stack||!seat.unitFingerprint().equals(CorrectedCaptureBallFingerprint.fingerprint(stack,world.method_30349())))return null;
  var ready=source.currentThrowReady(seat,actor,tick);var plan=ready==null?null:ready.current(seat,tick);var next=source.currentThrowReady(seat,actor,tick);var repeated=next==null?null:next.current(seat,tick);
  return joins(seat,plan,false,tick)&&plan.equals(repeated)&&!claims.containsKey(plan.nonce())&&fence.startedExactUnclaimed(actor,plan)&&actor.method_31548().field_7545==selected&&actor.method_31548().method_5438(selected)==stack?plan:null;
 }
 /** Read-only owner packet exception: exact independent source/actual actor and
  * selected unit under same common STARTED plan. No claim or inventory write. */
 public boolean paidThrowPlanExact(CorrectedCaptureNativeObserver.Seat seat,class_3222 actor,CorrectedOwnerPermit.Plan expected,int selected,class_1799 stack,String unit,long tick){
  return expected!=null&&seat!=null&&seat.unitFingerprint().equals(unit)&&expected.equals(throwReady(seat,actor,selected,stack,tick));
 }
 public CorrectedNativeOwnerFence.WriteToken claimThrow(CorrectedCaptureNativeObserver.Seat seat,class_3222 actor,int selected,class_1799 stack,long tick){
  var plan=throwReady(seat,actor,selected,stack,tick);return plan==null?null:retainClaim(seat,actor,plan,false,economy.claimPaidThrow(active,actor,plan,selected,stack,seat.witness(),tick),tick);
 }
 private CorrectedCaptureReturnAuthorization returnReady(CorrectedCaptureNativeObserver.Seat seat,class_3222 actor,class_1542 actual,long tick){
  if(!current(actor,seat,tick)||actual==null||actual.method_37908()!=world||actual.method_31481()||world.method_14190(actual.method_5667())!=actual||!CorrectedCaptureNativeObserver.knownMissReturn(actual)||actual.method_6983().method_7947()!=1||!seat.unitFingerprint().equals(CorrectedCaptureBallFingerprint.fingerprint(actual.method_6983(),world.method_30349())))return null;
  var drop=CorrectedCaptureNativeObserver.currentDropOffer(actor,actual);var p=source.currentReturnReady(seat,actor,actual,tick);var repeated=source.currentReturnReady(seat,actor,actual,tick);
  if(drop==null||p==null||!p.ready()||!p.item().equals(actual.method_5667())||!p.current(seat,drop,tick)||repeated==null||!repeated.ready()||!repeated.item().equals(actual.method_5667())||!repeated.current(seat,drop,tick)||!joins(seat,p.plan(),true,tick)||!p.plan().equals(repeated.plan())||!p.priorReceipt().equals(repeated.priorReceipt())||claims.containsKey(p.plan().nonce())||!fence.startedExactUnclaimed(actor,p.plan()))return null;
  return p;
 }
 /** Exact actual returned-item exception, prior receipt and independent STARTED
  * intent. Native pickup callback still separately claims the common token. */
 public boolean paidReturnPlanExact(CorrectedCaptureNativeObserver.Seat seat,class_3222 actor,class_1542 actual,CorrectedOwnerPermit.Plan expected,String unit,long tick){
  if(expected==null||seat==null||!seat.unitFingerprint().equals(unit))return false;var p=returnReady(seat,actor,actual,tick);return p!=null&&expected.equals(p.plan());
 }
 public CorrectedNativeOwnerFence.WriteToken claimReturn(CorrectedCaptureNativeObserver.Seat seat,class_3222 actor,class_1542 actual,long tick){
  var p=returnReady(seat,actor,actual,tick);return p==null?null:retainClaim(seat,actor,p.plan(),true,economy.claimPaidReturn(active,actor,p.plan(),actual,p.priorReceipt(),tick),tick);
 }
 public boolean retains(CorrectedCaptureNativeObserver.Seat seat,class_3222 actor,CorrectedNativeOwnerFence.WriteToken token,boolean returned,long tick){
  if(!current(actor,seat,tick)||token==null||!fence.stillFrozen(token))return false;
  var p=token.plan();var c=claims.get(p.nonce());return c!=null&&c.token()==token&&c.actor()==actor&&c.seat().equals(seat)&&c.returned()==returned&&(returned?economy.retainsPaidReturn(active,actor,p,token):economy.retainsPaidThrow(active,actor,p,token));
 }
 /** Retention after durable shared release lets later distinct stock plans
  * proceed without a process-local tombstone memory leak. Native UUID burn
  * and paid receipt remain in their durable independently authenticated DB. */
 public void reapReleased(){if(!active.current(server,fence.scope()))return;claims.entrySet().removeIf(e->!fence.frozen(e.getValue().token().plan().owner()));}
 public void quarantine(CorrectedNativeOwnerFence.WriteToken token){if(token!=null)fence.quarantine(token);}
}
