package origins.partybond.root;

import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
import static origins.partybond.root.TideSlidePolicy.*;

/** Actual native dry-support, body collision and obstruction measurements for
 * F004 proposal; mock actor only. No native ability/position packet issuance. */
public final class OriginsPidgeyQuickPathGameTest implements FabricGameTest{
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void nativeQuickForwardDrySweep(class_4516 c){
  var w=c.method_35943();var stone=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:polished_andesite")).orElseThrow();var air=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:air")).orElseThrow();
  for(int x=1;x<=7;x++)for(int z=1;z<=5;z++){c.method_35984(new class_2338(x,1,z),stone);c.method_35984(new class_2338(x,2,z),air);c.method_35984(new class_2338(x,3,z),air);}
  var mock=c.method_36021(class_1934.field_9215);var feet=c.method_36052(new class_2338(2,2,3));mock.method_5814(feet.method_10263()+.5,feet.method_10264(),feet.method_10260()+.5);
  var p=mock.method_19538();var b=mock.method_5829();var from=new V(p.field_1352,p.field_1351,p.field_1350);var body=new Box(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324);var leash=new Box(from.x()-2,from.y()-1,from.z()-2,from.x()+5,from.y()+3,from.z()+2);
  Ground nativeGround=new Ground(){
   public boolean loaded(int x,int z){return w.method_14178().method_21730(x>>4,z>>4)!=null;}
   public boolean drySupport(int x,int y,int z){var pos=new class_2338(x,y,z);var s=w.method_8320(pos);return s.method_26227().method_15769()&&s.method_26206(w,pos,class_2350.field_11036)&&s.method_26204()==stone;}
   public boolean dryAir(int x,int y,int z){var s=w.method_8320(new class_2338(x,y,z));return s.method_26215()&&s.method_26227().method_15769();}
   public boolean collisionFree(Box s){return w.method_8587(mock,new class_238(s.x0(),s.y0(),s.z0(),s.x1(),s.y1(),s.z1()));}
  };
  var plan=CorrectedPidgeyQuickPath.plan(from,body,leash,1,0,4,nativeGround);
  c.method_46226(plan!=null&&Math.abs(plan.arrival().x()-from.x()-3.25)<1e-6&&plan.arrival().z()==from.z()&&plan.arrival().y()==from.y(),"actual native mock body on dry forward path");
  c.method_35984(new class_2338(4,2,3),stone);c.method_46226(CorrectedPidgeyQuickPath.plan(from,body,leash,1,0,4,nativeGround)==null,"actual native foot obstruction must fail");
  c.method_35984(new class_2338(4,2,3),air);c.method_35984(new class_2338(4,1,3),air);c.method_46226(CorrectedPidgeyQuickPath.plan(from,body,leash,1,0,4,nativeGround)==null,"actual native unsupported gap must fail");
  c.method_35984(new class_2338(4,1,3),stone);c.method_46226(CorrectedPidgeyQuickPath.plan(from,body,leash,1,0,4,nativeGround).equals(plan),"exact native restored dry path");
  c.method_46226(mock.method_19538().equals(p),"geometry probe must not move native mock");
  System.out.println("ORIGINS_PIDGEY_QUICK_GEOMETRY {\"actualNativeDrySweep\":true,\"forwardBlocks\":3.25,\"obstructionRejected\":true,\"supportGapRejected\":true,\"restoredExact\":true,\"mockMovementWritten\":false,\"clientAcknowledgementObserved\":false}");
  c.method_36036();
 }
}
