package origins.nativeproof;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.stats.Stats;
import com.cobblemon.mod.common.api.moves.Moves;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.*;
import com.cobblemon.mod.common.pokemon.properties.UncatchableProperty;
import java.util.*;
import net.minecraft.*;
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
                // MoveTemplate.getMaxPp() is the fully raised (8/5) PP cap; reviewed values are base PP.
                if(t==null||t.getPp()!=s.pp()||!learned.contains(t))return null;
                p.getMoveSet().setMove(i,t.create());
            }
            p.setScaleModifier(1f);p.setAlpha(spec.alpha());p.setCurrentHealth(p.getMaxHealth());UncatchableProperty.INSTANCE.uncatchable().apply(entity);
            entity.method_5814(spec.x()+.5,spec.y(),spec.z()+.5);entity.method_5977(true);entity.method_5971();
            return shape(spec,p)&&entity.isUncatchable()&&p.isUncatchable()&&GuardianSelectedNativeGuard.mark(entity)?entity:null;
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    /** A stationary NoAI stock entity is not necessarily marked grounded.
     * Request one real downward stock collision, never set the ground flag.
     * The exact inserted original must already fit the signed seat, and the
     * displaced box must be blocked by native collision support. */
    static boolean confirmGroundContact(class_3218 w,Target spec,PokemonEntity e){
        try{
            if(w==null||e==null||!w.method_8503().method_18854()||e.method_37908()!=w||w.method_14190(e.method_5667())!=e||e.getPokemon()==null||e.getPokemon().getEntity()!=e||!e.isUncatchable()||e.isBattling()||e.getBattleId()!=null||e.field_5960||Math.abs(e.method_23317()-spec.x()-.5)>1e-6||Math.abs(e.method_23318()-spec.y())>1e-6||Math.abs(e.method_23321()-spec.z()-.5)>1e-6)return false;
            var b=e.method_5829();if(!w.method_8587(e,b)||!w.method_8333(e,b,x->x instanceof class_1309&&x.method_5805()).isEmpty())return false;
            var below=new class_238(b.field_1323,b.field_1322-.0625,b.field_1321,b.field_1320,b.field_1325-.0625,b.field_1324);
            if(w.method_8587(e,below)||!w.method_8333(e,below,x->x instanceof class_1309&&x.method_5805()).isEmpty())return false;
            if(!e.method_24828())e.method_5784(class_1313.field_6308,new class_243(0,-.0625,0));
            var after=e.method_5829();return (e.method_24828()||hoverSupported(w,spec,e))&&!e.field_5960&&b.equals(after)&&w.method_8587(e,after)&&Math.abs(e.method_23318()-spec.y())<=1e-6;
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    /** Only the two exact selected Magnemite profiles can float above the
     * same dry support without a ground flag. Released native species is
     * flying/nonwalking; no generic airborne or other-species exception. */
    static boolean hoverSupported(class_3218 w,Target t,PokemonEntity e){try{
        if(w==null||t==null||e==null||!"cobblemon:magnemite".equals(t.species())||!(t.alpha()&&t.level()==7||!t.alpha()&&t.level()==6)||!e.canFly()||e.canWalk()||e.method_37908()!=w||w.method_14190(e.method_5667())!=e||e.getPokemon()==null||e.getPokemon().getEntity()!=e||!e.isUncatchable()||e.isBattling()||e.field_5960||Math.abs(e.method_23317()-t.x()-.5)>1e-6||Math.abs(e.method_23318()-t.y())>1e-6||Math.abs(e.method_23321()-t.z()-.5)>1e-6)return false;
        var b=e.method_5829();var below=new class_238(b.field_1323,b.field_1322-.0625,b.field_1321,b.field_1320,b.field_1325-.0625,b.field_1324);
        return w.method_8587(e,b)&&!w.method_8587(e,below)&&w.method_8333(e,b,x->x instanceof class_1309&&x.method_5805()).isEmpty()&&w.method_8333(e,below,x->x instanceof class_1309&&x.method_5805()).isEmpty();
    }catch(RuntimeException|LinkageError denied){return false;}}
    static boolean shape(Target spec,Pokemon p){
        try{
            if(p==null||p.getSpecies()==null||p.getAbility()==null||!spec.ability().equals(p.getAbility().getName())||p.isAlpha()!=spec.alpha()||p.getShiny()||Float.compare(p.getScaleModifier(),1f)!=0||!"serious".equals(p.getNature().getName().method_12832()))return false;
            for(var s:PERMANENT)if(p.getIvs().getEffectiveBattleIV(s)!=15||p.getEvs().getOrDefault(s)!=0)return false;
            var moves=new ArrayList<GuardianLoadoutObservation.MoveRead>();for(var m:p.getMoveSet().getMovesWithNulls())moves.add(m==null?null:new GuardianLoadoutObservation.MoveRead(m.getName(),m.getCurrentPp(),m.getMaxPp()));
            return GuardianLoadoutObservation.compare(new GuardianLoadoutSpec.Target(spec.species(),spec.level(),spec.moves()),p.getSpecies().getResourceIdentifier().toString(),p.getForm()==p.getSpecies().getStandardForm(),p.getLevel(),new GuardianLoadoutObservation.Readiness(p.getCurrentHealth(),p.getMaxHealth(),p.getStatus()!=null,!p.heldItem().method_7960()),moves)==GuardianLoadoutObservation.Result.MATCH;
        }catch(RuntimeException|LinkageError denied){return false;}
    }
}
