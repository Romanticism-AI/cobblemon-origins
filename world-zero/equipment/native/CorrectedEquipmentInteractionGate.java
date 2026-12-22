package origins.equipment;

import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.Full43RuntimeCodeWitness;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;

/** Optional OFF server-only stock interaction interdiction for structurally exact ORIGINS equipment.
 * MMO skill dispatch remains separate: this gate never calls a skill, changes HP, edits inventory,
 * blocks generic native entity interaction, or acts on ordinary unmarked Cobblemon/vanilla stacks. */
public final class CorrectedEquipmentInteractionGate{
 public interface StackMounted{} public interface ShieldMounted{}
 public static boolean transformed(){return StackMounted.class.isAssignableFrom(class_1799.class)&&ShieldMounted.class.isAssignableFrom(class_1309.class);}
 public static synchronized boolean installedExact(MinecraftServer s,CorrectedEquipmentInteractionGate g){return g!=null&&INSTALLED.get(s)==g;}
 public interface Host{boolean exactReviewedCarrierGate(MinecraftServer server,CorrectedNativeOwnerFence.Scope scope,Full43RuntimeCodeWitness.Witness code);}
 private static final Map<MinecraftServer,CorrectedEquipmentInteractionGate> INSTALLED=new WeakHashMap<>();
 private final MinecraftServer server;private final CorrectedNativeOwnerFence fence;private final Full43RuntimeCodeWitness.Witness code;private final Host host;
 private CorrectedEquipmentInteractionGate(MinecraftServer s,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness c,Host h){server=s;fence=f;code=c;host=h;}
 private static boolean scope(CorrectedNativeOwnerFence.Scope s,Full43RuntimeCodeWitness.Witness c){
  if(s==null||!s.valid()||!CorrectedGearScope.STAGE.equals(s.stage())||c==null||!c.matchesActualClassOrigin(CorrectedEquipmentInteractionGate.class))return false;
  var f=c.fields();if(!(f.get("scope") instanceof Map<?,?> m))return false;
  return "WOODLAND_43_CORE_OFF".equals(f.get("profile"))&&s.world().toString().replace("-","").equals(m.get("world"))&&s.deployment().toString().replace("-","").equals(m.get("deployment"))&&s.stage().equals(m.get("reviewStage"))&&s.geometry().equals(m.get("geometry"))&&s.packset().equals(m.get("providerPackset"))&&s.runtime().equals(f.get("runtimeJarSha"));
 }
 public static CorrectedEquipmentInteractionGate candidate(boolean requested,MinecraftServer s,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness c,Host h){
  if(!requested)return null;
  if(s==null||f==null||h==null||!s.method_18854()||!scope(f.scope(),c)||!Stage33OwnerFreezeHooks.installedCorrectedExact(s,f)||!h.exactReviewedCarrierGate(s,f.scope(),c))return null;
  return new CorrectedEquipmentInteractionGate(s,f,c,h);
 }
 public static synchronized boolean install(CorrectedEquipmentInteractionGate g){
  if(g==null||!transformed()||!g.server.method_18854()||!scope(g.fence.scope(),g.code)||!Stage33OwnerFreezeHooks.installedCorrectedExact(g.server,g.fence)||!g.host.exactReviewedCarrierGate(g.server,g.fence.scope(),g.code)||INSTALLED.containsKey(g.server))return false;
  INSTALLED.put(g.server,g);return true;
 }
 /** Exact stock gate marker predicate. Native arbitrary malformed item custom_data is not ORIGINS. */
 static boolean exactEquipment(class_1799 stack){return Stage33GearSlotProjection.identity(stack)!=null;}
 /** Only actual server player context; never blanket world or generic Cobblemon event interception.
  * Once installed a drifted fence does not reopen stock carrier abilities; ordinary items remain untouched. */
 public static boolean deny(class_1937 world,class_1309 actor,class_1799 stack){
  if(!(world instanceof class_3218 w)||!(actor instanceof class_3222 p)||!exactEquipment(stack))return false;
  var server=w.method_8503();if(server==null||p.method_37908()!=w)return false;
  synchronized(CorrectedEquipmentInteractionGate.class){return INSTALLED.containsKey(server);}
 }
}
