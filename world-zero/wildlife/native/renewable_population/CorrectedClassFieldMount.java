package origins.nativeproof;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;
import origins.partybond.root.CorrectedCombatBondCompositionUnit;
import origins.partybond.root.CorrectedCombatRuntimeAssembly;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Sealed exact field-mode host preparation, no caller-defined mount. */
public sealed interface CorrectedClassFieldMount extends AutoCloseable permits CorrectedClassFieldFactory.Prepared,CorrectedClassFieldV3Factory.Prepared{
 CorrectedCombatRuntimeAssembly.FieldWrites writes();
 CorrectedCombatRuntimeAssembly.Defense defense();
 int mountedSites();
 boolean scheduleNative(boolean explicit,MinecraftServer server,class_3218 world,CorrectedNativeOwnerFence fence,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43RuntimeCodeWitness.Witness code,CorrectedCombatBondCompositionUnit combat,CorrectedCaptureWorkerBundle.Reader regional);
 @Override void close();
}
