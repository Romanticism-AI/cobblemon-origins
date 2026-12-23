package origins.partybond.root;

import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
import static origins.partybond.root.TideSlidePolicy.*;

/** Actual native dry-support, body collision and obstruction measurements for
 * F007 proposal; mock actor only. No native ability/position packet issuance. */
public final class OriginsAbraTeleportPathGameTest implements FabricGameTest{
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void nativeAbraForwardDrySweep(class_4516 c){
  var w=c.method_35943();var stone=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:polished_andesite")).orElseThrow();var air=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:air")).orElseThrow();
  for(int x=1;x<=10;x++)for(int z=1;z<=10;z++){c.method_35984(new class_2338(x,1,z),stone);c.method_35984(new class_2338(x,2,z),air);c.method_35984(new class_2338(x,3,z),air);}
  var mock=c.method_36021(class_1934.field_9215);var feet=c.method_36052(new class_2338(2,2,3));mock.method_5814(feet.method_10263()+.5,feet.method_10264(),feet.method_10260()+.5);
  var p=mock.method_19538();var b=mock.method_5829();var from=new V(p.field_1352,p.field_1351,p.field_1350);var body=new Box(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324);var leash=new Box(from.x()-2,from.y()-1,from.z()-2,from.x()+7,from.y()+3,from.z()+7);
  Ground nativeGround=NativeAbraDryGround.exact(w,mock);c.method_46226(nativeGround!=null,"actual root-specific native terrain reader");
  var plan=CorrectedAbraTeleportPath.plan(from,body,leash,1,0,nativeGround);
  c.method_46226(plan!=null&&Math.abs(plan.arrival().x()-from.x()-6.0)<1e-6&&plan.arrival().z()==from.z()&&plan.arrival().y()==from.y(),"actual native mock body on dry forward path");
  c.method_35984(new class_2338(4,2,3),stone);c.method_46226(CorrectedAbraTeleportPath.plan(from,body,leash,1,0,nativeGround)==null,"actual native foot obstruction must fail");
  c.method_35984(new class_2338(4,2,3),air);c.method_35984(new class_2338(4,1,3),air);c.method_46226(CorrectedAbraTeleportPath.plan(from,body,leash,1,0,nativeGround)==null,"actual native unsupported gap must fail");
  c.method_35984(new class_2338(4,1,3),stone);c.method_46226(CorrectedAbraTeleportPath.plan(from,body,leash,1,0,nativeGround).equals(plan),"exact native restored dry path");
  c.method_35984(new class_2338(7,2,3),stone);var shortPath=CorrectedAbraTeleportPath.plan(from,body,leash,1,0,nativeGround);
  c.method_46226(shortPath!=null&&Math.abs(shortPath.arrival().x()-from.x()-4)<1e-6,"actual farther wall stops at safe prefix");c.method_35984(new class_2338(7,2,3),air);
  c.method_35984(new class_2338(3,2,7),stone);var diagonal=CorrectedAbraTeleportPath.plan(from,body,leash,1,1,nativeGround);
  c.method_46226(diagonal!=null&&Math.abs(Math.hypot(diagonal.arrival().x()-from.x(),diagonal.arrival().z()-from.z())-6)<1e-6,"off-corridor diagonal obstruction does not block exact sweep");
  c.method_35984(new class_2338(3,2,7),air);
  for(String material:java.util.List.of("minecraft:snow_block","minecraft:packed_ice","minecraft:grass_block")){
   var block=class_7923.field_41175.method_17966(class_2960.method_60654(material)).orElseThrow();c.method_35984(new class_2338(4,1,3),block);
   c.method_46226(CorrectedAbraTeleportPath.plan(from,body,leash,1,0,nativeGround).equals(plan),"natural safe dry support "+material);
  }
  for(String bad:java.util.List.of("minecraft:powder_snow","minecraft:magma_block","minecraft:gravel")){
   var block=class_7923.field_41175.method_17966(class_2960.method_60654(bad)).orElseThrow();c.method_35984(new class_2338(4,1,3),block);
   c.method_46226(CorrectedAbraTeleportPath.plan(from,body,leash,1,0,nativeGround)==null,"unsafe support refused "+bad);
  }
  c.method_35984(new class_2338(4,1,3),stone);
  c.method_46226(mock.method_19538().equals(p),"geometry probe must not move native mock");
  System.out.println("ORIGINS_ABRA_TELEPORT_GEOMETRY {\"actualNativeDrySweep\":true,\"forwardBlocks\":6.0,\"farWallPrefix\":4.0,\"offCorridorDiagonal\":true,\"naturalDrySupports\":3,\"unsafeSupportsRefused\":3,\"obstructionRejected\":true,\"supportGapRejected\":true,\"restoredExact\":true,\"mockMovementWritten\":false,\"clientAcknowledgementObserved\":false}");
  c.method_36036();
 }
}
