package origins.nativeproof;
import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.Priority;
import com.cobblemon.mod.common.api.events.CobblemonEvents;
import com.cobblemon.mod.common.api.events.pokemon.evolution.EvolutionAcceptedEvent;
import com.cobblemon.mod.common.api.events.starter.StarterChosenEvent;
import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
import java.util.function.Consumer;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Exact curated alpha boundary: no stock random mobs, free unreviewed
 * starter or evolution. Never rewrites config, never arms by class loading. */
final class NativeCuratedStockRules implements AutoCloseable{
 private final MinecraftServer server;private final class_3218 world;private volatile boolean live;
 private ObservableSubscription<EvolutionAcceptedEvent> evolution;private ObservableSubscription<StarterChosenEvent> starter;
 private NativeCuratedStockRules(MinecraftServer s,class_3218 w){server=s;world=w;}
 static boolean settings(boolean cobblemonNatural,boolean starterOnJoin,String vanillaNatural){return !cobblemonNatural&&!starterOnJoin&&"false".equals(vanillaNatural);}
 static boolean currentSettings(MinecraftServer s,class_3218 w){
  try{return s!=null&&w!=null&&s.method_18854()&&s.method_30002()==w&&settings(Cobblemon.INSTANCE.getConfig().getEnableSpawning(),Cobblemon.INSTANCE.getStarterConfig().getAllowStarterOnJoin(),w.method_8450().method_8358().method_10558("doMobSpawning"));}
  catch(RuntimeException|LinkageError refused){return false;}
 }
 static NativeCuratedStockRules mount(MinecraftServer s,class_3218 w){
  if(s==null||w==null||s.method_3788()!=0||!currentSettings(s,w))return null;var a=new NativeCuratedStockRules(s,w);
  try{a.evolution=CobblemonEvents.EVOLUTION_ACCEPTED.subscribe(Priority.HIGHEST,(Consumer<EvolutionAcceptedEvent>)a::onEvolution);
   a.starter=CobblemonEvents.STARTER_CHOSEN.subscribe(Priority.HIGHEST,(Consumer<StarterChosenEvent>)a::onStarter);a.live=true;return a;
  }catch(RuntimeException|LinkageError refused){a.close();return null;}
 }
 private void onEvolution(EvolutionAcceptedEvent e){if(live&&e!=null)e.cancel();}
 private void onStarter(StarterChosenEvent e){if(live&&e!=null&&e.getPlayer()!=null&&e.getPlayer().method_37908().method_8503()==server)e.cancel();}
 boolean ready(){return live&&evolution!=null&&starter!=null&&currentSettings(server,world);}
 @Override public void close(){live=false;if(evolution!=null){evolution.unsubscribe();evolution=null;}if(starter!=null){starter.unsubscribe();starter=null;}}
}
