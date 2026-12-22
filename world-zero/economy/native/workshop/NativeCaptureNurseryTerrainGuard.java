package origins.workshop;
import java.util.*;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2680;
/** Additional exact terrain protections, no native visual/resource mutation
 * permit installed. Ordinary world changes outside this bound review remain
 * transparent. Direct native writer for future stock display remains closed. */
public final class NativeCaptureNurseryTerrainGuard{
 private NativeCaptureNurseryTerrainGuard(){}
 static boolean pistonNear(class_2338 piston){
  if(piston==null)return true;
  // Native push limit is 12 blocks. Include head, destroyed front and a
  // conservative 14-block Manhattan envelope for sticky branches.
  for(var cells:List.of(NativeCaptureNurseryProtection.RESERVED,NativeCaptureNurseryProtection.SOURCE_GUARDS))
   for(var p:cells)if(Math.abs((long)p.x()-piston.method_10263())+Math.abs((long)p.y()-piston.method_10264())+Math.abs((long)p.z()-piston.method_10260())<=14)return true;
  return false;
 }
 public static boolean denyPiston(class_1937 world,class_2338 pos){return NativeCaptureNurseryProtection.protectedWorld(world)&&pistonNear(pos);}
 public static void restrictExplosion(class_1937 world,List<class_2338> affected){
  if(NativeCaptureNurseryProtection.protectedWorld(world)&&affected!=null)affected.removeIf(NativeCaptureNurseryProtection::localProtected);
 }
 public static boolean denyStateWrite(class_1937 world,class_2338 pos,class_2680 next){
  if(!NativeCaptureNurseryProtection.denyOrdinary(world,pos)||CorrectedCaptureNurseryProtection.allowsExactWrite(world,pos,next))return false;
  try{return next==null||!(world instanceof net.minecraft.class_3218 server)||!NativeCaptureNurserySite.loaded(server,pos)||world.method_8320(pos)!=next;}catch(RuntimeException|LinkageError refused){return true;}
 }
}
