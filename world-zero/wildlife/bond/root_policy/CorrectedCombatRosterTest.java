package origins.partybond.root;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
import static origins.partybond.root.PrivateNativeCombatInputGate.ClassSkill;
/** Exact canonical roster checks executable without a player or mounted world. */
public final class CorrectedCombatRosterTest {
 private static int checks;private static void ok(boolean v){checks++;if(!v)throw new AssertionError("check "+checks);}
 public static void main(String[] args)throws Exception{
  var book=RootBondPolicy.readExact(Path.of(args[0]));var routes=EnumSet.allOf(Skill.class);routes.removeIf(x->x.role==Role.GUARDIAN_RESERVED);
  var ports=new CorrectedNativeBondFactories.Ports(){public <T>T get(Class<T> type,Skill k,MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate gate,CorrectedCombatBondCompositionUnit.NativeCommand original,int tick){throw new AssertionError("roster test must not open effect controllers");}};
  var factories=CorrectedNativeBondFactories.explicit(ports,routes);var roster=CorrectedCombatRoster.exact(book,factories,routes);
  ok(roster.rows().size()==90);ok(roster.wired().size()==224);ok(roster.rows().stream().filter(x->!x.wired().isEmpty()).count()==76);ok(roster.rows().stream().filter(x->x.role()==Role.GUARDIAN).count()==15);
  for(var row:roster.rows()){ok(row.wired().size()==row.candidates().size());for(var skill:row.wired()){ok(roster.supports(skill)&&roster.candidate(skill));ok(CorrectedCombatRoster.canonical(skill.family).equals(row.family())&&skill.role==row.role());}}
  ok(!roster.supports(Skill.IRON_BRACE));ok(!roster.supports(Skill.GUARDIAN_RAZOR_LEAF));ok(!roster.supports(Skill.GUARDIAN_RUBBLE_FAN));
  ok(roster.supports(Skill.CORRECTED_TURTWIG_RAZOR_LEAF));ok(roster.supports(Skill.CORRECTED_DWEBBLE_RUBBLE_FAN));ok(roster.supports(Skill.CORRECTED_DUSKULL_GAZE));ok(roster.supports(Skill.CORRECTED_DUSKULL_GRAVE));ok(roster.supports(Skill.CORRECTED_THREAD_GUARD));ok(roster.supports(Skill.CORRECTED_ARON_IRON_BRACE));ok(roster.supports(Skill.CORRECTED_HOOTHOOT_DREAM_EATER));ok(roster.supports(Skill.CORRECTED_PIDGEY_QUICK_ATTACK));ok(roster.supports(Skill.CORRECTED_ABRA_TELEPORT));
  for(int role=1;role<=6;role++){var skills=CorrectedCombatRoster.classes(role);ok(skills.size()==(role==6?5:1));for(var skill:skills){ok(CorrectedCombatRoster.classLevel(skill,10));ok(!CorrectedCombatRoster.classLevel(skill,0));ok(!CorrectedCombatRoster.classLevel(skill,11));}}
  ok(!CorrectedCombatRoster.classLevel(ClassSkill.GUARDIAN_CHALLENGE,1));
  System.out.println("Corrected exact combat roster checks="+checks+"; 224 candidate typed routes, 76/90 families, 10 baseline class routes; no runtime mounting");
 }
}
