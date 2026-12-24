package origins.fishing;

import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import net.minecraft.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import static origins.fishing.FrostpinePsyduckReadiness.*;

/** OFF composition candidate. One actual common claim; native fresh specimen
 * identities durably burned by a separate managed host BEFORE any insertion.
 * No retry or permission from detached evidence. Exact uncatchable F005
 * review only; genuine managed capture requires independent enrollment.
 */
final class CorrectedFishingSpawnController{
 private static final class_2960 ID=class_2960.method_60655("cobblemon","psyduck");
 private static final class_238 FOOTPRINT=new class_238(X-W,Y,Z-W,X+W,Y+H,Z+W);
 private static final class_238 OCCUPANCY=new class_238(X-LOCAL,Y-2,Z-LOCAL,X+LOCAL,Y+3,Z+LOCAL);
 interface Host extends CorrectedFishingNativeProof.Host{
  boolean exactIndependentPacedLease(CorrectedFishingNativeProof.ReadyToken r,CorrectedOwnerPermit.Plan p);
  boolean enqueuePrepared(Prepared p);
  boolean durablyBurnedPrepared(Prepared p);
  boolean durablyOneAttemptDue(Prepared p,long due);
  void spawned(Prepared p,CorrectedNativeOwnerFence.WriteToken token,CorrectedFishingNativeProof.SpawnToken spawn);
  void knownEmptyCandidate(Prepared p,CorrectedNativeOwnerFence.WriteToken token,CorrectedFishingNativeProof.EmptyObservation empty);
  void quarantine(Prepared p,CorrectedNativeOwnerFence.WriteToken token);
  boolean durableRetired(Prepared p);
 }
 static final class Prepared{
  private final CorrectedFishingNativeProof.ReadyToken ready;
  private final CorrectedOwnerPermit.Plan plan;
  private final PokemonEntity specimen;
  private final UUID entity,pokemon;private final long observed;private final int callback;private boolean attempted;
  private Prepared(CorrectedFishingNativeProof.ReadyToken r,CorrectedOwnerPermit.Plan p,PokemonEntity e){ready=r;plan=p;specimen=e;entity=e.method_5667();pokemon=e.getPokemon().getUuid();observed=r.world().method_8510();callback=r.world().method_8503().method_3780();}
  CorrectedFishingNativeProof.ReadyToken ready(){return ready;}CorrectedOwnerPermit.Plan plan(){return plan;}
  UUID entity(){return entity;}UUID pokemon(){return pokemon;}
  static final String PREPARED="origins/corrected-woodland-fishing-prepared/1";
  byte[] canonical(){return CorrectedFishingPhysicalWire.prepared(ready.seat(),ready.proofSha(),ready.actorSha(),plan,entity,pokemon,observed,callback);}
  byte[] seal(byte[] key)throws Exception{return CorrectedFishingNativeProof.sign(PREPARED,canonical(),key);}
 }
 private final CorrectedNativeOwnerFence fence;private final Host host;private final CorrectedFishingReelIngress ingress;
 private Prepared pending;
 private CorrectedFishingSpawnController(CorrectedNativeOwnerFence f,Host h,CorrectedFishingReelIngress i){fence=f;host=h;ingress=i;}
 static CorrectedFishingSpawnController candidateOnly(boolean enabled,CorrectedNativeOwnerFence f,Host h,CorrectedFishingReelIngress i){
  if(!enabled)return new CorrectedFishingSpawnController(null,null,null);
  return new CorrectedFishingSpawnController(Objects.requireNonNull(f),Objects.requireNonNull(h),Objects.requireNonNull(i));
 }
 private boolean clear(CorrectedFishingNativeProof.ReadyToken r,boolean ignoreOriginal){
  var w=r.world();var species=PokemonSpecies.getByIdentifier(ID);var form=species==null?null:species.getStandardForm();var box=form==null?null:form.getHitbox();
  return CorrectedMeltwaterPhysicalReview.inspect(w,host)&&species!=null&&ID.equals(species.getResourceIdentifier())&&form!=null&&form.getSpecies()==species&&box!=null&&Float.isFinite(box.comp_2185())&&Float.isFinite(box.comp_2186())&&box.comp_2185()>0&&box.comp_2185()<=.90&&box.comp_2186()>0&&box.comp_2186()<=1.40&&w.method_8333(null,FOOTPRINT,e->!e.method_31481()&&(!ignoreOriginal||e!=r.original())).isEmpty()&&w.method_8333(null,OCCUPANCY,e->e instanceof PokemonEntity&&!e.method_31481()).isEmpty();
 }
 Prepared prepare(CorrectedFishingNativeProof.ReadyToken r,CorrectedOwnerPermit.Plan p){
  if(host==null||r==null||p==null||pending!=null)return null;
  try{
   var w=r.world();var player=r.player();if(!fence.accepts(w.method_8503(),fence.scope())||!CorrectedFishingNativeProof.exactPlan(r,p)||ingress.original(w,r.seat().bobber())!=r||!CorrectedFishingNativeProof.currentBeforeDiscard(host,r)||!(fence.reservedExact(player,p)||fence.startedExactUnclaimed(player,p))||!host.exactIndependentPacedLease(r,p)||!clear(r,true))return null;
   var e=PokemonProperties.Companion.parse("cobblemon:psyduck level=3 uncatchable").createEntity(w);e.method_5814(X,Y,Z);var ready=new Prepared(r,p,e);
   var s=r.seat();var ep=e.getPokemon();if(!CorrectedFishingNativeProof.uuid(ready.entity)||!CorrectedFishingNativeProof.uuid(ready.pokemon)||new HashSet<>(List.of(s.owner(),s.world(),s.deployment(),s.session(),s.nonce(),s.bobber(),ready.entity,ready.pokemon)).size()!=8||w.method_14190(ready.entity)!=null||ep.getSpecies()==null||!ID.equals(ep.getSpecies().getResourceIdentifier())||e.getForm()!=ep.getSpecies().getStandardForm()||ep.getLevel()!=3||!e.isUncatchable()||e.isBattleClone()||e.getBattleId()!=null||ep.isNPCOwned()||ep.isPlayerOwned()||ep.getOwnerUUID()!=null||ep.getOriginalTrainer()!=null||ep.getStoreCoordinates().get()!=null||!MeltwaterF005Spawn.contained(e.method_5829()))return null;
   if(!host.enqueuePrepared(ready))return null;pending=ready;return ready;
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 boolean dispatch(Prepared p,long due){
  if(host==null||p==null||pending!=p||p.attempted)return false;var r=p.ready;var w=r.world();var player=r.player();CorrectedNativeOwnerFence.WriteToken token=null;
  try{
   if(!fence.accepts(w.method_8503(),fence.scope())||w.method_8510()!=due||!CorrectedFishingNativeProof.currentBeforeDiscard(host,r)||ingress.original(w,r.seat().bobber())!=r||!fence.startedExactUnclaimed(player,p.plan)||!host.exactIndependentPacedLease(r,p.plan)||!host.durablyBurnedPrepared(p)||!host.durablyOneAttemptDue(p,due)||!host.exactGlobalPreparedIdentity(w,r.seat(),p.specimen)||!clear(r,true))return false;
   token=fence.claim(player,"FISHING",p.plan.nonce(),p.plan.intent());if(token==null||!token.plan().equals(p.plan))return false;p.attempted=true;
   if(!fence.stillFrozen(token)||!host.durablyOneAttemptDue(p,due))throw new IllegalStateException("exact Fishing native attempt no longer held");
   r.original().method_31472(); // actual original native discard, never vanilla item retrieval
   if(!CorrectedFishingNativeProof.sameReady(r,token)||!fence.stillFrozen(token))throw new IllegalStateException("original READY discard unproved");
   var e=p.specimen;boolean insertionAttempted=false;
   try{
    if(!clear(r,false)||w.method_14190(p.entity)!=null||!p.entity.equals(e.method_5667())||!p.pokemon.equals(e.getPokemon().getUuid())||!MeltwaterF005Spawn.contained(e.method_5829())||!w.method_8587(e,e.method_5829())||!host.exactGlobalPreparedIdentity(w,r.seat(),e)||!fence.stillFrozen(token))throw new IllegalStateException("native Fishing insertion no longer exact");
    insertionAttempted=true;
    if(!w.method_8649(e))throw new IllegalStateException("native insertion refused");
    var local=w.method_8333(null,OCCUPANCY,x->x instanceof PokemonEntity&&!x.method_31481());
    if(local.size()!=1||local.getFirst()!=e||!fence.stillFrozen(token))throw new IllegalStateException("native Fishing occupant no longer exact");
    var marker=CorrectedFishingNativeProof.afterActualInsertion(host,r,token,e);if(marker==null)throw new IllegalStateException("exact native Fishing insertion not proved");
    host.spawned(p,token,marker);return true;
   }catch(RuntimeException|LinkageError refused){
    // A known-empty *candidate* is not payment or absence. The worker must
    // establish genuine durable native absence and original attempt terminal.
    // A native insertion attempt or a failed post-insertion handoff
    // may have ambiguous side effects; never relabel it KNOWN_EMPTY.
    if(insertionAttempted){if(!e.method_31481()&&w.method_14190(p.entity)==e)e.method_31472();throw refused;}
    var empty=CorrectedFishingNativeProof.observeEmpty(r,token,null);
    if(empty!=null){host.knownEmptyCandidate(p,token,empty);return true;}
    throw refused;
   }
  }catch(RuntimeException|LinkageError refused){if(token!=null){fence.quarantine(token);host.quarantine(p,token);}return false;}
 }
 boolean retire(Prepared p){
  if(host==null||p==null||pending!=p||!p.ready.world().method_8503().method_18854()||fence.frozen(p.plan.owner())||!host.durableRetired(p))return false;
  if(!ingress.retire(p.ready.world(),p.ready))return false;pending=null;return true;
 }
}
