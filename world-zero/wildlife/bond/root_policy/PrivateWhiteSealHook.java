package origins.partybond.root;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** OFF optional exact status application hook. No lifecycle registration or default mount. */
public final class PrivateWhiteSealHook{
 private static volatile PrivateWhiteSealHook active;private static boolean armedOnce;
 private final MinecraftServer server;private final class_3218 world;private final NativeWhiteSealBank bank;
 private PrivateWhiteSealHook(MinecraftServer s,class_3218 w,NativeWhiteSealBank b){server=s;world=w;bank=b;}
 static synchronized PrivateWhiteSealHook arm(boolean on,MinecraftServer s,class_3218 w,NativeWhiteSealBank b){
  if(!on||armedOnce||active!=null||s==null||w==null||b==null||!b.bound(s,w)||!FabricLoader.getInstance().isModLoaded("origins_white_seal_review"))return null;
  armedOnce=true;active=new PrivateWhiteSealHook(s,w,b);return active;}
 static boolean retains(NativeWhiteSealBank bank){var h=active;return h!=null&&h.bank==bank&&bank.bound(h.server,h.world);}
 public static boolean block(class_1309 target,class_1293 incoming,class_1297 source){
  var h=active;if(h==null||!h.server.method_18854()||!(target instanceof class_3222 player)||player.method_37908()!=h.world)return false;
  return h.bank.block(player,incoming,source,h.server.method_3780());}
 synchronized void close(){if(!server.method_18854())return;if(active==this)active=null;bank.close();}
}
