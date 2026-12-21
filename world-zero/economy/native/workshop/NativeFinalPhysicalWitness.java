package origins.workshop;
import java.security.PublicKey;
import java.util.*;
import net.minecraft.class_2338;
import net.minecraft.class_3218;
import net.minecraft.class_7923;
/** Actual loaded site block reads only. Partial unloaded world never passes; no tickets or commands. */
final class NativeFinalPhysicalWitness{
 record Witness(FinalPhysicalStageScope.Seal scope,String site,int exactStates){boolean mutationAuthorized(){return false;}}
 static Witness inspect(class_3218 world,String site,FinalPhysicalStageScope.Signed signed,PublicKey trust,String trustDigest,UUID deployment,long epoch,NativeFinalPhysicalStageScope.Custody custody){
  var expected=FinalPhysicalWitnessBook.GROUPS.get(site);if(expected==null)return null;
  var seal=NativeFinalPhysicalStageScope.inspect(world,signed,trust,trustDigest,deployment,epoch,custody);if(seal==null)return null;
  try{for(var b:expected){var chunk=world.method_14178().method_21730(b.x()>>4,b.z()>>4);if(chunk==null)return null;var state=chunk.method_8320(new class_2338(b.x(),b.y(),b.z()));var material=class_7923.field_41175.method_10221(state.method_26204());if(material==null||!b.material().equals(material.toString())||("minecraft:water".equals(b.material())&&!state.method_26227().method_15771()))return null;}
   return seal.equals(NativeFinalPhysicalStageScope.inspect(world,signed,trust,trustDigest,deployment,epoch,custody))?new Witness(seal,site,expected.size()):null;
  }catch(RuntimeException|LinkageError refused){return null;}
 }
}
