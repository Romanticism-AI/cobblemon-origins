package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.battles.dispatch.*;
import com.cobblemon.mod.common.battles.interpreter.instructions.*;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.pokemon.Pokemon;
import kotlin.jvm.functions.Function0;
import java.util.*;

/** Explicitly inert without future reviewed native host attach and candidate
 * mixin installation. Keeps stock deferred closure exactly once, even upon refusal. */
public final class GuardianMultiHpBoundary {
    public interface DamageMounted{} public interface HealMounted{} public interface InstructionMounted{} public interface SetterMounted{} public interface FaintMounted{}
    static boolean transformed(){return DamageMounted.class.isAssignableFrom(DamageInstruction.class)&&HealMounted.class.isAssignableFrom(HealInstruction.class)&&InstructionMounted.class.isAssignableFrom(InstructionSet.class)&&SetterMounted.class.isAssignableFrom(Pokemon.class)&&FaintMounted.class.isAssignableFrom(FaintInstruction.class);}
    private static final Map<PokemonBattle,GuardianMultiEvidence> active=new IdentityHashMap<>();
    private record Context(InstructionSet set,InterpreterInstruction instruction,PokemonBattle battle) {}
    private static final ThreadLocal<Context> scheduling=new ThreadLocal<>();
    static final class WriteFence {
        final Object expected;
        int count;
        WriteFence(Object expected){this.expected=expected;}
        boolean observe(Object observed){if(expected!=observed)return false;count++;return count==1;}
        boolean exactlyOne(){return count==1;}
    }
    private static final ThreadLocal<WriteFence> writing=new ThreadLocal<>();
    private GuardianMultiHpBoundary(){}
    static synchronized boolean attach(PokemonBattle b,GuardianMultiEvidence review){
        if(b==null||review==null||!review.attachedTo(b)||active.containsKey(b)||active.size()>=128)return false;
        active.put(b,review);return true;
    }
    static synchronized void detach(PokemonBattle b){active.remove(b);}
    private static synchronized GuardianMultiEvidence get(PokemonBattle b){return active.get(b);}
    private static synchronized List<GuardianMultiEvidence> snapshot(){return List.copyOf(active.values());}
    public static void invoke(InstructionSet set,InterpreterInstruction instruction,PokemonBattle b){
        if(instruction instanceof HealInstruction&&get(b)!=null||instruction instanceof FaintInstruction&&(get(b)!=null||GuardianSoloDamageEvidence.find(b)!=null)){
            Context old=scheduling.get();
            scheduling.set(new Context(set,instruction,b));
            try{instruction.invoke(b);}
            finally{if(old==null)scheduling.remove();else scheduling.set(old);}
        }else instruction.invoke(b);
    }
    public static <T> Function0<T> damage(PokemonBattle b,DamageInstruction instruction,BattlePokemon target,Function0<T> stock){
        var review=get(b);
        if(target==null)return stock;
        if(review==null){var solo=GuardianSoloDamageEvidence.find(b);return solo==null?stock:solo.wrap(instruction,target,stock);}
        return ()->execute(review,b,target,stock,
            ()->review.beforeHpWrite(instruction),()->review.afterHpWrite(instruction));
    }
    /** Pinned stock lethal ordering: FaintInstruction's dispatchFuture
     * performs the first HP-zero write before DamageInstruction's delayed
     * duplicate setter. Bind it only to the unique exact preceding direct
     * lethal DamageInstruction in the same native InstructionSet/Move. */
    public static <T> Function0<T> faint(PokemonBattle b,FaintInstruction instruction,Function0<T> stock){
        var c=scheduling.get();if(c==null||c.instruction()!=instruction||c.battle()!=b||instruction==null)return stock;
        try{
            var set=c.set();var target=instruction.getFaintingPokemon();
            if(target==null||instruction.getMessage().battlePokemon(0,b)!=target||!(set.getMostRecentCauser(instruction) instanceof MoveInstruction move))return stock;
            var all=set.getInstructions();int end=all.indexOf(instruction),start=all.indexOf(move);
            if(start<0||end<=start||move.getInstructionSet()!=set)return stock;
            DamageInstruction exact=null;
            for(int i=start+1;i<end;i++)if(all.get(i) instanceof DamageInstruction d&&d.getExpectedTarget()==target){
                if(exact!=null||d.getInstructionSet()!=set||d.getActor().getBattle()!=b||d.getPrivateMessage().hasOptionalArgument("from")||d.getPublicMessage().hasOptionalArgument("from")
                    ||!Set.of("0","0 fnt").contains(d.getPrivateMessage().argumentAt(1))||d.getPublicMessage().battlePokemon(0,b)!=target||set.getMostRecentCauser(d)!=move)return stock;
                exact=d;
            }
            return exact==null?stock:damage(b,exact,target,stock);
        }catch(RuntimeException|LinkageError denied){return stock;}
    }
    public static <T> Function0<T> heal(PokemonBattle b,HealInstruction instruction,Function0<T> stock){
        var review=get(b);var c=scheduling.get();
        if(review==null)return stock;
        BattlePokemon mon=null;
        try{mon=instruction.getPrivateMessage().battlePokemon(0,b);}catch(RuntimeException|LinkageError ignored){}
        if(mon==null||c==null||c.instruction()!=instruction||c.battle()!=b){
            if(mon!=null)review.otherHpWrite(mon);
            return stock; // central setter still invalidates any pending wound
        }
        BattlePokemon target=mon;
        return ()->execute(review,b,target,stock,
            ()->review.beforeHealWrite(c.set(),instruction),()->review.afterHealWrite(c.set(),instruction));
    }
    @FunctionalInterface interface Boundary { boolean test(); }
    private static <T> T execute(GuardianMultiEvidence review,PokemonBattle b,BattlePokemon target,
                                Function0<T> stock,Boundary before,Boundary after){
        WriteFence fence=null;boolean accepted=false,finished=false;
        try{
            if(get(b)==review&&writing.get()==null&&review.attachedTo(b)&&before.test()){
                fence=new WriteFence(target.getEffectedPokemon());
                writing.set(fence);accepted=true;
            }else review.otherHpWrite(target);
        }catch(RuntimeException|LinkageError ignored){review.retire();}
        try{T result=stock.invoke();finished=true;return result;}
        finally{
            if(accepted){
                writing.remove();
                try{if(finished&&fence.exactlyOne())after.test();else review.retire();}
                catch(RuntimeException|LinkageError ignored){review.retire();}
            }
        }
    }
    static WriteFence soloBegin(Pokemon target){
        if(target==null||writing.get()!=null)return null;
        var fence=new WriteFence(target);writing.set(fence);return fence;
    }
    static void soloEnd(WriteFence fence){if(writing.get()==fence)writing.remove();}
    /** Central setter injection HEAD observes even writes outside the
     * Damage/Heal closures; no setter call or HP mutation is made here. */
    public static void setter(Pokemon observed){
        var fence=writing.get();
        if(fence!=null&&fence.observe(observed))return;
        for(var review:snapshot())try{review.otherHpWrite(observed);}
        catch(RuntimeException|LinkageError ignored){review.retire();}
    }
}
