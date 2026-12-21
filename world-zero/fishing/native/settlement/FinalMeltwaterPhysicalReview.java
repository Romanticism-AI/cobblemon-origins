package origins.fishing;
import net.minecraft.class_1937;
import net.minecraft.class_3218;
/** Independent OFF final wet map review. Does not change 8946 paced provider or old rehearsal host. */
final class FinalMeltwaterPhysicalReview{
 static final String GEOMETRY="cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e";
 static final String STAGE="591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a";
 static final String OLD_WET="8946297f5d1d348ba708e866f9e6314e3ad6fc128cba5726bc8bdd486bbee994";
 static final String REGION="8d36974de4e3aeed73ed6c33b29ff2f54349c1a8657ba0872314e9dd15ef7777";
 static final String WATER_PACKET="4bf65eb49cf5a9fcda06fdb6397f25a98256049d7f27e954707a334a275d47fe";
 interface Custody{
  /** Independently signed exact OFF 33 review; no game-thread disk read or ascribed spawn authority. */
  boolean verifiedOffReview(class_3218 world,String stage,String geometry,String region,String packet);
 }
 static boolean inspect(class_3218 world,Custody custody){
  if(world==null||custody==null)return false;
  try{var s=world.method_8503();if(!s.method_18854()||s.method_30002()!=world||!class_1937.field_25179.equals(world.method_27983())||!custody.verifiedOffReview(world,STAGE,GEOMETRY,REGION,WATER_PACKET)||!FrostpinePsyduckReadiness.geometry(world))return false;
   for(int[] p:new int[][]{{-1289,-441},{-1287,-440}}){int x=p[0],z=p[1];if(!FrostpinePsyduckReadiness.is(FrostpinePsyduckReadiness.block(world,x,104,z),"minecraft:tuff"))return false;for(int y=105;y<=107;y++)if(!FrostpinePsyduckReadiness.is(FrostpinePsyduckReadiness.block(world,x,y,z),"minecraft:air"))return false;}
   return custody.verifiedOffReview(world,STAGE,GEOMETRY,REGION,WATER_PACKET);
  }catch(RuntimeException|LinkageError refused){return false;}
 }
 private FinalMeltwaterPhysicalReview(){}
}
