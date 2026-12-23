package origins.nativeproof;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import com.cobblemon.mod.common.net.serverhandling.ChallengeHandler;
import net.minecraft.class_3222;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;
/** A persistent exact selected stock guardian is never a public field target
 * or an ordinary player-requested native challenge. The reviewed selected
 * private BattleRegistry path is separate and is not intercepted here. */
public final class GuardianSelectedNativeGuard{
 public static final String MARKER="origins.selected_guardian_stock_v1";
 public interface BattleMounted{} public interface DamageMounted{}
 static boolean transformed(){return BattleMounted.class.isAssignableFrom(ChallengeHandler.class)&&DamageMounted.class.isAssignableFrom(PokemonEntity.class);}
 static boolean mark(PokemonEntity e){return e!=null&&!e.method_5752().contains(MARKER)&&e.method_5780(MARKER)&&marked(e);}
 public static boolean marked(PokemonEntity e){return e!=null&&e.method_5752().contains(MARKER);}
 public static boolean blockDamage(PokemonEntity e){return marked(e);}
 public static boolean blockBattle(BattleChallengePacket p,MinecraftServer s,class_3222 a){return a!=null&&a.method_37908() instanceof class_3218 w&&blockBattleTarget(p,s,w);}
 static boolean blockBattleTarget(BattleChallengePacket p,MinecraftServer s,class_3218 w){return p!=null&&s!=null&&w!=null&&w.method_8503()==s&&s.method_18854()&&w.method_8469(p.getTargetedEntityId()) instanceof PokemonEntity e&&marked(e);}
 private GuardianSelectedNativeGuard(){}
}
