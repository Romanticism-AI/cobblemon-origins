package origins.workshop;
import com.google.gson.*;
import java.util.*;
import java.nio.charset.StandardCharsets;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import java.security.MessageDigest;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.minecraft.*;
import origins.nativeproof.CorrectedCaptureNativeObserver;
import origins.nativeproof.CorrectedWoodlandRuntimeComposition;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Actual capture debit/physical return same-file dispatcher. Worker signed
 * projection precedes native input; actual opaque callback supplies only
 * dynamic fields in same game tick. Stock writer never creates returned item. */
public final class CorrectedCaptureEconomyDispatch {
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-WRITE-PROJECTION-V1";
 private final CorrectedProfessionEconomyUnit economy;private final CorrectedNativeOwnerFence fence;private final Verifier verifier;private final SecretKey stockKey,returnKey;
 private final Map<CorrectedNativeOwnerFence.WriteToken,Pending> pending=new IdentityHashMap<>();
 private record Pending(Projection projection,Object nativeToken,Object ticket,CorrectedNativeOwnerFence.WriteToken claim,boolean returned,boolean committed){}
 public record Wire(boolean returned,CorrectedOwnerPermit.Plan plan,byte[] raw,byte[] tag){public Wire{raw=raw.clone();tag=tag.clone();}@Override public byte[] raw(){return raw.clone();}@Override public byte[] tag(){return tag.clone();}}
 public static final class Projection {
  private final Verifier verifier;private final CorrectedCaptureNativeObserver.Seat seat;private final CorrectedOwnerPermit.Plan plan;private final String realm,priorNonce,before,after;private final long revision,observed,expires;private final int selected;private final List<NativeCaptureSupplyProjection.Cell> cells;private final List<Integer> creditsBefore,creditsAfter;private final List<String> units;private final ReturnExtra returned;
  private Projection(Verifier verifier,CorrectedCaptureNativeObserver.Seat s,CorrectedOwnerPermit.Plan p,String realm,String prior,long rev,int slot,List<NativeCaptureSupplyProjection.Cell> cells,String before,String after,List<Integer> bc,List<Integer> ac,List<String> units,ReturnExtra ret,long observed,long expires){this.verifier=verifier;seat=s;plan=p;this.realm=realm;priorNonce=prior;revision=rev;selected=slot;this.cells=Collections.unmodifiableList(new ArrayList<>(cells));this.before=before;this.after=after;creditsBefore=List.copyOf(bc);creditsAfter=List.copyOf(ac);this.units=List.copyOf(units);returned=ret;this.observed=observed;this.expires=expires;}
  public CorrectedOwnerPermit.Plan plan(){return plan;}public boolean returned(){return returned!=null;}
  public boolean current(CorrectedCaptureNativeObserver.Seat selectedSeat,long tick){return seat.equals(selectedSeat)&&observed<=tick&&tick<=expires;}
  private CorrectedCaptureStockReceipt.Identity identity(long tick){return new CorrectedCaptureStockReceipt.Identity(plan.owner().toString(),plan.world().toString(),plan.deployment().toString(),plan.session().toString(),plan.nonce().toString(),realm,revision,tick,selected,plan.revision(),plan.observed(),plan.expires(),priorNonce);}
 }
 private record ReturnExtra(String priorReceipt,String priorFile,String paidDebit,String projectile,String returnedItem,int received,String modeBefore,String modeAfter){}
 private static byte[] mac(SecretKey k,byte[] raw)throws Exception{var h=Mac.getInstance("HmacSHA256");h.init(k);return h.doFinal(raw);}
 private static boolean key(SecretKey k){return k!=null&&"HmacSHA256".equals(k.getAlgorithm())&&k.getEncoded()!=null&&k.getEncoded().length==32&&!Arrays.equals(k.getEncoded(),new byte[32]);}
 private static String sha(byte[] b){return FinalPhysicalStageScope.digest(b);}
 /** Immutable independent worker signature decoder. It owns no native
  * economy, fence, world, file writer or actor. A Projection is stamped by
  * this exact verifier and only its paired actual dispatch may consume it. */
 public static final class Verifier {
  private final SecretKey key;private final String pin;
  public Verifier(boolean explicit,SecretKey key,String pin){if(!explicit||!CorrectedCaptureEconomyDispatch.key(key)||pin==null||!pin.equals(sha(key.getEncoded())))throw new IllegalArgumentException("exact independent projection verifier");this.key=key;this.pin=pin;}
  public Projection verify(CorrectedCaptureNativeObserver.Seat seat,byte[] raw,byte[] tag,long now){return verifyProjection(this,seat,raw,tag,now);}
  public boolean distinctFrom(SecretKey... keys){if(keys==null)return false;for(var k:keys)if(k!=null&&(!CorrectedCaptureEconomyDispatch.key(k)||MessageDigest.isEqual(key.getEncoded(),k.getEncoded())))return false;return true;}
 }
 public CorrectedCaptureEconomyDispatch(boolean explicit,CorrectedProfessionEconomyUnit economy,CorrectedNativeOwnerFence fence,SecretKey projection,SecretKey stock,SecretKey returned,Map<String,String> pins){
  this(explicit,economy,fence,new Verifier(explicit,projection,pins==null?null:pins.get("projection")),stock,returned,pins);
 }
 public CorrectedCaptureEconomyDispatch(boolean explicit,CorrectedProfessionEconomyUnit economy,CorrectedNativeOwnerFence fence,Verifier verifier,SecretKey stock,SecretKey returned,Map<String,String> pins){
  if(!explicit||economy==null||fence==null||verifier==null||!key(stock)||!key(returned)||new HashSet<>(List.of(verifier.pin,sha(stock.getEncoded()),sha(returned.getEncoded()))).size()!=3||pins==null||!pins.equals(Map.of("projection",verifier.pin,"stock",sha(stock.getEncoded()),"return",sha(returned.getEncoded()))))throw new IllegalArgumentException("independent exact corrected capture economy dispatch pins");
  this.economy=economy;this.fence=fence;this.verifier=verifier;stockKey=stock;returnKey=returned;
 }
 public Verifier projectionVerifier(){return verifier;}
 private static void exact(JsonObject o,String... keys){if(o==null||!o.keySet().equals(Set.of(keys)))throw new IllegalArgumentException("wrong source field shape");}
 private static String str(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString())throw new IllegalArgumentException();return v.getAsString();}
 private static long n(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!v.getAsString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException();return v.getAsLong();}
 private static UUID id(JsonObject o,String k){String s=str(o,k);UUID u=UUID.fromString(s);if(!u.toString().equals(s)||u.equals(new UUID(0,0)))throw new IllegalArgumentException();return u;}
 private static List<Integer> nums(JsonArray a){if(a.size()!=4)throw new IllegalArgumentException();var out=new ArrayList<Integer>();for(var v:a){if(!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!v.getAsString().matches("0|[1-9][0-9]{0,9}"))throw new IllegalArgumentException();out.add(v.getAsInt());}if(!NativeCaptureSupplyProjection.credits(out))throw new IllegalArgumentException();return out;}
 private static List<String> hashes(JsonArray a){if(a.size()!=4)throw new IllegalArgumentException();var out=new ArrayList<String>();for(var v:a){if(!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString()||!CorrectedCaptureStockReceipt.hash(v.getAsString()))throw new IllegalArgumentException();out.add(v.getAsString());}if(new HashSet<>(out).size()!=4)throw new IllegalArgumentException();return out;}
 private static byte[] canonical(JsonElement v){return new GsonBuilder().serializeNulls().disableHtmlEscaping().create().toJson(FinalGatherXpWire.sorted(v)).getBytes(StandardCharsets.UTF_8);}
 private static boolean same(JsonElement a,Object b){return Arrays.equals(canonical(a),canonical(new GsonBuilder().serializeNulls().disableHtmlEscaping().create().toJsonTree(b)));}
 public Projection verify(CorrectedCaptureNativeObserver.Seat seat,byte[] raw,byte[] tag,long now){return verifier.verify(seat,raw,tag,now);}
 private static Projection verifyProjection(Verifier verifier,CorrectedCaptureNativeObserver.Seat seat,byte[] raw,byte[] tag,long now){
  try{
   if(seat==null||!seat.valid()||raw==null||raw.length<1||raw.length>32768||tag==null||tag.length!=32||!MessageDigest.isEqual(mac(verifier.key,raw),tag))return null;
   var doc=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII));if(!Arrays.equals(raw,canonical(doc)))return null;var arr=doc.getAsJsonArray();if(arr.size()!=2||!DOMAIN.equals(arr.get(0).getAsString()))return null;
   var d=arr.get(1).getAsJsonObject();exact(d,"scope","seat","plan","action","realm","revision","priorNonce","selected","beforeCells","beforeInventory","afterInventory","creditsBefore","creditsAfter","stockDigests","extra","observed","expires");
   if(!same(d.get("scope"),CorrectedCaptureNativeObserver.modeScope(seat.scope()))||!same(d.get("seat"),seat.fields()))return null;var p=d.getAsJsonObject("plan");exact(p,"schema","stage","geometry","packset","world","deployment","owner","session","nonce","lane","revision","observed","expires","intent");if(!"origins/corrected-owner-fence/1".equals(str(p,"schema")))return null;
   var plan=new CorrectedOwnerPermit.Plan(str(p,"stage"),str(p,"geometry"),str(p,"packset"),id(p,"world"),id(p,"deployment"),id(p,"owner"),id(p,"session"),id(p,"nonce"),str(p,"lane"),n(p,"revision"),n(p,"observed"),n(p,"expires"),str(p,"intent"));var scope=seat.scope();boolean returned="miss_return".equals(str(d,"action"));
   if((!returned&&!"ball_throw".equals(str(d,"action")))||!"CAPTURE_STOCK".equals(plan.lane())||!plan.stage().equals(scope.stage())||!plan.geometry().equals(scope.archive())||!plan.packset().equals(scope.packset())||!plan.world().equals(scope.world())||!plan.deployment().equals(scope.deployment())||!plan.owner().equals(seat.actor())||!plan.session().equals(seat.session())||plan.revision()<=0||plan.expires()-plan.observed()>80||!CorrectedCaptureStockReceipt.hash(plan.intent())||(returned?plan.nonce().equals(seat.ballReservation()):!plan.nonce().equals(seat.ballReservation())||!plan.intent().equals(seat.paidBallProofSha())))return null;
   long observed=n(d,"observed"),expires=n(d,"expires"),revision=n(d,"revision");int selected=Math.toIntExact(n(d,"selected"));String realm=str(d,"realm"),prior=d.get("priorNonce").isJsonNull()?"":str(d,"priorNonce"),before=str(d,"beforeInventory"),after=str(d,"afterInventory");if(observed<plan.observed()||observed>now||expires<now||expires>plan.expires()||expires-observed>20||revision<=0||selected<0||selected>8||!Set.of("Articuno","Zapdos","Moltres").contains(realm)||!CorrectedCaptureStockReceipt.hash(before)||!CorrectedCaptureStockReceipt.hash(after)||before.equals(after)||revision>1&&!CorrectedCaptureStockReceipt.uuid(prior))return null;
   var a=d.getAsJsonArray("beforeCells");if(a.size()!=41)return null;var cells=new ArrayList<NativeCaptureSupplyProjection.Cell>();for(var x:a){if(x.isJsonNull()){cells.add(null);continue;}var o=x.getAsJsonObject();exact(o,"item","digest","count","plain_stock");var b=o.get("plain_stock");if(!b.isJsonPrimitive()||!b.getAsJsonPrimitive().isBoolean())return null;cells.add(new NativeCaptureSupplyProjection.Cell(str(o,"item"),str(o,"digest"),Math.toIntExact(n(o,"count")),b.getAsBoolean()));}
   if(!before.equals(CorrectedCaptureStockReceipt.inventoryDigest(cells)))return null;var bc=nums(d.getAsJsonArray("creditsBefore"));var ac=nums(d.getAsJsonArray("creditsAfter"));var units=hashes(d.getAsJsonArray("stockDigests"));
   ReturnExtra ret=null;if(returned){var e=d.getAsJsonObject("extra");exact(e,"priorReceipt","priorFile","paidDebit","projectile","returnedItem","received","modeBefore","modeAfter");ret=new ReturnExtra(str(e,"priorReceipt"),str(e,"priorFile"),str(e,"paidDebit"),str(e,"projectile"),str(e,"returnedItem"),Math.toIntExact(n(e,"received")),str(e,"modeBefore"),str(e,"modeAfter"));}
   else if(!d.get("extra").isJsonNull())return null;
   return new Projection(verifier,seat,plan,realm,prior,revision,selected,cells,before,after,bc,ac,units,ret,observed,expires);
  }catch(Exception|LinkageError denied){return null;}
 }
 /** Read-only pre-packet proof of exact independently signed projection
  * before native stock use or returned item insertion. Refuses all stale
  * selected cells, 41-slot inventory, registry or native credit frontiers. */
 public boolean exactBefore(CorrectedWoodlandRuntimeComposition.Token active,class_3222 actor,Projection p,boolean returned,long tick){
  try{
   if(active==null||actor==null||p==null||p.verifier!=verifier||p.returned()!=returned||!(actor.method_37908() instanceof class_3218 w)||!w.method_8503().method_18854()||w.method_8510()!=tick||!p.current(p.seat,tick)||!actor.method_5667().equals(p.plan.owner())||!economy.actorReady(actor,active)||!fence.startedExactUnclaimed(actor,p.plan)||!(actor instanceof AttachmentTarget target))return false;
   var a=economy.captureAttachments(active);var reg=w.method_30349();var stock=NativeCaptureBallStock.fingerprints(reg);if(a==null||stock==null||!p.units.equals(NativeCaptureSupplyProjection.ITEMS.stream().map(stock::get).toList()))return false;
   var old=target.getAttached(a.stock());var ret=target.getAttached(a.returned());
   // Capture stock has already been earned. No fresh zero marker may be
   // interpreted as a paid throw or a prior physical returned ball.
   if(old==null||!CorrectedCaptureStockReceipt.valid(old)||!CorrectedCaptureStockReceipt.stock(old).equals(stock))return false;
   if(ret!=null&&(!CorrectedCaptureReturnReceipt.valid(ret)||!CorrectedCaptureReturnReceipt.stock(ret).equals(stock)))return false;
   CorrectedCaptureStockReceipt.Identity head=old.identity();List<Integer> credits=old.creditsAfter();
   if(ret!=null){if(ret.identity().revision()>old.identity().revision()){if(!CorrectedCaptureReturnReceipt.previous(old,ret))return false;head=ret.identity();credits=ret.afterCredits();}
    else if(ret.identity().revision()==old.identity().revision()||ret.identity().revision()==old.identity().revision()-1&&!CorrectedCaptureReturnReceipt.continues(ret,old))return false;}
   if(!head.owner().equals(p.plan.owner().toString())||!head.world().equals(p.plan.world().toString())||!head.deployment().equals(p.plan.deployment().toString())||!head.realm().equals(p.realm)||head.tick()>tick||head.sharedRevision()>=p.plan.revision()||head.revision()!=p.revision-1||!head.nonce().equals(p.priorNonce)||!p.creditsBefore.equals(credits))return false;
   // A returned physical stock operation must follow the exact original
   // paid throw marker, never a later unrelated credit frontier.
   if(returned&&(!head.nonce().equals(p.seat.ballReservation().toString())||!old.identity().equals(head)||!"ball_throw".equals(old.action())||!old.debitProof().equals(p.returned.paidDebit())||!old.projectile().equals(p.returned.projectile())))return false;
   var inv=actor.method_31548();if(inv.field_7545!=p.selected)return false;var cells=new class_1799[41];for(int i=0;i<41;i++)cells[i]=inv.method_5438(i);
   var read=NativeCaptureSupplyProjection.read(cells,reg,stock);
   if(read==null||!p.cells.equals(read)||!p.before.equals(CorrectedCaptureStockReceipt.inventoryDigest(read)))return false;
   if(!returned){var unit=read.get(p.selected);if(unit==null||!unit.plainStock()||!NativeCaptureBallStock.BALL.equals(unit.item())||unit.count()<1||p.creditsBefore.get(3)<1)return false;}
   return inv.field_7545==p.selected&&fence.startedExactUnclaimed(actor,p.plan);
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 private boolean common(Projection p,CorrectedWoodlandRuntimeComposition.Token active,class_3222 actor,CorrectedNativeOwnerFence.WriteToken claim,long tick){
  return p!=null&&p.verifier==verifier&&active!=null&&actor!=null&&claim!=null&&p.plan.equals(claim.plan())&&p.current(p.seat,tick)&&actor.method_5667().equals(p.plan.owner())&&actor.method_45163()!=null&&p.plan.session().equals(actor.method_45163().comp_1085())&&fence.stillFrozen(claim)&&economy.actorReady(actor,active);
 }
 private static boolean sameSeat(Projection p,Map<String,Object> nativeFields){return p.seat.fields().entrySet().stream().allMatch(e->Objects.equals(e.getValue(),nativeFields.get(e.getKey())));}
 public synchronized boolean commitThrow(CorrectedWoodlandRuntimeComposition.Token active,class_3222 actor,Projection p,CorrectedCaptureNativeObserver.PaidDebitToken actual,CorrectedNativeOwnerFence.WriteToken claim){
  var w=actor==null?null:actor.method_37908();if(!(w instanceof class_3218 world)||actual==null||!common(p,active,actor,claim,world.method_8510())||p.returned()||pending.containsKey(claim)||!economy.retainsPaidThrow(active,actor,p.plan,claim))return false;
  try{
   var e=actual.fields();long tick=world.method_8510();if(!sameSeat(p,e)||!Long.valueOf(tick).equals(e.get("throwTick"))||!Integer.valueOf(p.selected).equals(e.get("selected")))return false;
   var cell=p.cells.get(p.selected);if(cell==null||!Integer.valueOf(cell.count()).equals(e.get("beforeCount"))||!Integer.valueOf(cell.count()-1).equals(e.get("afterCount")))return false;
   var r=economy.runtime(active);var a=economy.captureAttachments(active);if(r==null||a==null||!(actor instanceof AttachmentTarget target))return false;
   var marker=new CorrectedCaptureStockReceipt.Mark(p.identity(tick),"ball_throw",p.plan.intent(),p.before,p.after,p.creditsBefore,p.creditsAfter,p.units,actual.proofSha(),(String)e.get("projectile"));
   var ticket=new CorrectedCaptureStockWriter.Ticket(marker,p.cells,target.getAttached(a.stock()),target.getAttached(a.returned()),r.stockHost().directory(world),world.method_30349(),Thread.currentThread());if(!CorrectedCaptureStockWriter.exact(ticket))return false;
   pending.put(claim,new Pending(p,actual,ticket,claim,false,false));if(r.stock().commit(world,actor,ticket)!=ticket)return false;pending.put(claim,new Pending(p,actual,ticket,claim,false,true));return true;
  }catch(Exception|LinkageError denied){return false;}finally{if(pending.containsKey(claim)&&!pending.get(claim).committed())fence.quarantine(claim);}
 }
 public synchronized boolean commitReturn(CorrectedWoodlandRuntimeComposition.Token active,class_3222 actor,Projection p,CorrectedCaptureNativeObserver.MissToken actual,CorrectedNativeOwnerFence.WriteToken claim){
  var w=actor==null?null:actor.method_37908();if(!(w instanceof class_3218 world)||actual==null||!common(p,active,actor,claim,world.method_8510())||!p.returned()||pending.containsKey(claim)||!economy.retainsPaidReturn(active,actor,p.plan,claim))return false;
  try{
   var e=actual.evidence();var x=p.returned;long tick=world.method_8510();if(!sameSeat(p,e)||!Long.valueOf(tick).equals(e.get("pickupTick"))||!Integer.valueOf(p.selected).equals(e.get("selected"))||!Integer.valueOf(x.received()).equals(e.get("receivedSlot"))||!x.paidDebit().equals(e.get("paidDebitProofSha"))||!x.projectile().equals(e.get("projectile"))||!x.returnedItem().equals(e.get("returnedItemEntity"))||!x.modeBefore().equals(e.get("beforeInventory"))||!x.modeAfter().equals(e.get("afterInventory")))return false;
   var r=economy.runtime(active);var a=economy.captureAttachments(active);if(r==null||a==null||!(actor instanceof AttachmentTarget target))return false;
   var marker=new CorrectedCaptureReturnReceipt.Mark(p.identity(tick),p.plan.intent(),x.priorReceipt(),x.priorFile(),x.paidDebit(),actual.proofSha(),x.returnedItem(),x.projectile(),x.received(),tick,p.before,p.after,p.creditsBefore,p.creditsAfter,p.units);
   var ticket=new CorrectedCaptureReturnWriter.Ticket(marker,p.cells,target.getAttached(a.stock()),target.getAttached(a.returned()),r.returnHost().directory(world),world.method_30349(),Thread.currentThread());if(!CorrectedCaptureReturnWriter.exact(ticket))return false;
   pending.put(claim,new Pending(p,actual,ticket,claim,true,false));if(r.returned().commit(world,actor,ticket)!=ticket)return false;pending.put(claim,new Pending(p,actual,ticket,claim,true,true));return true;
  }catch(Exception|LinkageError denied){return false;}finally{if(pending.containsKey(claim)&&!pending.get(claim).committed())fence.quarantine(claim);}
 }
 /** Exact actual writer ticket issued by this dispatcher after the native
  * paid debit/return callback. Stage/owner/plan/current tick stay exact. */
 private boolean stageTicket(class_3218 w,class_3222 actor,Object ticket,String runtime,boolean returned){
  if(w==null||actor==null||ticket==null||!w.method_8503().method_18854()||actor.method_37908()!=w||!Objects.equals(runtime,fence.scope().runtime())||!fence.accepts(w.method_8503(),fence.scope()))return false;
  for(var e:pending.entrySet()){var claim=e.getKey();var p=e.getValue();if(p.ticket()==ticket&&p.returned()==returned&&p.projection().verifier==verifier&&p.claim()==claim&&p.projection().plan.equals(claim.plan())&&claim.plan().owner().equals(actor.method_5667())&&actor.method_45163()!=null&&claim.plan().session().equals(actor.method_45163().comp_1085())&&p.projection().current(p.projection().seat,w.method_8510())&&fence.stillFrozen(claim))return returned?exactReturnTicket((CorrectedCaptureReturnWriter.Ticket)ticket,claim):exactThrowTicket((CorrectedCaptureStockWriter.Ticket)ticket,claim);}
  return false;
 }
 synchronized boolean exactStageThrowTicket(class_3218 w,class_3222 actor,CorrectedCaptureStockWriter.Ticket ticket,String runtime){return stageTicket(w,actor,ticket,runtime,false);}
 synchronized boolean exactStageReturnTicket(class_3218 w,class_3222 actor,CorrectedCaptureReturnWriter.Ticket ticket,String runtime){return stageTicket(w,actor,ticket,runtime,true);}
 /** Economy host checks independently retained actual opaque callback
  * under exact same common token at the native writer's custody boundary. */
 synchronized boolean exactThrowTicket(CorrectedCaptureStockWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken claim){var p=pending.get(claim);return p!=null&&!p.returned()&&p.ticket()==t&&p.nativeToken() instanceof CorrectedCaptureNativeObserver.PaidDebitToken a&&a.proofSha().equals(t.mark().debitProof())&&fence.stillFrozen(claim);}
 synchronized boolean exactReturnTicket(CorrectedCaptureReturnWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken claim){var p=pending.get(claim);return p!=null&&p.returned()&&p.ticket()==t&&p.nativeToken() instanceof CorrectedCaptureNativeObserver.MissToken a&&a.proofSha().equals(t.mark().missProof())&&fence.stillFrozen(claim);}
 /** Off-thread actual same-file readback. No actor/native world read here. */
 public Wire readback(CorrectedWoodlandRuntimeComposition.Token active,CorrectedNativeOwnerFence.WriteToken claim){
  Pending p;CorrectedProfessionEconomyUnit.Runtime runtime;
  synchronized(this){p=pending.get(claim);runtime=economy.captureWorkerRuntime(active);if(p==null||!p.committed()||runtime==null||!fence.stillFrozen(claim))return null;}
  try{byte[] raw=p.returned()?Optional.ofNullable(runtime.returned().verifyOffThread((CorrectedCaptureReturnWriter.Ticket)p.ticket())).map(CorrectedCaptureReturnWriter.Proof::canonical).orElse(null):Optional.ofNullable(runtime.stock().verifyOffThread((CorrectedCaptureStockWriter.Ticket)p.ticket())).map(CorrectedCaptureStockWriter.Proof::canonical).orElse(null);
   return raw==null||!fence.stillFrozen(claim)?null:new Wire(p.returned(),p.projection().plan,raw,mac(p.returned()?returnKey:stockKey,raw));
  }catch(Exception|LinkageError denied){return null;}
 }
 public synchronized boolean release(CorrectedWoodlandRuntimeComposition.Token active,CorrectedNativeOwnerFence.WriteToken claim,byte[] raw,byte[] tag){
  var p=pending.get(claim);var r=economy.runtime(active);if(p==null||!p.committed()||r==null||!fence.releaseExact(claim,raw,tag))return false;
  boolean removed=p.returned()?r.returnHost().retireReleased((CorrectedCaptureReturnWriter.Ticket)p.ticket()):r.stockHost().retireReleased((CorrectedCaptureStockWriter.Ticket)p.ticket());return removed&&pending.remove(claim)==p;
 }
}
