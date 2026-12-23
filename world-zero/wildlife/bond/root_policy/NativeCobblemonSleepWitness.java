package origins.partybond.root;

import java.util.UUID;
import com.cobblemon.mod.common.CobblemonMemories;
import com.cobblemon.mod.common.api.pokemon.status.Statuses;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.pokemon.status.PersistentStatusContainer;
import net.minecraft.class_3218;

/** Native Cobblemon stock sleep, not animation or a caller-supplied flag.
 * Released GoToSleepTask.create sets actual SLEEP status and true
 * POKEMON_SLEEPING brain memory. Both are required; never creates sleep. */
final class NativeCobblemonSleepWitness {
 static final class Sleep{
  private final class_3218 world;private final PokemonEntity entity;private final Pokemon pokemon;private final UUID id;private final PersistentStatusContainer status;private final Object brain;private final int observed;
  private Sleep(class_3218 w,PokemonEntity e,Pokemon p,PersistentStatusContainer status,Object brain,int t){world=w;entity=e;pokemon=p;id=p.getUuid();this.status=status;this.brain=brain;observed=t;}
  boolean same(Sleep s){return s!=null&&world==s.world&&entity==s.entity&&pokemon==s.pokemon&&id.equals(s.id)&&status==s.status&&brain==s.brain&&s.observed>=observed;}
  UUID pokemon(){return id;}
 }
 static Sleep observe(class_3218 w,PokemonEntity e,int tick){
  try{
   if(w==null||e==null||!w.method_8503().method_18854()||w.method_8503().method_3780()!=tick||e.method_37908()!=w||!e.method_5805()||e.method_31481()||w.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return null;
   var p=e.getPokemon();if(p==null||p.getEntity()!=e||p.getUuid()==null||p.getUuid().equals(new UUID(0,0))||p.isBattleClone()||p.isPlayerOwned()||p.isNPCOwned()||p.getOwnerUUID()!=null||p.getOriginalTrainer()!=null||p.getStoreCoordinates().get()!=null||p.getCurrentHealth()<=0)return null;
   var status=p.getStatus();var brain=e.method_18868();
   if(status==null||status.getStatus()!=Statuses.SLEEP||status.isExpired()||brain==null||!Boolean.TRUE.equals(brain.method_18904(CobblemonMemories.POKEMON_SLEEPING).orElse(false)))return null;
   return p.getStatus()==status&&!status.isExpired()&&e.method_18868()==brain&&Boolean.TRUE.equals(brain.method_18904(CobblemonMemories.POKEMON_SLEEPING).orElse(false))?new Sleep(w,e,p,status,brain,tick):null;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
}
