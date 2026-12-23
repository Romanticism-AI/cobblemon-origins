package origins.nativeproof;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;
/** Whole-runtime wrapper for the exact released native stock rule guard.
 * No production mount without actual private runtime and signed composition. */
final class CorrectedAlphaRules implements AutoCloseable {
 private final NativeCuratedStockRules delegate;
 private CorrectedAlphaRules(NativeCuratedStockRules d){delegate=d;}
 static boolean currentSettings(MinecraftServer s,class_3218 w){return NativeCuratedStockRules.currentSettings(s,w);}
 static CorrectedAlphaRules mount(MinecraftServer s,class_3218 w){if(!FiftyRegionalAdmission.runtime(s,w))return null;var q=NativeCuratedStockRules.mount(s,w);return q==null?null:new CorrectedAlphaRules(q);}
 boolean ready(){return delegate.ready();}
 public void close(){delegate.close();}
}
