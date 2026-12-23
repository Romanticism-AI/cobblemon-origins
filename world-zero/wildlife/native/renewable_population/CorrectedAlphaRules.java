package origins.nativeproof;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;
/** Whole-runtime wrapper for the exact released native stock rule guard.
 * No production mount without actual private runtime and signed composition. */
final class CorrectedAlphaRules implements AutoCloseable {
 private final NativeCuratedStockRules delegate;
 private CorrectedAlphaRules(NativeCuratedStockRules d){delegate=d;}
 /** The reviewed character cap is independent; stock Pokémon experience
  * continues normally until the native released Cobblemon cap is reached. */
 static boolean nativeLevelCap(MinecraftServer s,class_3218 w){
  try{return s!=null&&w!=null&&s.method_18854()&&s.method_30002()==w&&com.cobblemon.mod.common.Cobblemon.INSTANCE.getConfig().getMaxPokemonLevel()==10;}
  catch(RuntimeException|LinkageError refused){return false;}
 }
 static boolean currentSettings(MinecraftServer s,class_3218 w){
  if(!NativeCuratedClimateRules.currentSettings(s,w)||!nativeLevelCap(s,w))return false;
  try{var a=com.cobblemon.mod.common.Cobblemon.INSTANCE.getStarterConfig();return a.getUseConfigStarters()&&a.getStarters().isEmpty()&&"0".equals(w.method_8450().method_8358().method_10558("randomTickSpeed"));}
  catch(RuntimeException|LinkageError refused){return false;}
 }
 static CorrectedAlphaRules mount(MinecraftServer s,class_3218 w){if(!FiftyRegionalAdmission.runtime(s,w)||!currentSettings(s,w))return null;var q=NativeCuratedStockRules.mount(s,w);return q==null?null:new CorrectedAlphaRules(q);}
 boolean ready(){return delegate.ready();}
 public void close(){delegate.close();}
}
