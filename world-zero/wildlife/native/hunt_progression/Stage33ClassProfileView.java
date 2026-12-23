package origins.huntxp;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Shared opaque authenticated class profile: exact original L1/L2 and PAID bridge or earned durable L3–10. No third implementation or score-only fallback. */
public sealed interface Stage33ClassProfileView permits Stage33NineTalentCombatView,Stage33OriginCombatView,Stage33SelectedEarnedCombatView,Stage33CorrectedOriginCombatView,Stage33RetainedCaptureProfile{
 int role();int level();int xp();long profileRevision();String nativeProfileSha();long talentRevision();int choice(int level);List<Integer> choices();UUID account();
 /** Exact current native proof field map, already independently read; not caller editable. */
 Map<String,Object> fields();
 boolean originOnly();
 default boolean correctedSelected(){return false;}
 /** Exact frozen stock-capture read only, never a combat or gear effect source. */
 default boolean captureOnly(){return false;}
 default boolean gearOnly(){return false;}
 default boolean signatureOnly(){return false;}
 default boolean retainedOnly(){return captureOnly()||gearOnly()||signatureOnly();}
 boolean sameLoadout(Stage33ClassProfileView a);
 boolean current(MinecraftServer s,class_3218 w,class_3222 actor,Object admittedSession,Object life,Object profile,Object room,int tick);
}
