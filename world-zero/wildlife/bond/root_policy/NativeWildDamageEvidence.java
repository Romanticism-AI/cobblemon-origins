package origins.partybond.root;

import java.util.UUID;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_3218;

/** Pinned Cobblemon field-only proof. Never an admission for battle HP, capture weakening, persistent PokeData or reward. */
final class NativeWildDamageEvidence {
    enum Domain { FIELD_ENTITY_ONLY;
        boolean battleHpProven(){return false;}
        boolean captureWeakeningProven(){return false;}
        boolean persistentPokemonHpProven(){return false;}
        String displayLabel(){return "Field HP";}
    }
    record Snapshot(PokemonEntity entity,Object pokemon,class_3218 world,UUID entityId,UUID pokemonId,int tick,
        float worldHealth,float worldAbsorption,int pokemonHealth,int pokemonMax){}
    record FieldKey(PokemonEntity entity,class_3218 world,int tick,float hp,float abs,float postHp,float postAbs){}
    static final class Evidence{
        private final Snapshot before,after;
        private Evidence(Snapshot b,Snapshot a){before=b;after=a;}
        Domain domain(){return Domain.FIELD_ENTITY_ONLY;}
        boolean battleHpProven(){return domain().battleHpProven();}
        boolean captureWeakeningProven(){return domain().captureWeakeningProven();}
        boolean persistentPokemonHpProven(){return domain().persistentPokemonHpProven();}
        float worldHealthBefore(){return before.worldHealth;}
        float worldHealthAfter(){return after.worldHealth;}
        int pokemonHealthBefore(){return before.pokemonHealth;}
        int pokemonHealthAfter(){return after.pokemonHealth;}
        // Explicit labels for future UI: never conflate these two independent units.
        String displayLabel(){return domain().displayLabel();}
        FieldKey fieldKey(){return new FieldKey(before.entity,before.world,before.tick,before.worldHealth,before.worldAbsorption,after.worldHealth,after.worldAbsorption);}
        float worldAbsorptionAfter(){return after.worldAbsorption;}
        boolean confirmedTarget(class_3218 world,PokemonEntity target,int tick){
            return before.world==world&&before.entity==target&&before.tick==tick
                &&(double)before.worldHealth-after.worldHealth+(double)before.worldAbsorption-after.worldAbsorption>0;
        }
        boolean sameField(PokemonEntity victim,int tick,float hp,float abs,float post,float postAbs){
            return before.entity==victim&&before.tick==tick&&before.worldHealth==hp&&before.worldAbsorption==abs
                &&after.worldHealth==post&&after.worldAbsorption==postAbs;
        }
    }
    static boolean dataBoundary(float before,float after,int dataBefore,int dataAfter,int max){
        return Float.isFinite(before)&&Float.isFinite(after)&&before>0&&after>=0&&after<=before&&max>0
            &&dataBefore>0&&dataBefore<=max&&dataAfter>=0&&dataAfter<=max
            &&(after==0?dataAfter==0:dataBefore==dataAfter);
    }
    static Snapshot observe(class_3218 w,PokemonEntity e,int tick,boolean prior){
        if(w==null||e==null||tick<0||!w.method_8503().method_18854()||w.method_8503().method_3780()!=tick||e.method_37908()!=w
            ||e.getBattleId()!=null||e.isBattling()||e.isBattleClone()||e.method_6139()!=null
            ||prior&&(!e.method_5805()||e.method_31481()||w.method_14190(e.method_5667())!=e))return null;
        var p=e.getPokemon();if(p==null||p.getEntity()!=e||p.isBattleClone()||p.isPlayerOwned()||p.isNPCOwned()||p.getOwnerUUID()!=null
            ||p.getOriginalTrainer()!=null||p.getStoreCoordinates().get()!=null)return null;
        float hp=e.method_6032(),abs=e.method_6067();
        if(!Float.isFinite(hp)||!Float.isFinite(abs)||hp<0||abs<0||prior&&hp<=0||p.getMaxHealth()<=0
            ||p.getCurrentHealth()<0||p.getCurrentHealth()>p.getMaxHealth()||prior&&p.getCurrentHealth()<=0)return null;
        return new Snapshot(e,p,w,e.method_5667(),p.getUuid(),tick,hp,abs,p.getCurrentHealth(),p.getMaxHealth());
    }
    static Evidence settle(Snapshot b,Snapshot a){
        if(b==null||a==null||b.entity==null||b.pokemon==null||b.world==null||b.entityId==null||b.pokemonId==null
            ||b.entity!=a.entity||b.pokemon!=a.pokemon||b.world!=a.world||!b.entityId.equals(a.entityId)||!b.pokemonId.equals(a.pokemonId)
            ||b.tick!=a.tick||b.pokemonMax!=a.pokemonMax||!Float.isFinite(b.worldAbsorption)||!Float.isFinite(a.worldAbsorption)
            ||b.worldAbsorption<0||a.worldAbsorption<0||a.worldAbsorption>b.worldAbsorption
            ||!dataBoundary(b.worldHealth,a.worldHealth,b.pokemonHealth,a.pokemonHealth,b.pokemonMax))return null;
        return new Evidence(b,a);
    }
    private NativeWildDamageEvidence(){}
}
