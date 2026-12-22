package origins.nativeproof;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Actual corrected native world flush RETURN and immutable exact terminal identities. */
public final class CorrectedCaptureNativeSaveBoundary implements AutoCloseable{
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-NATIVE-SAVE-FLUSH-V1";
 public record Pending(String slot,long generation,UUID entity,UUID pokemon,UUID actor,UUID session,UUID reservation,String terminalSerial,long terminalTick,String reason){
  public boolean exact(){return slot!=null&&slot.matches("[a-z0-9-]+/bed-01")&&generation>0&&FiftyRegionalAdmission.digest(terminalSerial)&&terminalTick>=0&&List.of(entity,pokemon,actor,session,reservation).stream().allMatch(FiftyRegionalAdmission::real)&&new HashSet<>(List.of(entity,pokemon,actor,session,reservation)).size()==5&&Set.of("NATIVE_CAPTURE","NATIVE_CAPTURE_FAILED","NATIVE_CAPTURE_MISSED_RETURN").contains(reason);}
 }
 public interface Host{
  default boolean current(CorrectedOriginScope scope,MinecraftServer s,class_3218 w,long t){return false;}
  default List<Pending> pending(CorrectedOriginScope scope,long t){return List.of();}
  default void actualFlush(FlushToken token){}
 }
 public static final class FlushToken{
  private final byte[] raw;private final String pin;private FlushToken(CorrectedOriginScope scope,Pending p,UUID boot,long tick,String pin){this.pin=pin;raw=FiftyRegionalAdmission.canonical(List.of(DOMAIN,Map.ofEntries(Map.entry("scope",CorrectedCaptureNativeObserver.modeScope(scope)),Map.entry("slot",p.slot()),Map.entry("generation",p.generation()),Map.entry("entity",FiftyRegionalAdmission.hex(p.entity())),Map.entry("pokemon",FiftyRegionalAdmission.hex(p.pokemon())),Map.entry("actor",FiftyRegionalAdmission.hex(p.actor())),Map.entry("session",FiftyRegionalAdmission.hex(p.session())),Map.entry("ballReservation",FiftyRegionalAdmission.hex(p.reservation())),Map.entry("terminalSerial",p.terminalSerial()),Map.entry("terminalTick",p.terminalTick()),Map.entry("reason",p.reason()),Map.entry("flushTick",tick),Map.entry("boot",FiftyRegionalAdmission.hex(boot)))));}
  public byte[] payload(){return raw.clone();}public byte[] seal(SecretKey key)throws GeneralSecurityException{if(!ModeCaptureSpawnProof.key(key)||!ModeCaptureSpawnProof.serial(key.getEncoded()).equals(pin))throw new GeneralSecurityException("independent corrected native flush signer");return ModeCaptureSpawnProof.mac(key,raw);}
 }
 private record Frame(Class<?> owner,String name,String descriptor){}
 private static final StackWalker WALK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
 private static final Frame WORLD=new Frame(class_3218.class,"method_14176","(Lnet/minecraft/class_3536;ZZ)V"),SERVER=new Frame(MinecraftServer.class,"method_3723","(ZZZ)Z");
 static boolean exactPath(List<Frame> frames){for(int i=0;i<frames.size();i++){var f=frames.get(i);if(f.owner()==WORLD.owner()&&f.name().equals(WORLD.name()))return f.equals(WORLD)&&i+1<frames.size()&&frames.get(i+1).equals(SERVER);if(f.owner()==SERVER.owner()&&f.name().equals(SERVER.name()))return false;}return false;}
 private static boolean nativePath(){return WALK.walk(s->exactPath(s.limit(24).map(f->new Frame(f.getDeclaringClass(),f.getMethodName(),f.getDescriptor())).toList()));}
 private static final Map<MinecraftServer,CorrectedCaptureNativeSaveBoundary> ACTIVE=new IdentityHashMap<>();
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final CorrectedOrdinarySiteCatalog catalog;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43RuntimeCodeWitness.Witness code;private final Full43NativeInventory.Witness files;private final Host host;private final String pin;private boolean closed,reading;
 private CorrectedCaptureNativeSaveBoundary(MinecraftServer s,class_3218 w,CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog catalog,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness c,Full43NativeInventory.Witness f,Host h,String pin){server=s;world=w;scope=sc;this.catalog=catalog;permit=p;code=c;files=f;host=h;this.pin=pin;}
 public static synchronized CorrectedCaptureNativeSaveBoundary armPrivate(boolean requested,MinecraftServer s,class_3218 w,CorrectedOrdinarySiteCatalog catalog,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness code,Full43NativeInventory.Witness files,Host host,String pin){
  if(!requested||s==null||w==null||catalog==null||p==null||code==null||files==null||host==null||!ModeCaptureNativeSaveBoundary.SaveMounted.class.isAssignableFrom(class_3218.class)||!code.matches(p)||!code.matchesActualClassOrigin(CorrectedCaptureNativeSaveBoundary.class)||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||!FiftyRegionalAdmission.digest(pin)||ACTIVE.containsKey(s)||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,p)==null)return null;
  var sc=CorrectedOriginScope.from(p.scope());if(sc==null||!host.current(sc,s,w,w.method_8510()))return null;var x=new CorrectedCaptureNativeSaveBoundary(s,w,sc,catalog,p,code,files,host,pin);ACTIVE.put(s,x);return x;
 }
 private boolean current(long t){return !closed&&ACTIVE.get(server)==this&&world.method_8510()==t&&FiftyRegionalAdmission.runtime(server,world)&&FiftyRegionalAdmission.versions()&&code.matches(permit)&&Full43NativeInventory.currentWoodlandRuntimeReadOnly(server,world,files,permit)&&host.current(scope,server,world,t);}
 static boolean ready(MinecraftServer s,CorrectedOriginScope scope){var x=ACTIVE.get(s);return x!=null&&x.scope.equals(scope)&&x.current(x.world.method_8510());}
 public static void onFlushed(class_3218 w,boolean flush,boolean disabled){if(w==null||!flush||disabled||!nativePath())return;var x=ACTIVE.get(w.method_8503());if(x!=null&&x.world==w)x.observe();}
 private Set<UUID> aliases(){var seen=new HashSet<UUID>();int count=0;for(var w:server.method_3738())for(var e:w.method_27909()){if(++count>8192||!FiftyRegionalAdmission.real(e.method_5667()))return null;seen.add(e.method_5667());if(e instanceof PokemonEntity p){if(p.getPokemon()==null||!FiftyRegionalAdmission.real(p.getPokemon().getUuid()))return null;seen.add(p.getPokemon().getUuid());}}return seen;}
 private void observe(){if(closed||reading||!server.method_18854())return;reading=true;try{
  long t=world.method_8510();if(!current(t))return;var pending=List.copyOf(host.pending(scope,t));if(pending.size()>40)return;var ids=new HashSet<UUID>();var slots=new HashSet<String>();
  for(var p:pending){var o=p==null?null:CorrectedCaptureSpawnHost.observer(server,p.slot());if(p==null||!p.exact()||catalog.site(p.slot())==null||p.terminalTick()>=t||!slots.add(p.slot())||!ids.add(p.entity())||!ids.add(p.pokemon())||o==null||!o.savedCandidate(p))return;if("NATIVE_CAPTURE".equals(p.reason()))o.queueOnlineOwnedSave(p);}
  var a=aliases();if(a==null||!pending.equals(List.copyOf(host.pending(scope,t)))||!current(t))return;var b=aliases();if(b==null||!a.equals(b))return;
  for(var p:pending){var o=CorrectedCaptureSpawnHost.observer(server,p.slot());if(!b.contains(p.entity())&&!b.contains(p.pokemon())&&world.method_14190(p.entity())==null&&world.method_14190(p.pokemon())==null&&o!=null&&o.savedCandidate(p)&&current(t))host.actualFlush(new FlushToken(scope,p,permit.boot(),t,pin));}
 }catch(RuntimeException|LinkageError denied){}finally{reading=false;}}
 @Override public void close(){if(!server.method_18854())throw new IllegalStateException("native thread");closed=true;ACTIVE.remove(server,this);}
}
