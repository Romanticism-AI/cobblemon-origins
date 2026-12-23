package origins.gametest;
import com.cobblemon.mod.common.Cobblemon;
import net.fabricmc.api.DedicatedServerModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
/** Disposable zero-client normal dedicated-server readback only.
 * No ORIGINS production runtime, player admission, config mutation or world writes. */
public final class OriginsCuratedBootProbe implements DedicatedServerModInitializer {
 @Override public void onInitializeServer(){ServerLifecycleEvents.SERVER_STARTED.register(s->{
  var w=s.method_30002();var rules=w.method_8450().method_8358();var c=Cobblemon.INSTANCE.getConfig();var a=Cobblemon.INSTANCE.getStarterConfig();
  System.out.println("ORIGINS_CURATED_BOOT {\"players\":"+s.method_3788()+",\"cobblemonNatural\":"+c.getEnableSpawning()+",\"starterOnJoin\":"+a.getAllowStarterOnJoin()+",\"useConfigStarters\":"+a.getUseConfigStarters()+",\"starterCategories\":"+a.getStarters().size()+",\"maxPokemonLevel\":"+c.getMaxPokemonLevel()+",\"vanillaNatural\":\""+rules.method_10558("doMobSpawning")+"\",\"randomTickSpeed\":\""+rules.method_10558("randomTickSpeed")+"\",\"weatherCycle\":\""+rules.method_10558("doWeatherCycle")+"\"}");
 });}
}
