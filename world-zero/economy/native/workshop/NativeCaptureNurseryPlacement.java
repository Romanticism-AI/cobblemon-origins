package origins.workshop;

import java.util.*;
import net.minecraft.class_2338;
import net.minecraft.class_2680;
import net.minecraft.class_3218;
import net.minecraft.class_7225;

/** OFF native placement preflight. Produces actual registered state objects and
 * exact insertion order only for physically prepared empty nursery sockets.
 * No world writer, registration, attachment mount, spawn or resource credit. */
final class NativeCaptureNurseryPlacement{
 static final String GROUNDWORKS="a5194d0e425aa95e89dba207320c647ec14b8c45fe4407a5858473f0093b4c9b";
 static final String LAYOUT="1631f0a748fbc5850a34d10c00852b57184d55f5f925593d4336e0ec0f9bb16c";
 record Block(class_2338 at,class_2680 state){}
 record Preflight(String site,String groundworks,String layout,List<Block> blocks){
  Preflight{blocks=List.copyOf(blocks);}
  boolean mutationAuthorized(){return false;}
 }
 static int order(NativeCaptureNurseryPalette.State s){
  if(s.name().equals(NativeCaptureNurseryPalette.LOG))return 0;
  if(s.name().equals(NativeCaptureNurseryPalette.LEAF))return Integer.parseInt(s.properties().get("distance"));
  if(s.name().equals(NativeCaptureNurseryPalette.APR))return 4;
  return 5;
 }
 static List<NativeCaptureNurserySite.Cell> placementOrder(NativeCaptureNurserySite.Candidate v){
  if(!NativeCaptureNurserySite.shape(v)||!GROUNDWORKS.equals(v.successorGeometry())||!LAYOUT.equals(v.layoutProof()))return null;
  var s=NativeCaptureNurserySite.survey(v.id());
  if(s==null)return null;
  if(s.output().equals(NativeCaptureBallStock.RAW))return List.of(); // actual ore already authored
  String soil=s.realm().equals("Zapdos")?"minecraft:dirt":"minecraft:podzol";
  if(!soil.equals(v.rootGround()))return null;
  return v.additions().stream().sorted(Comparator.comparingInt((NativeCaptureNurserySite.Cell x)->order(x.state())).thenComparingInt(NativeCaptureNurserySite.Cell::x).thenComparingInt(NativeCaptureNurserySite.Cell::y).thenComparingInt(NativeCaptureNurserySite.Cell::z)).toList();
 }
 /** Independent host must still authenticate exact candidate/source and all
  * protected-world ordinary writers suppressed before using this preflight.
  * Even successful preflight gives no placement API or stock entitlement. */
 static Preflight review(class_3218 w,NativeCaptureNurserySite.Candidate v){
  var ordered=placementOrder(v);if(w==null||ordered==null||!w.method_8503().method_18854())return null;
  try{
   var s=NativeCaptureNurserySite.survey(v.id());class_7225.class_7874 reg=w.method_30349();
   if(!NativeCaptureNurseryPalette.fullNative(reg)||
      !NativeCaptureNurserySite.exact(w,s.hx(),s.hy()-1,s.hz(),s.hostGround())||
      !NativeCaptureNurserySite.exact(w,s.sx(),s.sy()-1,s.sz(),s.stanceGround())||
      !NativeCaptureNurserySite.exact(w,s.sx(),s.sy(),s.sz(),"minecraft:air")||
      !NativeCaptureNurserySite.exact(w,s.sx(),s.sy()+1,s.sz(),"minecraft:air"))return null;
   var blocks=new ArrayList<Block>();
   if(ordered.isEmpty()){
    if(!NativeCaptureNurserySite.exact(w,s.hx(),s.hy(),s.hz(),"minecraft:copper_ore"))return null;
   }else{
    var root=ordered.getFirst();
    if(!root.state().name().equals(NativeCaptureNurseryPalette.LOG)||
       !NativeCaptureNurserySite.exact(w,root.x(),root.y()-1,root.z(),v.rootGround()))return null;
    for(var c:ordered){
     if(!NativeCaptureNurserySite.exact(w,c.x(),c.y(),c.z(),"minecraft:air"))return null;
     var state=NativeCaptureNurseryPalette.decode(c.state(),reg);if(state==null)return null;
     blocks.add(new Block(c.pos(),state));
    }
   }
   return new Preflight(v.id(),GROUNDWORKS,LAYOUT,blocks);
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 private NativeCaptureNurseryPlacement(){}
}
