package origins.workshop;
import java.security.PublicKey;
import java.util.*;
import net.minecraft.class_1937;
import net.minecraft.class_3218;
import net.minecraft.class_3176;
/** Native read-only witness: actual ResourcePackManager and actual world DataPackSettings.
 * It accepts no mount or mutation. Signature/file byte custody is independently supervisor-bound. */
final class NativeFinalPhysicalStageScope{
 interface Custody {
  UUID worldLineage(class_3218 world);
  /** No filesystem reads on server thread; separate immutable staged bytes and anti-reload fence. */
  boolean stillExactOffStage(class_3218 world,String stage,String level,String geometry,Map<String,String> exactFiles,long epoch);
 }
 static FinalPhysicalStageScope.Seal inspect(class_3218 world,FinalPhysicalStageScope.Signed signed,PublicKey trust,String trustDigest,UUID deployment,long epoch,Custody custody){
  if(world==null||custody==null)return null;
  try{var server=world.method_8503();if(!(server instanceof class_3176)||!server.method_18854()||server.method_30002()!=world||!class_1937.field_25179.equals(world.method_27983())||!server.method_3860()||!server.method_3828()||server.method_3724()||!server.method_43500())return null;
   var manager=server.method_3836();var settings=server.method_27728().method_29589().comp_1010();if(!manager.method_29210().stream().sorted().toList().equals(List.of("vanilla")))return null;
   if(!custody.stillExactOffStage(world,FinalPhysicalStageScope.STAGE,FinalPhysicalStageScope.LEVEL,FinalPhysicalStageScope.GEOMETRY,FinalPhysicalStageScope.PACKS,epoch))return null;
   var seal=FinalPhysicalStageScope.verify(signed,trust,trustDigest,custody.worldLineage(world),deployment,epoch,manager.method_29206(),settings.method_29547(),settings.method_29550());
   return seal!=null&&custody.stillExactOffStage(world,FinalPhysicalStageScope.STAGE,FinalPhysicalStageScope.LEVEL,FinalPhysicalStageScope.GEOMETRY,FinalPhysicalStageScope.PACKS,epoch)?seal:null;
  }catch(RuntimeException|LinkageError refused){return null;}
 }
}
