package origins.nativeproof;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.stats.Stats;
import com.cobblemon.mod.common.api.moves.Moves;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.*;
import com.cobblemon.mod.common.pokemon.properties.UncatchableProperty;
import java.util.*;
import net.minecraft.class_3218;
/** Actual native stock boss specimen preparation. No admission, insertion, or battle. */
final class GuardianSelectedSpecimenFactory {
 record Target(String species,int level,String ability,List<GuardianLoadoutSpec.MoveSpec> moves,boolean alpha,int x,int y,int z){Target{moves=List.copyOf(moves);}}
    static final List<Stats> PERMANENT=List.of(Stats.HP,Stats.ATTACK,Stats.DEFENCE,Stats.SPECIAL_ATTACK,Stats.SPECIAL_DEFENCE,Stats.SPEED);
    static PokemonProperties properties(Target p){
        var props=new PokemonProperties();props.setSpecies(p.species());props.setLevel(p.level());props.setAbility(p.ability());props.setNature("serious");props.setShiny(false);props.setAlpha(p.alpha());props.setScaleModifier(1.0f);props.setOriginalTrainerType(OriginalTrainerType.NONE);
        var ivs=new IVs();var evs=new EVs();for(var stat:PERMANENT){ivs.set(stat,15);evs.set(stat,0);}props.setIvs(ivs);props.setEvs(evs);
        props.setMoves(p.moves().stream().map(GuardianLoadoutSpec.MoveSpec::id).toList());props.setCustomProperties(List.of(UncatchableProperty.INSTANCE.uncatchable()));return props;
    }
    static PokemonEntity build(class_3218 world,Target spec){
        try{
            var entity=properties(spec).createEntity(world,null);var p=entity.getPokemon();if(p==null||p.getSpecies()==null||p.getForm()!=p.getSpecies().getStandardForm())return null;
            // Native learned move legality is also checked at runtime, not only from offline registry.
            var learned=p.getForm().getMoves().getLevelUpMovesUpTo(spec.level());
            p.getMoveSet().clear();
            for(int i=0;i<spec.moves().size();i++){
                var s=spec.moves().get(i);var t=Moves.getByName(s.id());
                if(t==null||t.getPp()!=s.pp()||!learned.contains(t)){System.err.println("GUARDIAN_DIAG move "+s+" "+t+" learned="+learned);return null;}
                p.getMoveSet().setMove(i,t.create());
            }
            p.setScaleModifier(1f);p.setAlpha(spec.alpha());p.setCurrentHealth(p.getMaxHealth());UncatchableProperty.INSTANCE.uncatchable().apply(entity);
            entity.method_5814(spec.x()+.5,spec.y(),spec.z()+.5);entity.method_5977(true);entity.method_5971();
            if(!shape(spec,p)||!entity.isUncatchable()||!p.isUncatchable()){System.err.println("GUARDIAN_DIAG shape "+spec+" actual="+p.getAbility().getName()+" nature="+p.getNature().getName()+" alpha="+p.isAlpha()+" scale="+p.getScaleModifier()+" catch="+entity.isUncatchable()+"/"+p.isUncatchable()+" health="+p.getCurrentHealth()+"/"+p.getMaxHealth()+" iv="+p.getIvs()+" ev="+p.getEvs()+" moves="+p.getMoveSet().getMovesWithNulls());return null;}return entity;
        }catch(RuntimeException|LinkageError denied){denied.printStackTrace();return null;}
    }
    static boolean shape(Target spec,Pokemon p){
        try{
            if(p==null||p.getSpecies()==null||p.getAbility()==null||!spec.ability().equals(p.getAbility().getName())||p.isAlpha()!=spec.alpha()||p.getShiny()||Float.compare(p.getScaleModifier(),1f)!=0||!"serious".equals(p.getNature().getName().method_12832()))return false;
            for(var s:PERMANENT)if(p.getIvs().getEffectiveBattleIV(s)!=15||p.getEvs().getOrDefault(s)!=0)return false;
            var moves=new ArrayList<GuardianLoadoutObservation.MoveRead>();for(var m:p.getMoveSet().getMovesWithNulls())moves.add(m==null?null:new GuardianLoadoutObservation.MoveRead(m.getName(),m.getCurrentPp(),m.getMaxPp()));
            return GuardianLoadoutObservation.compare(new GuardianLoadoutSpec.Target(spec.species(),spec.level(),spec.moves()),p.getSpecies().getResourceIdentifier().toString(),p.getForm()==p.getSpecies().getStandardForm(),p.getLevel(),new GuardianLoadoutObservation.Readiness(p.getCurrentHealth(),p.getMaxHealth(),p.getStatus()!=null,!p.heldItem().method_7960()),moves)==GuardianLoadoutObservation.Result.MATCH;
        }catch(RuntimeException|LinkageError denied){return false;}
    }
}
