package origins.nativeproof;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.entity.pokemon.PokemonServerDelegate;
/** Required two distinct native stock loot seams for the field-only marker.
 * No drop, XP or reward authority exists here. Marker orphans fail closed. */
public final class CorrectedFieldLootFence {
 public static final String MARKER="origins_corrected_field_combat_review_v1";
 public interface EntityMounted{}
 public interface DelegateMounted{}
 public static boolean transformed(){return EntityMounted.class.isAssignableFrom(PokemonEntity.class)&&DelegateMounted.class.isAssignableFrom(PokemonServerDelegate.class);}
 public static boolean suppress(PokemonEntity p){return p!=null&&p.method_5752().contains(MARKER);}
 private CorrectedFieldLootFence(){}
}
