package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.events.battles.BattleFaintedEvent;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.*;
import com.cobblemon.mod.common.battles.dispatch.InstructionSet;
import com.cobblemon.mod.common.battles.interpreter.instructions.*;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.util.*;

/** TEST-ONLY observer for actual stock 2+2 mock battles. Production
 * GuardianMultiEvidence's dedicated/authenticated reservation is never replaced.
 * Witnesses precisely one stock first lethal setter and feeds only its detached
 * Contributions value object, never the native production session/receipt. */
public final class GuardianDuoMockContributionProbe{
 public interface SetMounted{} public interface FaintMounted{}
 private record Context(InstructionSet set,PokemonBattle battle){}
 private record Source(DamageInstruction damage,MoveInstruction move,BattlePokemon actor,BattlePokemon target,int turn){}
 private record Faint(Source source,int before,int after){}
 private static final ThreadLocal<Context> context=new ThreadLocal<>();
 private static GuardianDuoMockContributionProbe active;
 private final PokemonBattle battle;private final PlayerBattleActor first,second;private final PokemonBattleActor guardian,support;private final GuardianMultiEvidence.Contributions evidence;
 private final Map<FaintInstruction,Source> pending=new IdentityHashMap<>();private final Map<BattlePokemon,Faint> captured=new IdentityHashMap<>();private final Set<BattlePokemon> fired=Collections.newSetFromMap(new IdentityHashMap<>());
 private final List<GuardianMultiEvidence.DirectChange> changes=new ArrayList<>();private boolean uncertain;
 private GuardianDuoMockContributionProbe(PokemonBattle b,PlayerBattleActor first,PlayerBattleActor second,PokemonBattleActor guardian,PokemonBattleActor support){
  battle=b;this.first=first;this.second=second;this.guardian=guardian;this.support=support;evidence=new GuardianMultiEvidence.Contributions(first,second,guardian.getPokemon(),support.getPokemon());
 }
 static GuardianDuoMockContributionProbe attach(PokemonBattle b,PlayerBattleActor first,PlayerBattleActor second,PokemonBattleActor guardian,PokemonBattleActor support){
  if(active!=null||b==null||!b.isPvW()||b.getEnded()||BattleRegistry.getBattle(b.getBattleId())!=b||!SetMounted.class.isAssignableFrom(InstructionSet.class)||!FaintMounted.class.isAssignableFrom(FaintInstruction.class)||b.getFormat().getBattleType().getActorsPerSide()!=2||!Arrays.equals(b.getSide1().getActors(),new Object[]{first,second})||!Arrays.equals(b.getSide2().getActors(),new Object[]{guardian,support}))throw new IllegalStateException("exact detached duo probe refused");
  active=new GuardianDuoMockContributionProbe(b,first,second,guardian,support);return active;
 }
 private boolean current(PokemonBattle b){return active==this&&!uncertain&&b==battle&&!b.getEnded()&&BattleRegistry.getBattle(b.getBattleId())==b;}
 public static void begin(InstructionSet set,PokemonBattle b){var p=active;if(p==null||!p.current(b))return;if(context.get()!=null){p.uncertain=true;return;}context.set(new Context(set,b));}
 public static void end(InstructionSet set,PokemonBattle b){var c=context.get();if(c!=null&&c.set()==set&&c.battle()==b)context.remove();}
 public static void schedule(FaintInstruction i,PokemonBattle b){
  var p=active;var c=context.get();if(p==null||c==null||c.battle()!=b||!p.current(b))return;
  try{
   var target=i.getFaintingPokemon();if(target!=p.guardian.getPokemon()&&target!=p.support.getPokemon())return;
   var set=c.set();var all=set.getInstructions();var cause=set.getMostRecentCauser(i);
   if(!(cause instanceof MoveInstruction move)||move.getInstructionSet()!=set||move.getMove()==null||move.getTargetPokemon()!=target||!move.getSpreadTargets().isEmpty()||i.getMessage().battlePokemon(0,b)!=target)return;
   var source=move.getUserPokemon();if(source==null||(source.getActor()!=p.first&&source.getActor()!=p.second)||source.getActor().getPokemonList().size()!=1||source.getActor().getPokemonList().getFirst()!=source)return;
   int begin=all.indexOf(move),end=all.indexOf(i);if(begin<0||end<=begin)return;
   DamageInstruction exact=null;
   for(int j=begin+1;j<end;j++)if(all.get(j) instanceof DamageInstruction d&&d.getExpectedTarget()==target){
    if(exact!=null||d.getInstructionSet()!=set||d.getActor().getBattle()!=b||set.getMostRecentCauser(d)!=move||d.getPrivateMessage().hasOptionalArgument("from")||d.getPublicMessage().hasOptionalArgument("from")||!Set.of("0","0 fnt").contains(d.getPrivateMessage().argumentAt(1))||d.getPublicMessage().battlePokemon(0,b)!=target)return;
    exact=d;
   }
   if(exact!=null&&p.pending.put(i,new Source(exact,move,source,target,b.getTurn()))!=null)p.uncertain=true;
  }catch(RuntimeException|LinkageError x){p.uncertain=true;}
 }
 public static void stockSetter(Pokemon actual,int value,FaintInstruction i,PokemonBattle b){
  // The fixture observes; it never changes the setter's target or requested HP.
  var p=active;var s=p==null?null:p.pending.remove(i);int before=actual.getCurrentHealth();boolean valid=p!=null&&s!=null&&p.current(b)&&s.target()==i.getFaintingPokemon()&&s.target().getEffectedPokemon()==actual&&s.turn()==b.getTurn()&&value==0&&before>0;
  actual.setCurrentHealth(value);
  if(!valid)return;
  int after=actual.getCurrentHealth();if(after!=0||!p.evidence.hit(s.damage(),s.actor().getActor(),s.target(),before,after,s.turn(),s.move().getMove().getName())||p.captured.put(s.target(),new Faint(s,before,after))!=null)p.uncertain=true;
  else p.changes.add(new GuardianMultiEvidence.DirectChange("attack",s.actor().getActor()==p.first?"first":"second",s.target()==p.guardian.getPokemon()?"guardian":"support",s.move().getMove().getName(),s.turn(),before,after));
 }
 void fainted(BattleFaintedEvent e){
  if(e.getBattle()!=battle)return;var target=e.getKilled();if(target!=guardian.getPokemon()&&target!=support.getPokemon())return;
  var f=captured.get(target);if(f==null||target.getHealth()!=0||target.getFaintedAt()==null||target.getFaintedAt()<0||!fired.add(target))uncertain=true;
  else{
   var c=e.getContext();
   if(c==null||c.getOrigin()!=f.source().actor()||!c.getId().equals(f.source().move().getMove().getName()))uncertain=true;
   System.out.println("ORIGINS_GUARDIAN_DUO CAUSAL "+f.source().actor().getActor().getUuid()+" move="+f.source().move().getMove().getName()+" hp="+f.before()+":"+f.after()+" target="+target.getOriginalPokemon().getUuid()+" context="+(c==null?"null":c.getId()+":"+c.getType()));
  }
 }
 List<GuardianMultiEvidence.DirectChange> terminal(PokemonBattle b,boolean preclose){
  if(active!=this||uncertain||b!=battle||!b.getEnded()||(preclose?BattleRegistry.getBattle(b.getBattleId())!=b:BattleRegistry.getBattle(b.getBattleId())!=null)||fired.size()!=2||captured.size()!=2||!evidence.complete()||!evidence.firstMode().equals("attack")||!evidence.secondMode().equals("attack"))return List.of();
  return List.copyOf(changes);
 }
 void close(){if(active==this)active=null;context.remove();pending.clear();}
}
