package origins.nativeproof;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.util.*;
import net.minecraft.*;

/** Exact native cleanup primitive; caller must supply independently approved
 * original selection and seat safety. Never issues signed retirement or
 * authorizes newly admitted actors. Loaded absence alone is not durability. */
final class GuardianSelectedIdleAbsence {
    record Original(PokemonEntity entity,UUID entityId,UUID pokemonId){}
    static Set<UUID> identities(List<Original> originals){
        if(originals==null||originals.isEmpty()||originals.size()>2)return null;
        var ids=new HashSet<UUID>();
        for(var o:originals)if(o==null||o.entity()==null||o.entityId()==null||o.pokemonId()==null||!ids.add(o.entityId())||!ids.add(o.pokemonId()))return null;
        return Set.copyOf(ids);
    }
    static boolean absent(class_3218 w,Set<UUID> ids){
        if(w==null||ids==null||ids.isEmpty()||!w.method_8503().method_18854())return false;
        try{int n=0;for(var d:w.method_8503().method_3738())for(var e:d.method_27909()){
            if(++n>8192||ids.contains(e.method_5667()))return false;
            if(e instanceof PokemonEntity p&&(p.getPokemon()==null||ids.contains(p.getPokemon().getUuid())))return false;
        }
        for(var d:w.method_8503().method_3738())for(var id:ids)if(d.method_14190(id)!=null)return false;
        return true;}catch(RuntimeException|LinkageError refused){return false;}
    }
    static boolean remove(class_3218 w,List<Original> originals){
        var ids=identities(originals);if(w==null||ids==null||!w.method_8503().method_18854())return false;
        try{
            for(var o:originals){
                var e=o.entity();if(!GuardianSelectedNativeGuard.marked(e)||e.getPokemon()==null||e.getPokemon().getOwnerUUID()!=null||!e.method_5667().equals(o.entityId())||!e.getPokemon().getUuid().equals(o.pokemonId())||e.isBattling()||e.getBattleId()!=null)return false;
                var actual=w.method_14190(o.entityId());if(actual!=null&&actual!=e)return false;
                for(var d:w.method_8503().method_3738())if(d!=w&&d.method_14190(o.entityId())!=null)return false;
            }
            // Refuse unrelated loaded UUID alias before any write.
            int n=0;for(var d:w.method_8503().method_3738())for(var e:d.method_27909()){
                if(++n>8192)return false;
                if(ids.contains(e.method_5667())&&originals.stream().noneMatch(o->o.entity()==e&&o.entityId().equals(e.method_5667())))return false;
                if(e instanceof PokemonEntity p&&(p.getPokemon()==null||ids.contains(p.getPokemon().getUuid())&&originals.stream().noneMatch(o->o.entity()==p&&o.pokemonId().equals(p.getPokemon().getUuid()))))return false;
            }
            for(var o:originals)if(w.method_14190(o.entityId())==o.entity())o.entity().method_31472();
            return absent(w,ids);
        }catch(RuntimeException|LinkageError refused){return false;}
    }
    /** Explicit exact native force-save. Detached scanner must later verify
     * actual durable entity-region roster and saved world clock. */
    static boolean flush(class_3218 w,Set<UUID> ids){
        if(!absent(w,ids))return false;
        try{return w.method_8503().method_3723(false,true,true)&&absent(w,ids);}catch(RuntimeException|LinkageError refused){return false;}
    }
}
