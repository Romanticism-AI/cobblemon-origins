package origins.fishing;
import net.minecraft.*;
import java.util.List;
/** Exact corrected Woodland wet physical source, no old provider activation. */
public final class CorrectedMeltwaterPhysicalReview {
 public static final String STAGE="cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65",GEOMETRY="60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba",PACKSET="ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390",SOURCE="d4ea8f5e7a7a29fe83082c081128861c05a25300dd643fb6bc82984abd1d9c58",REGION="e8632435b864cd72e44f822f8dcdd37ca275346fb0d8bcefa164002bb0e43fb1",WATER_PACKET="a66fdbc4291addebb9d6dbbca3b1ebd6be2d5c1b78c0a895dbec460b22daef02";
 public record Guard(int x,int y,int z,String block,boolean source){}
 static final List<Guard> GUARDS=List.of(
  new Guard(-1289,104,-442,"minecraft:tuff",false),
  new Guard(-1289,104,-441,"minecraft:tuff",false),
  new Guard(-1289,105,-442,"minecraft:moss_block",false),
  new Guard(-1289,105,-441,"minecraft:air",false),
  new Guard(-1289,106,-442,"minecraft:fern",false),
  new Guard(-1289,106,-441,"minecraft:air",false),
  new Guard(-1289,107,-441,"minecraft:air",false),
  new Guard(-1288,103,-442,"minecraft:stone",false),
  new Guard(-1288,103,-441,"minecraft:stone",false),
  new Guard(-1288,104,-443,"minecraft:tuff",false),
  new Guard(-1288,104,-442,"minecraft:water",true),
  new Guard(-1288,104,-441,"minecraft:water",true),
  new Guard(-1288,104,-440,"minecraft:tuff",false),
  new Guard(-1288,105,-443,"minecraft:air",false),
  new Guard(-1288,105,-442,"minecraft:air",false),
  new Guard(-1288,105,-441,"minecraft:air",false),
  new Guard(-1288,105,-440,"minecraft:air",false),
  new Guard(-1288,106,-443,"minecraft:air",false),
  new Guard(-1288,106,-442,"minecraft:air",false),
  new Guard(-1288,106,-441,"minecraft:air",false),
  new Guard(-1288,106,-440,"minecraft:air",false),
  new Guard(-1287,103,-442,"minecraft:stone",false),
  new Guard(-1287,103,-441,"minecraft:stone",false),
  new Guard(-1287,104,-443,"minecraft:tuff",false),
  new Guard(-1287,104,-442,"minecraft:water",true),
  new Guard(-1287,104,-441,"minecraft:water",true),
  new Guard(-1287,104,-440,"minecraft:tuff",false),
  new Guard(-1287,105,-443,"minecraft:air",false),
  new Guard(-1287,105,-442,"minecraft:air",false),
  new Guard(-1287,105,-441,"minecraft:air",false),
  new Guard(-1287,105,-440,"minecraft:air",false),
  new Guard(-1287,106,-443,"minecraft:air",false),
  new Guard(-1287,106,-442,"minecraft:air",false),
  new Guard(-1287,106,-441,"minecraft:air",false),
  new Guard(-1287,106,-440,"minecraft:air",false),
  new Guard(-1287,107,-440,"minecraft:air",false),
  new Guard(-1286,103,-441,"minecraft:stone",false),
  new Guard(-1286,104,-442,"minecraft:tuff",false),
  new Guard(-1286,104,-441,"minecraft:water",true),
  new Guard(-1286,104,-440,"minecraft:tuff",false),
  new Guard(-1286,105,-442,"minecraft:air",false),
  new Guard(-1286,105,-441,"minecraft:air",false),
  new Guard(-1286,105,-440,"minecraft:moss_block",false),
  new Guard(-1286,106,-442,"minecraft:air",false),
  new Guard(-1286,106,-441,"minecraft:air",false),
  new Guard(-1286,106,-440,"minecraft:fern",false),
  new Guard(-1285,104,-441,"minecraft:tuff",false),
  new Guard(-1285,105,-441,"minecraft:air",false),
  new Guard(-1285,106,-441,"minecraft:air",false)
 );
 public interface Custody {
  /** Independently verified exact current corrected geometry/site deployment. Memory only. */
  boolean verifiedCorrectedReview(class_3218 world,String stage,String geometry,String packset,String source,String region,String packet);
 }
 public static boolean inspect(class_3218 world,Custody custody){
  if(world==null||custody==null)return false;
  try{
   var s=world.method_8503();if(!s.method_18854()||s.method_30002()!=world||!class_1937.field_25179.equals(world.method_27983())||!custody.verifiedCorrectedReview(world,STAGE,GEOMETRY,PACKSET,SOURCE,REGION,WATER_PACKET))return false;
   // Full occupancy footprint; never request a chunk load.
   for(int x=((int)Math.floor(FrostpinePsyduckReadiness.X-FrostpinePsyduckReadiness.LOCAL))>>4;x<=((int)Math.floor(FrostpinePsyduckReadiness.X+FrostpinePsyduckReadiness.LOCAL))>>4;x++)
    for(int z=((int)Math.floor(FrostpinePsyduckReadiness.Z-FrostpinePsyduckReadiness.LOCAL))>>4;z<=((int)Math.floor(FrostpinePsyduckReadiness.Z+FrostpinePsyduckReadiness.LOCAL))>>4;z++)if(world.method_14178().method_21730(x,z)==null)return false;
   for(var g:GUARDS){var state=FrostpinePsyduckReadiness.block(world,g.x,g.y,g.z);if(!FrostpinePsyduckReadiness.is(state,g.block)||g.source&&!state.method_26227().method_15771())return false;}
   return custody.verifiedCorrectedReview(world,STAGE,GEOMETRY,PACKSET,SOURCE,REGION,WATER_PACKET);
  }catch(RuntimeException|LinkageError refused){return false;}
 }
 private CorrectedMeltwaterPhysicalReview(){}
}
