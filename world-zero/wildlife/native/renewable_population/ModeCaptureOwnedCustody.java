package origins.nativeproof;
import com.cobblemon.mod.common.trade.ActiveTrade;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.battles.BattleSide;
import com.cobblemon.mod.common.battles.BattleStartError;
import com.cobblemon.mod.common.battles.BattleActorErrors;
import com.cobblemon.mod.common.battles.ErroredBattleStart;
import java.util.Set;
import net.minecraft.class_2561;
import com.cobblemon.mod.common.trade.TradeManager;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.pokemon.activestate.ActivePokemonState;
import com.cobblemon.mod.common.net.serverhandling.storage.SendOutPokemonHandler;
import com.cobblemon.mod.common.net.serverhandling.storage.pc.ReleasePartyPokemonHandler;
import com.cobblemon.mod.common.net.serverhandling.storage.party.ReleasePCPokemonHandler;
/** Exact retained original custody only; no mutation of Pokémon or other owners. */
public final class ModeCaptureOwnedCustody {
 public interface SendMounted{} public interface PartyMounted{} public interface PCMounted{} public interface TradeMounted{} public interface TradeManagerMounted{} public interface BattleMounted{}
 private ModeCaptureOwnedCustody(){}
 public static boolean transformed(){return SendMounted.class.isAssignableFrom(SendOutPokemonHandler.class)&&PartyMounted.class.isAssignableFrom(ReleasePartyPokemonHandler.class)&&PCMounted.class.isAssignableFrom(ReleasePCPokemonHandler.class)&&TradeMounted.class.isAssignableFrom(ActiveTrade.class)&&TradeManagerMounted.class.isAssignableFrom(TradeManager.class)&&BattleMounted.class.isAssignableFrom(BattleRegistry.class);}
 public static Pokemon sendOrRecall(Pokemon p){return ModeCaptureSpawnHost.pendingOwned(p)&&!(p.getState() instanceof ActivePokemonState)?null:p;}
 /** Native registry has exact actual team originals before registration.
  * Do not remove/rewrite teams or apply fake fainting: refuse this battle with
  * the ordinary native error type until that one captured original settles. */
 public static ErroredBattleStart pendingBattle(BattleSide a,BattleSide b){
  if(a==null||b==null)return null;var errors=new BattleActorErrors();
  BattleStartError pending=entity->class_2561.method_43470("Your newly caught Pokémon is being saved. Try again in a moment.");
  for(var side:new BattleSide[]{a,b})for(var actor:side.getActors())if(actor!=null){
   var members=actor.getPokemonList();
   if(members!=null&&members.stream().anyMatch(mon->mon!=null&&ModeCaptureSpawnHost.pendingOwned(mon.getOriginalPokemon())))errors.put(actor,Set.of(pending));
  }
  return errors.isEmpty()?null:new ErroredBattleStart(Set.of(),errors);
 }
 public static boolean trade(Pokemon p){return ModeCaptureSpawnHost.pendingOwned(p);}
 public static boolean trade(ActiveTrade t){return t!=null&&(trade(t.getPlayer1Offer().getPokemon())||trade(t.getPlayer2Offer().getPokemon()));}
}
