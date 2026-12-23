package origins.partybond.root;

import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PrivateNativeCombatInputGate.*;

/** Typed class-controller admission. An admitted source owns per-seat instances, not packets or generic handlers. */
final class CorrectedClassControllerRoster {
 interface Ports {
  NativeStage33PriestAid priest(MinecraftServer s,class_3218 w,class_3222 p,CorrectedCombatBondCompositionUnit.Binding b,PrivateNativeCombatInputGate gate,int tick);
  NativeStage33ClassStrike strike(MinecraftServer s,class_3218 w,class_3222 p,CorrectedCombatBondCompositionUnit.Binding b,PrivateNativeCombatInputGate gate,ClassSkill skill,int tick);
  NativeStage33GuardianAction guardian(MinecraftServer s,class_3218 w,class_3222 p,CorrectedCombatBondCompositionUnit.Binding b,PrivateNativeCombatInputGate gate,int tick);
 }
 private final Ports ports;
 private final Set<ClassSkill> expected;
 CorrectedClassControllerRoster(Ports p,Set<ClassSkill> signed){ports=Objects.requireNonNull(p);expected=Set.copyOf(signed);if(!expected.equals(EnumSet.allOf(ClassSkill.class)))throw new IllegalArgumentException("all ten exact class routes required");}
 Set<ClassSkill> expected(){return expected;}
 boolean bind(MinecraftServer s,class_3218 w,class_3222 p,CorrectedCombatBondCompositionUnit.Binding b,PrivateNativeCombatInputGate gate,ClassAuthority authority,int t){
  if(s==null||w==null||p==null||b==null||gate==null||authority==null||!s.method_18854()||s.method_3780()!=t||!gate.boundTo(s,w,p)||!b.same(b)||!b.profile().correctedSelected())return false;
  var available=CorrectedCombatRoster.classes(b.profile().role());if(available.isEmpty()||!expected.containsAll(available))return false;
  var kind=available.getFirst();
  if(kind.role==6)return gate.retainClassGuardian(authority,ports.guardian(s,w,p,b,gate,t),t);
  if(kind==ClassSkill.PRIEST_AID)return gate.retainClassAid(authority,ports.priest(s,w,p,b,gate,t),t);
  return available.size()==1&&gate.retainClassStrike(authority,ports.strike(s,w,p,b,gate,kind,t),kind,t);
 }
}
