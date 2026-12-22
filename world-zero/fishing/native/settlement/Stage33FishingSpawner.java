package origins.fishing;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import static origins.fishing.FrostpinePsyduckReadiness.*;
import java.util.*;
import net.minecraft.*;
/** Separate exact Stage33 physical F005 review candidate. Not a managed capture mode or activated runtime. */
final class Stage33FishingSpawner{
 private static final String ACTIVE_RUNTIME=null;
 private static final class_2960 ID=class_2960.method_60655("cobblemon","psyduck");
 private static final class_238 OCCUPANCY=new class_238(X-LOCAL,Y-2,Z-LOCAL,X+LOCAL,Y+3,Z+LOCAL);
 interface Host extends Stage33FishingNativeProof.Host{
  /** Actual common FISHING STARTED scope and separate exact site/bobber durable lease. */
  boolean exactSharedStartedAndPacedOpportunity(class_3218 w,Stage33FishingNativeProof.ReadyToken ready,F005ManagedHandoff.Offer offer);
  void observedSpawn(Stage33FishingNativeProof.SpawnToken token);
  void observedKnownEmpty(Stage33FishingNativeProof.EmptyObservation token);
  void quarantineUncertain(class_3218 w,UUID bobber);
 }
 private final class_3218 world;private final PrivateMeltwaterLeaseService durable;private final Host host;private boolean busy;
 private Stage33FishingSpawner(class_3218 w,PrivateMeltwaterLeaseService d,Host host){world=w;durable=d;this.host=host;}
 static Stage33FishingSpawner explicitReview(boolean enabled,class_3218 world,PrivateMeltwaterLeaseService durable,Host host){if(!enabled)return null;if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved Stage33 native fishing spawn runtime");return new Stage33FishingSpawner(Objects.requireNonNull(world),Objects.requireNonNull(durable),Objects.requireNonNull(host));}
 void accept(Stage33FishingNativeProof.ReadyToken ready,F005ManagedHandoff.Offer offer){
  if(busy||offer==null||ready==null||!world.method_8503().method_18854()||!Stage33FishingNativeProof.sameReady(ready,offer)||!FinalMeltwaterPhysicalReview.inspect(world,host)||!host.exactSharedStartedAndPacedOpportunity(world,ready,offer))return;
  if(!offer.consume()||!durable.claimNativeSpawn(offer.lease(),offer.key()))return;busy=true;PokemonEntity specimen=null;boolean success=false;
  try{
   if(!placementStillClear(world))return;var species=PokemonSpecies.getByIdentifier(ID);if(species==null||!ID.equals(species.getResourceIdentifier())||species.getStandardForm()==null)return;
   // Historical no-capture physical review species only; the actual managed
   // water-mode capture/battle provider must be separately signed and joined.
   specimen=PokemonProperties.Companion.parse("cobblemon:psyduck level=3 uncatchable").createEntity(world);specimen.method_5814(X,Y,Z);
   UUID entity=specimen.method_5667(),pokemon=specimen.getPokemon().getUuid();if(!Stage33FishingNativeProof.uuid(entity)||!Stage33FishingNativeProof.uuid(pokemon)||entity.equals(pokemon)||world.method_14190(entity)!=null||!MeltwaterF005Spawn.contained(specimen.method_5829())||!placementStillClear(world)||!world.method_8587(specimen,specimen.method_5829())||!offer.current()||!host.exactSharedStartedAndPacedOpportunity(world,ready,offer)||!durable.stillClaimedForSpawn(offer.lease(),offer.key()))return;
   if(!world.method_8649(specimen))return;
   var local=world.method_8333(null,OCCUPANCY,e->e instanceof PokemonEntity&&!e.method_31481());if(world.method_14190(entity)!=specimen||local.size()!=1||local.getFirst()!=specimen)return;
   var token=Stage33FishingNativeProof.afterActualInsertion(host,ready,offer,specimen);if(token==null)return;
   // Host queues opaque genuine native token; it alone schedules explicit
   // native flush + immutable readback offthread and paid owner settlement.
   success=true;host.observedSpawn(token);
  }catch(RuntimeException|LinkageError uncertain){if(success)host.quarantineUncertain(world,offer.key().bobber());/* no fallback or retry */}
  finally{
   try{
    if(!success){
     if(specimen!=null&&!specimen.method_31481())specimen.method_31472();
     var empty=Stage33FishingNativeProof.observeEmpty(ready,offer,specimen);
     if(empty==null)host.quarantineUncertain(world,offer.key().bobber());else host.observedKnownEmpty(empty);
    }
   }catch(RuntimeException|LinkageError uncertain){host.quarantineUncertain(world,offer.key().bobber());}finally{busy=false;}
  }
 }
}
