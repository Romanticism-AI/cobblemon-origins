package origins.partybond.root;

import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import java.util.UUID;
import static origins.partybond.root.PrivateCombatInputScheduler.*;

/** Unforgeable in-package original player command + exact selected native root admission. */
public final class NativeFieldEntryWitness {
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final PrivateNativeCombatInputGate gate;private final UUID specimen;private final int tick;private final boolean classMode;
 private boolean consumed;
 private NativeFieldEntryWitness(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,UUID id,int t,boolean classMode){this.classMode=classMode;server=s;world=w;actor=p;gate=g;specimen=id;tick=t;}
 static NativeFieldEntryWitness accept(class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,CorrectedCombatBondCompositionUnit.NativeCommand original,int t){
  if(w==null||p==null||g==null||original==null||original.actor()!=p||original.tick()!=t||original.saved()!=w.method_8510()||!java.util.Set.of("field_enter","class_field_enter").contains(original.action())||!original.direction().equals("none")||!g.boundTo(w.method_8503(),w,p)||!g.fieldV2(t))return null;
  boolean classMode=original.action().equals("class_field_enter");var a=g.selectedBond(t);var root=g.selectedScopeRead(t);if(a==null||root==null||!eligible(a,classMode)||!(root.affinity() instanceof CorrectedBondDeck.Affinity affinity)||!affinity.valid()||!classMode&&!"ghost".equals(affinity.name())||!CorrectedCombatBondCompositionUnit.exactOriginal(original))return null;
  return new NativeFieldEntryWitness(w.method_8503(),w,p,g,a.specimen(),t,classMode);
 }
 private static boolean eligible(CorrectedRootBondEligibility.Verified a,boolean classMode){return classMode?java.util.Set.of(Role.WARRIOR,Role.ROGUE,Role.HUNTER,Role.MAGE).contains(a.role()):a.role()==Role.GUARDIAN&&"F041".equals(a.family());}
 public boolean classMode(){return classMode;}
 public UUID specimen(){return specimen;}
 public boolean consume(MinecraftServer s,class_3218 w,class_3222 p,int t){
  if(consumed||s!=server||w!=world||p!=actor||t!=tick||!s.method_18854()||s.method_3780()!=t||!gate.boundTo(s,w,p)||!gate.fieldV2(t))return false;var a=gate.selectedBond(t);if(a==null||!specimen.equals(a.specimen())||!eligible(a,classMode))return false;consumed=true;return true;
 }
}
