package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicLong;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** Optional exact two-root actual support-field runtime. Dedicated worker
 * reserves saved-clock cooldowns; only selected original native host may
 * issue a one-use field write. No caller-supplied damage authority. */
public final class CorrectedSupportBondRuntimeAdapter implements AutoCloseable{
 public record Cooldown(Path path,SecretKey key,String pin,boolean initialize){}
 private static final class NativeHost implements NativeSupportBondFieldStrike.Host{
  public NativeLitwickWicklight.Room room(MinecraftServer s,class_3222 p,int t){var g=CorrectedFieldCombatHost.room(s,p,t);return g==null?null:new NativeLitwickWicklight.Room(g.collider(),g.collider(),new V(g.minX(),g.minY(),g.minZ()),new V(g.maxX(),g.maxY(),g.maxZ()));}
  public CorrectedSupportFieldCatalog.Root root(MinecraftServer s,class_3222 p,int t){return CorrectedFieldCombatHost.supportRoot(s,p,t);}
  public boolean managed(MinecraftServer s,class_3222 p,com.cobblemon.mod.common.entity.pokemon.PokemonEntity e,int t){return CorrectedFieldCombatHost.controlled(s,p,e,t)==e;}
  public boolean available(MinecraftServer s,class_3222 p,com.cobblemon.mod.common.entity.pokemon.PokemonEntity e,int t,int duration){return CorrectedFieldCombatHost.availableFor(s,p,e,t,duration);}
  public Object reserve(MinecraftServer s,NativeSupportFieldActionWitness a){return CorrectedFieldCombatHost.reserveSupport(s,a);}
  public boolean retained(Object permit,NativeSupportFieldActionWitness a){return permit instanceof CorrectedFieldCombatHost.Permit p&&CorrectedFieldCombatHost.retainedSupport(p,a);}
  public boolean settle(Object permit,NativeSupportFieldActionWitness a,NativeSupportFieldActionWitness.Readback evidence,boolean accepted){return permit instanceof CorrectedFieldCombatHost.Permit p&&CorrectedFieldCombatHost.settleSupport(p,a,evidence,accepted);}
 }
 private record Seat(class_3222 actor,PrivateNativeCombatInputGate gate,NativeSupportFieldActionWitness.Ability ability,NativeSupportBondFieldStrike controller){}
 private final Thread game;private final UUID worldId,deployment;private final Map<NativeSupportFieldActionWitness.Ability,CorrectedSupportFieldCooldownBridge> bridges;private final ScheduledThreadPoolExecutor worker;private final AtomicLong saved=new AtomicLong(-1);private final Map<UUID,Seat> seats=new HashMap<>();private final NativeHost host=new NativeHost();
 private MinecraftServer server;private class_3218 world;private CorrectedNativeOwnerFence fence;private volatile boolean failed,closed;
 private CorrectedSupportBondRuntimeAdapter(Thread game,UUID w,UUID d,Map<NativeSupportFieldActionWitness.Ability,CorrectedSupportFieldCooldownBridge> b,ScheduledThreadPoolExecutor worker){this.game=game;worldId=w;deployment=d;bridges=Map.copyOf(b);this.worker=worker;}
 public static CorrectedSupportBondRuntimeAdapter prepareOffThread(boolean explicit,Thread game,UUID world,UUID deployment,Path index,Path design,Map<String,Cooldown> inputs,Set<String> forbiddenPins)throws Exception{
  if(!explicit||game==null||Thread.currentThread()==game||inputs==null||!inputs.keySet().equals(Set.of("F061","F074"))||forbiddenPins==null||index==null||design==null||!Files.isRegularFile(index,LinkOption.NOFOLLOW_LINKS)||!CorrectedSupportFieldCatalog.INDEX.equals(RootBondPolicy.digest(index))||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(design)))return null;
  var seen=new HashSet<>(forbiddenPins);var paths=new HashSet<Path>();for(var p:inputs.values()){if(p==null||p.path==null||!p.path.isAbsolute()||!p.path.equals(p.path.normalize())||!paths.add(p.path)||!CombatResourceModel.validKey(p.key)||!p.pin.equals(CorrectedOrdinarySiteCatalog.sha(p.key.getEncoded()))||!seen.add(p.pin))return null;}
  var worker=new ScheduledThreadPoolExecutor(1,r->{var t=new Thread(r,"origins-support-bond-cooldowns");t.setDaemon(true);return t;});
  try{var out=worker.submit(()->{var bridges=new EnumMap<NativeSupportFieldActionWitness.Ability,CorrectedSupportFieldCooldownBridge>(NativeSupportFieldActionWitness.Ability.class);
   try{for(var a:NativeSupportFieldActionWitness.Ability.values()){var p=inputs.get(a.family);var l=CorrectedSupportFieldCooldownLedger.open(p.path,world,deployment,p.key,game,a,p.initialize);bridges.put(a,new CorrectedSupportFieldCooldownBridge(game,l,a));}return new CorrectedSupportBondRuntimeAdapter(game,world,deployment,bridges,worker);}
   catch(Exception|LinkageError denied){for(var b:bridges.values())b.closeWorker();throw denied;}}).get(20,TimeUnit.SECONDS);
   worker.scheduleWithFixedDelay(out::pump,0,25,TimeUnit.MILLISECONDS);return out;
  }catch(Exception|LinkageError denied){worker.shutdownNow();throw denied;}
 }
 private void pump(){long n=saved.get();if(closed||failed||n<0)return;try{for(var b:bridges.values())if(!b.pump(n))failed=true;}catch(Exception|LinkageError denied){failed=true;}}
 boolean bind(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness code){
  if(closed||failed||Thread.currentThread()!=game||server!=null||s==null||w==null||f==null||code==null||!s.method_18854()||!f.accepts(s,f.scope())||!worldId.equals(f.scope().world())||!deployment.equals(f.scope().deployment())||!code.matchesActualClassOrigin(getClass())||!code.matchesActualClassOrigin(host.getClass())||!code.matchesActualClassOrigin(NativeSupportBondFieldStrike.class)||!code.matchesActualClassOrigin(NativeSupportFieldActionWitness.class)||!code.matchesActualClassOrigin(CorrectedSupportFieldCooldownBridge.class)||!code.matchesActualClassOrigin(CorrectedSupportFieldCooldownLedger.class))return false;
  server=s;world=w;fence=f;return true;
 }
 boolean advance(class_3218 w,int t){if(closed||failed||Thread.currentThread()!=game||w!=world||server==null||server.method_3780()!=t||!fence.accepts(server,fence.scope()))return false;long n=w.method_8510();if(n<saved.get())return false;saved.set(n);for(var b:bridges.values())if(!b.advance(n))return false;return true;}
 NativeSupportBondFieldStrike controller(Skill skill,MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,int t){
  var a=NativeSupportFieldActionWitness.Ability.of(skill);if(a==null||closed||failed||Thread.currentThread()!=game||server!=s||world!=w||p==null||g==null||s.method_3780()!=t||!a.selected(g.selectedBond(t))||CorrectedFieldCombatHost.supportRoot(s,p,t)==null)return null;
  var old=seats.get(p.method_5667());if(old!=null&&(old.actor!=p||old.gate!=g||old.ability!=a||!old.controller.boundTo(s,w,p))){old.controller.revoke();seats.remove(p.method_5667());old=null;}
  if(old!=null)return old.controller;if(seats.size()>=128)return null;var c=new NativeSupportBondFieldStrike(s,w,p,g,a,bridges.get(a),host);seats.put(p.method_5667(),new Seat(p,g,a,c));return c;
 }
 void left(class_3222 p){if(Thread.currentThread()==game&&p!=null){var old=seats.get(p.method_5667());if(old!=null&&old.actor==p){old.controller.revoke();seats.remove(p.method_5667());}}}
 @Override public void close(){if(closed)return;closed=true;if(Thread.currentThread()==game){for(var s:seats.values())s.controller.revoke();seats.clear();}try{worker.execute(()->{for(var b:bridges.values())b.closeWorker();});}catch(RejectedExecutionException denied){}worker.shutdown();}
}
