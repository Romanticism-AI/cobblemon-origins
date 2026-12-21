package origins.fishing;
import java.io.IOException;
import java.util.Objects;
import java.util.UUID;
import java.nio.file.Path;
import java.util.concurrent.atomic.AtomicReference;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1297;
import net.minecraft.class_3218;
/** OFF typed bridge: exact current world and independent immutable-review authority; only the
 * explicit journal worker drains facts. No callback/event registration, blocking, spawn or loot. */
final class MeltwaterOutstandingAuthority implements MeltwaterF005Spawn.TerminalAuthority,PrivateMeltwaterLeaseService.PacedWorker{
 interface Review {UUID worldLineage(class_3218 world);boolean exact(class_3218 world,String digest);boolean exactTerminal(class_3218 world,PokemonEntity entity);}
 private enum Kind{SPAWNED,EMPTY,TERMINAL}
 private record Fact(Kind kind,UUID opportunity,UUID entity,long at){}
 private static final UUID ZERO=new UUID(0,0);
 private final class_3218 exactWorld;private final String digest;private final Review reviewed;private final MeltwaterOutstandingFence fence;
 private final AtomicReference<Fact> pending=new AtomicReference<>();private final Runnable wake;
 MeltwaterOutstandingAuthority(class_3218 world,String digest,Review review,MeltwaterOutstandingFence fence,Runnable wake){exactWorld=Objects.requireNonNull(world);this.digest=Objects.requireNonNull(digest);reviewed=Objects.requireNonNull(review);this.fence=Objects.requireNonNull(fence);this.wake=Objects.requireNonNull(wake);}
 boolean frame(class_3218 world){return world==exactWorld&&world.method_8503().method_18854();}
 @Override public boolean verifiedWetScope(class_3218 world,String sha){return frame(world)&&digest.equals(sha)&&fence.matchesScope(reviewed.worldLineage(world),sha)&&reviewed.exact(world,sha);}
 @Override public boolean noUnsettledPriorAttempt(class_3218 world,String sha,long now){var v=fence.view();return verifiedWetScope(world,sha)&&v!=null&&v.phase()==MeltwaterOutstandingFence.Phase.RESERVED&&fence.currentReservation(v.opportunity())&&now>=v.at()&&now<v.next()&&pending.get()==null;}
 @Override public boolean reservedOpportunity(class_3218 world,String sha,UUID opportunity,long now){var v=fence.view();return noUnsettledPriorAttempt(world,sha,now)&&v!=null&&v.permits(opportunity,now);}
 @Override public void publishVerifiedSpawn(class_3218 world,UUID opportunity,UUID entity,long at){var v=fence.view();if(verifiedWetScope(world,digest)&&v!=null&&fence.currentReservation(opportunity)&&v.permits(opportunity,at)&&entity!=null&&!ZERO.equals(entity)&&!opportunity.equals(entity))queue(new Fact(Kind.SPAWNED,opportunity,entity,at));}
 @Override public void publishKnownEmpty(class_3218 world,UUID opportunity,long at){var v=fence.view();if(verifiedWetScope(world,digest)&&v!=null&&fence.currentReservation(opportunity)&&v.permits(opportunity,at))queue(new Fact(Kind.EMPTY,opportunity,ZERO,at));}
 private boolean nativeTerminal(class_3218 world,PokemonEntity entity){if(!verifiedWetScope(world,digest)||entity==null||entity.method_37908()!=world||!entity.method_31481())return false;var r=entity.method_35049();return(r==class_1297.class_5529.field_26998||r==class_1297.class_5529.field_26999)&&reviewed.exactTerminal(world,entity);}
 @Override public void publishObservedTerminal(class_3218 world,UUID opportunity,PokemonEntity entity,long at){var v=fence.view();if(nativeTerminal(world,entity)&&v!=null&&v.phase()==MeltwaterOutstandingFence.Phase.SPAWNED&&v.opportunity().equals(opportunity)&&v.entity().equals(entity.method_5667())&&at>=v.at())queue(new Fact(Kind.TERMINAL,opportunity,v.entity(),at));}
 @Override public boolean independentlySettledTerminal(class_3218 world,PokemonEntity entity,UUID exact){var v=fence.view();return nativeTerminal(world,entity)&&exact.equals(entity.method_5667())&&v!=null&&v.phase()==MeltwaterOutstandingFence.Phase.RELEASED&&v.entity().equals(exact);}
 static PrivateMeltwaterLeaseService.PacedFactory factory(Path lease,Path fencePath,UUID deployment,UUID lineage,class_3218 world,String digest,Review review,boolean attested){
  if(lease==null||fencePath==null||lease.equals(fencePath))throw new IllegalArgumentException("distinct lease and fence required");
  return wake->new MeltwaterOutstandingAuthority(world,digest,review,MeltwaterOutstandingFence.open(fencePath,deployment,lineage,digest,attested),wake);
 }
 @Override public void close()throws IOException{pending.set(null);fence.close();}
 private void queue(Fact f){if(pending.compareAndSet(null,f))wake.run();}
 @Override public boolean canReserveBeforeNativeGrant(long now){var v=fence.view();return pending.get()==null&&v!=null&&(v.phase()==MeltwaterOutstandingFence.Phase.IDLE||v.phase()==MeltwaterOutstandingFence.Phase.RELEASED)&&now>=v.next();}
 /** Worker on journal-owning thread before grant publication; reserves exact native float. */
 @Override public boolean reserveBeforeNativeGrant(UUID opportunity,long now)throws IOException{return pending.get()==null&&fence.reserve(opportunity,now);}
 @Override public boolean expireUnclaimed(UUID opportunity,long now)throws IOException{return pending.get()==null&&fence.currentReservation(opportunity)&&fence.terminal(opportunity,ZERO,now,true);}
 /** Worker drains bounded native observation, no native world access or fabricated terminal. */
 @Override public boolean hasPending(){return pending.get()!=null;}
 @Override public boolean drainOne()throws IOException{var f=pending.get();if(f==null)return false;boolean ok=switch(f.kind()){case SPAWNED->fence.spawned(f.opportunity(),f.entity(),f.at());case EMPTY,TERMINAL->fence.terminal(f.opportunity(),f.entity(),f.at(),true);};if(ok)pending.compareAndSet(f,null);return ok;}
}
