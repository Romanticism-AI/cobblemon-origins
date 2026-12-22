package origins.nativeproof;
import java.util.*;
import com.cobblemon.mod.common.pokemon.Pokemon;
import net.minecraft.class_2487;
/** Native Pokémon persistentData marker. This is custody, not credit;
 * may be removed only by a distinct independently durable clear lifecycle. */
public final class CorrectedCaptureCustodyMarker {
 public static final String KEY="origins_corrected_capture_custody_v1";
 private CorrectedCaptureCustodyMarker(){}
 static Map<String,String> fields(CorrectedOriginScope scope,String slot,long generation,UUID entity,UUID pokemon,UUID actor,UUID session,UUID reservation,String preparedSha){
  return Map.ofEntries(Map.entry("schema",KEY),Map.entry("deployment",FiftyRegionalAdmission.hex(scope.deployment())),Map.entry("world",FiftyRegionalAdmission.hex(scope.world())),Map.entry("stage",scope.stage()),Map.entry("archive",scope.archive()),Map.entry("packset",scope.packset()),Map.entry("slot",slot),Map.entry("generation",Long.toString(generation)),Map.entry("entity",FiftyRegionalAdmission.hex(entity)),Map.entry("pokemon",FiftyRegionalAdmission.hex(pokemon)),Map.entry("actor",FiftyRegionalAdmission.hex(actor)),Map.entry("session",FiftyRegionalAdmission.hex(session)),Map.entry("reservation",FiftyRegionalAdmission.hex(reservation)),Map.entry("preparedSha",preparedSha));
 }
 static Map<String,String> fields(CorrectedCaptureSpawnHost.Prepared p)throws Exception{return fields(p.paid().scope(),p.slot(),p.generation(),p.entity(),p.pokemon(),p.actor(),p.session(),p.paid().reservation(),p.sha());}
 static Map<String,String> fields(CorrectedCaptureNativeObserver.Seat s,String prepared){return fields(s.scope(),s.slot(),s.generation(),s.entity(),s.pokemon(),s.actor(),s.session(),s.ballReservation(),prepared);}
 static class_2487 nbt(Map<String,String> m){var n=new class_2487();m.forEach(n::method_10582);return n;}
 static boolean exact(class_2487 persistent,Map<String,String> m){try{return persistent!=null&&persistent.method_10573(KEY,10)&&persistent.method_10562(KEY).equals(nbt(m));}catch(RuntimeException|LinkageError denied){return false;}}
 public static boolean present(Pokemon p){try{return p!=null&&p.getPersistentData()!=null&&p.getPersistentData().method_10545(KEY);}catch(RuntimeException|LinkageError denied){return true;}}
 static boolean mark(CorrectedCaptureSpawnHost.Prepared p,Pokemon m){try{if(p==null||m==null||!p.pokemon().equals(m.getUuid())||m.getOwnerUUID()!=null||m.getPersistentData()==null||present(m))return false;var data=m.getPersistentData();var fields=fields(p);var unchanged=data.method_10553();unchanged.method_10566(KEY,nbt(fields));data.method_10566(KEY,nbt(fields));return data.equals(unchanged)&&exact(data,fields);}catch(Exception|LinkageError denied){return false;}}
 static boolean matches(CorrectedCaptureSpawnHost.Prepared p,Pokemon m){try{return m!=null&&p.pokemon().equals(m.getUuid())&&exact(m.getPersistentData(),fields(p));}catch(Exception|LinkageError denied){return false;}}
 /** Native caller proves exact current owned original and durable permit
  * before invoking this package-only one-key mutation. */
 static boolean clear(Pokemon p,CorrectedCaptureNativeObserver.Seat seat,String prepared,boolean recoveryAbsent){
  try{if(p==null||seat==null||!seat.valid()||!seat.actor().equals(p.getOwnerUUID())||!seat.pokemon().equals(p.getUuid())||p.getPersistentData()==null||!FiftyRegionalAdmission.digest(prepared))return false;var data=p.getPersistentData();if(!present(p))return recoveryAbsent;
   var m=fields(seat,prepared);if(!exact(data,m))return false;var expected=data.method_10553();expected.method_10551(KEY);data.method_10551(KEY);return data.equals(expected)&&!present(p);
  }catch(RuntimeException|LinkageError denied){return false;}
 }
}
