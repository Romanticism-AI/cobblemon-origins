package origins.nativeproof;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.lang.StackWalker.StackFrame;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Exact actual native save flush RETURN boundary for selected corrected
 * ordinary terminal. Loaded absence is not disk absence; separate immutable
 * native region export still mandatory. No save call or automatic mount. */
public final class CorrectedOrdinarySaveBoundary implements AutoCloseable{
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-ORDINARY-NATIVE-FLUSH-V1";
 public interface SaveMounted{}
 public record Pending(String slot,long generation,UUID entity,UUID pokemon,String terminalSha,long terminalTick){}
 public interface Host{
  default boolean current(CorrectedOriginScope scope,MinecraftServer server,class_3218 world,long tick){return false;}
  default List<Pending> pending(CorrectedOriginScope scope,long now){return List.of();}
  default void actualFlush(Flush token){}
 }
 public static final class Flush{
  private final byte[] raw;private final String keyPin;private Flush(CorrectedOriginScope scope,Pending p,UUID boot,long tick,String pin){keyPin=pin;var f=Map.of("scope",scope.fields(),"slot",p.slot(),"generation",p.generation(),"entity",FiftyRegionalAdmission.hex(p.entity()),"pokemon",FiftyRegionalAdmission.hex(p.pokemon()),"terminalSha",p.terminalSha(),"terminalTick",p.terminalTick(),"flushTick",tick,"boot",FiftyRegionalAdmission.hex(boot));raw=FiftyRegionalAdmission.canonical(List.of(DOMAIN,f));}
  public byte[] payload(){return raw.clone();}public byte[] seal(SecretKey key)throws GeneralSecurityException{if(!ModeCaptureSpawnProof.key(key)||!CorrectedOrdinarySiteCatalog.sha(key.getEncoded()).equals(keyPin))throw new GeneralSecurityException("independent corrected save flush signer");return ModeCaptureSpawnProof.mac(key,raw);}
 }
 private record Frame(Class<?> owner,String name,String descriptor){}
 private static final StackWalker WALK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
 private static final Frame WORLD=new Frame(class_3218.class,"method_14176","(Lnet/minecraft/class_3536;ZZ)V"),SERVER=new Frame(MinecraftServer.class,"method_3723","(ZZZ)Z");
 static boolean exactPath(List<Frame> frames){for(int i=0;i<frames.size();i++){var f=frames.get(i);if(f.owner()==WORLD.owner()&&f.name().equals(WORLD.name()))return f.equals(WORLD)&&i+1<frames.size()&&frames.get(i+1).equals(SERVER);if(f.owner()==SERVER.owner()&&f.name().equals(SERVER.name()))return false;}return false;}
 private static boolean nativePath(){return WALK.walk(s->exactPath(s.limit(24).map(f->new Frame(f.getDeclaringClass(),f.getMethodName(),f.getDescriptor())).toList()));}
 private static final Map<MinecraftServer,CorrectedOrdinarySaveBoundary> ACTIVE=new IdentityHashMap<>();
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final CorrectedOrdinarySiteCatalog catalog;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43RuntimeCodeWitness.Witness code;private final Host host;private final String pin;private boolean closed,reading;
 private CorrectedOrdinarySaveBoundary(MinecraftServer s,class_3218 w,CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog catalog,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness c,Host h,String pin){server=s;world=w;this.scope=scope;this.catalog=catalog;permit=p;code=c;host=h;this.pin=pin;}
 public static synchronized CorrectedOrdinarySaveBoundary armPrivate(boolean explicit,MinecraftServer s,class_3218 w,CorrectedOrdinarySiteCatalog catalog,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness code,Host h,String keyPin){
  if(!explicit||s==null||w==null||catalog==null||p==null||code==null||h==null||!SaveMounted.class.isAssignableFrom(class_3218.class)||!code.matches(p)||!code.matchesActualClassOrigin(CorrectedOrdinarySaveBoundary.class)||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||!FiftyRegionalAdmission.digest(keyPin)||ACTIVE.containsKey(s))return null;
  var sc=CorrectedOriginScope.from(p.scope());if(sc==null||!h.current(sc,s,w,w.method_8510()))return null;var x=new CorrectedOrdinarySaveBoundary(s,w,sc,catalog,p,code,h,keyPin);ACTIVE.put(s,x);return x;
 }
 static boolean ready(MinecraftServer s,CorrectedOriginScope scope){var x=ACTIVE.get(s);return x!=null&&x.scope.equals(scope)&&x.current(x.world.method_8510());}
 private boolean current(long now){return !closed&&ACTIVE.get(server)==this&&code.matches(permit)&&FiftyRegionalAdmission.runtime(server,world)&&FiftyRegionalAdmission.versions()&&world.method_8510()==now&&host.current(scope,server,world,now);}
 public static void onFlushed(class_3218 w,boolean flush,boolean disabled){if(w==null||!flush||disabled||!nativePath())return;var x=ACTIVE.get(w.method_8503());if(x!=null&&x.world==w)x.observe();}
 private Set<UUID> aliases(){
  var seen=new HashSet<UUID>();int count=0;for(var w:server.method_3738())for(var e:w.method_27909()){
   if(++count>8192||!FiftyRegionalAdmission.real(e.method_5667()))return null;seen.add(e.method_5667());
   if(e instanceof PokemonEntity p){if(p.getPokemon()==null||!FiftyRegionalAdmission.real(p.getPokemon().getUuid()))return null;seen.add(p.getPokemon().getUuid());}
  }return seen;
 }
 private void observe(){
  if(closed||reading||!server.method_18854())return;reading=true;
  try{
   long now=world.method_8510();if(!current(now))return;var rows=List.copyOf(host.pending(scope,now));if(rows.size()>40)return;var ids=new HashSet<UUID>();var sites=new HashSet<String>();
   for(var p:rows)if(p==null||catalog.site(p.slot())==null||p.generation()<=0||p.terminalTick()<0||p.terminalTick()>=now||!FiftyRegionalAdmission.digest(p.terminalSha())||!FiftyRegionalAdmission.real(p.entity())||!FiftyRegionalAdmission.real(p.pokemon())||!ids.add(p.entity())||!ids.add(p.pokemon())||!sites.add(p.slot())||!CorrectedOrdinarySpawnHost.retainedIdentity(server,scope,p.slot(),p.generation(),p.entity(),p.pokemon()))return;
   var first=aliases();if(first==null||!rows.equals(List.copyOf(host.pending(scope,now)))||!current(now))return;
   var second=aliases();if(second==null||!first.equals(second))return;
   for(var p:rows)if(!second.contains(p.entity())&&!second.contains(p.pokemon())&&world.method_14190(p.entity())==null&&world.method_14190(p.pokemon())==null&&current(now))host.actualFlush(new Flush(scope,p,permit.boot(),now,pin));
  }catch(RuntimeException|LinkageError denied){}finally{reading=false;}
 }
 @Override public void close(){if(!server.method_18854())throw new IllegalStateException("native thread");closed=true;ACTIVE.remove(server,this);}
}
