package origins.partybond.root;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.nio.file.Path;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.Full43RuntimeCodeWitness;
import origins.nativeproof.CorrectedOrdinarySiteCatalog;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Explicit optional F001 native lifecycle bound to the actual selected combat Unit.
 * No F001 encounter source is currently supplied by field-v1; constructing or
 * mounting this adapter requires a separately reviewed physical encounter mode. */
public final class CorrectedSturdyRuntimeAdapter implements AutoCloseable{
 public record Encounter(UUID id,Object identity){}
 public interface EncounterSource{
  /** Actual original enrolled ordinary hostile target and exclusive encounter identity. */
  Encounter exact(MinecraftServer s,class_3218 w,class_3222 owner,PokemonEntity attacker,int tick);
  /** Independent saved worker admission for this exact account/root/encounter. */
  boolean workerGrant(UUID owner,UUID specimen,UUID encounter,long savedNow,long expires);
 }
 private static final class Reader implements CorrectedSturdyChargeBridge.EncounterReader{
  final EncounterSource source;Reader(EncounterSource s){source=s;}
  public NativeCorrectedSturdy.Encounter exact(MinecraftServer s,class_3218 w,class_3222 p,PokemonEntity attacker,int t){var e=source.exact(s,w,p,attacker,t);return e==null?null:new NativeCorrectedSturdy.Encounter(e.id(),e.identity());}
 }
 public static final class Prepared implements AutoCloseable{
  private final Thread game,worker;private final UUID world,deployment;private final NativeCorrectedSturdy.Prepared policy;private final CorrectedSturdyChargeLedger ledger;private final CorrectedSturdyChargeBridge bridge;private final EncounterSource source;
  private Prepared(Thread game,UUID world,UUID deployment,NativeCorrectedSturdy.Prepared p,CorrectedSturdyChargeLedger l,CorrectedSturdyChargeBridge b,EncounterSource s){this.game=game;worker=Thread.currentThread();this.world=world;this.deployment=deployment;policy=p;ledger=l;bridge=b;source=s;}
  public boolean prepareGrant(UUID owner,UUID specimen,UUID encounter,long savedNow,long expires)throws Exception{return Thread.currentThread()==worker&&source.workerGrant(owner,specimen,encounter,savedNow,expires)&&bridge.prepare(owner,specimen,encounter,savedNow,expires);}
  public boolean drain(long savedNow)throws Exception{return Thread.currentThread()==worker&&bridge.drain(savedNow);}
  @Override public void close(){if(Thread.currentThread()==worker)bridge.closeWorker();}
 }
 public static Prepared prepareOffThread(boolean explicit,Thread game,UUID world,UUID deployment,Path review,Path canonicalDesign,Path ledgerFile,SecretKey key,String keySha,boolean initialize,EncounterSource source)throws Exception{
  if(!explicit||game==null||Thread.currentThread()==game||source==null||!CombatResourceModel.validKey(key)||keySha==null||!keySha.equals(CorrectedOrdinarySiteCatalog.sha(key.getEncoded())))return null;
  var policy=NativeCorrectedSturdy.prepareOffThread(true,game,review,canonicalDesign);var ledger=CorrectedSturdyChargeLedger.open(ledgerFile,world,deployment,key,game,initialize);
  try{return new Prepared(game,world,deployment,policy,ledger,new CorrectedSturdyChargeBridge(game,ledger,new Reader(source)),source);}catch(RuntimeException|LinkageError failure){ledger.close();throw failure;}
 }
 private record Seat(class_3222 actor,PrivateNativeCombatInputGate gate,NativeCorrectedSturdy controller){}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedCombatBondCompositionUnit combat;private final Full43RuntimeCodeWitness.Witness code;private final Prepared prepared;
 private final Map<UUID,Seat> seats=new HashMap<>();private boolean retired;
 private CorrectedSturdyRuntimeAdapter(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedCombatBondCompositionUnit c,Full43RuntimeCodeWitness.Witness code,Prepared p){server=s;world=w;fence=f;combat=c;this.code=code;prepared=p;}
 public static CorrectedSturdyRuntimeAdapter candidate(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,CorrectedCombatBondCompositionUnit combat,Full43RuntimeCodeWitness.Witness code,Prepared prepared){
  if(!explicit||s==null||w==null||fence==null||combat==null||code==null||prepared==null||Thread.currentThread()!=prepared.game||!s.method_18854()||!fence.accepts(s,fence.scope())||!fence.scope().world().equals(prepared.world)||!fence.scope().deployment().equals(prepared.deployment)||!combat.sturdyScope(s,w,fence.scope())||!CorrectedSturdyDamageHook.transformed()||!code.matchesActualClassOrigin(CorrectedSturdyRuntimeAdapter.class)||!code.matchesActualClassOrigin(prepared.source.getClass())||!prepared.bridge.reviewed(code))return null;
  return new CorrectedSturdyRuntimeAdapter(s,w,fence,combat,code,prepared);
 }
 public boolean tick(int t){
  if(retired||!server.method_18854()||server.method_3780()!=t||!combat.sturdyScope(server,world,fence.scope())||!prepared.bridge.advance(world.method_8510()))return false;
  var online=Collections.newSetFromMap(new IdentityHashMap<class_3222,Boolean>());online.addAll(server.method_3760().method_14571());
  for(var e:new ArrayList<>(seats.entrySet())){var row=e.getValue();var g=online.contains(row.actor)?combat.sturdyGate(server,world,row.actor,t,fence.scope()):null;if(g==null||g!=row.gate||!row.controller.exactOwner(server,world,row.actor)){row.controller.close();seats.remove(e.getKey(),row);}}
  for(var p:online){var g=combat.sturdyGate(server,world,p,t,fence.scope());if(g==null||seats.containsKey(p.method_5667())||seats.size()>=128)continue;var c=NativeCorrectedSturdy.candidate(true,server,world,p,g,prepared.bridge,prepared.policy,code,t);if(c!=null)seats.put(p.method_5667(),new Seat(p,g,c));}
  return true;
 }
 @Override public void close(){if(server.method_18854()){retired=true;for(var s:seats.values())s.controller.close();seats.clear();}}
}
