package origins.workshop;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_1937;
import net.minecraft.class_7923;
import net.minecraft.class_8786;
/** Same exact future bound protected world as native nursery. Ordinary
 * crafting/furnace/crafter results cannot mint capture stock; no existing
 * inventory changes or credits. No runtime registration. */
public final class NativeCaptureStockProductionGuard{
 public interface CraftMounted{}
 public interface FurnaceMounted{}
 public interface CrafterMounted{}
 private static final Set<String> STOCK=Set.of("cobblemon:red_apricorn","minecraft:raw_copper","minecraft:copper_ingot","cobblemon:poke_ball");
 private NativeCaptureStockProductionGuard(){}
 static boolean stockOutput(class_1799 stack){
  if(stack==null)return true;
  if(stack.method_7960())return false;
  try{var id=class_7923.field_41178.method_10221(stack.method_7909());return id==null||STOCK.contains(id.toString());}
  catch(RuntimeException|LinkageError unverified){return true;}
 }
 public static class_1799 craft(class_1937 world,class_1799 original){
  if(!NativeCaptureNurseryProtection.protectedWorld(world))return original;
  return stockOutput(original)?class_1799.field_8037:original;
 }
 public static Optional<?> furnace(class_1937 world,Optional<?> result){
  if(!NativeCaptureNurseryProtection.protectedWorld(world))return result;
  if(result==null||result.isEmpty())return Optional.empty();
  try{
   if(!(result.get() instanceof class_8786<?> nativeRecipe))return Optional.empty();
   // Exact released furnace canAcceptRecipeOutput and craftRecipe both
   // use this recipe's getResult(registry), never craft(input,registry).
   return stockOutput(nativeRecipe.comp_1933().method_8110(world.method_30349()))?Optional.empty():result;
  }catch(RuntimeException|LinkageError unverified){return Optional.empty();}
 }
}
