package origins.workshop;

import java.util.*;
import net.minecraft.class_2338;
import net.minecraft.class_2960;
import net.minecraft.class_3218;
import net.minecraft.class_7923;

/** Independent reviewed survey identity and physical block witness for future
 * capture nursery. Does not authorize harvest, player credit, marker or runtime.
 * Exact current 33 geometry has no physically authored nursery, so only a
 * separately proved successor can eventually satisfy physical(). */
final class NativeCaptureNurserySite{
 record Survey(String id,String realm,String output,int hx,int hy,int hz,int sx,int sy,int sz,String hostGround,String stanceGround){
  class_2338 host(){return new class_2338(hx,hy,hz);}
  class_2338 stance(){return new class_2338(sx,sy,sz);}
 }
 static final List<Survey> SURVEY=List.of(
  new Survey("articuno_apricorn_1","Articuno","cobblemon:red_apricorn",-1241,116,-503,-1241,116,-502,"minecraft:tuff","minecraft:tuff"),
  new Survey("articuno_apricorn_2","Articuno","cobblemon:red_apricorn",-1255,112,-500,-1255,112,-501,"minecraft:tuff","minecraft:tuff"),
  new Survey("articuno_apricorn_3","Articuno","cobblemon:red_apricorn",-1263,110,-494,-1263,110,-495,"minecraft:tuff","minecraft:tuff"),
  new Survey("articuno_apricorn_4","Articuno","cobblemon:red_apricorn",-1266,110,-483,-1265,110,-483,"minecraft:andesite","minecraft:andesite"),
  new Survey("articuno_copper_wash","Articuno","minecraft:raw_copper",-1264,111,-473,-1263,111,-473,"minecraft:andesite","minecraft:andesite"),
  new Survey("zapdos_apricorn_1","Zapdos","cobblemon:red_apricorn",694,75,334,694,75,333,"minecraft:clay","minecraft:clay"),
  new Survey("zapdos_apricorn_2","Zapdos","cobblemon:red_apricorn",698,74,342,699,74,342,"minecraft:clay","minecraft:clay"),
  new Survey("zapdos_apricorn_3","Zapdos","cobblemon:red_apricorn",707,74,350,706,74,350,"minecraft:clay","minecraft:clay"),
  new Survey("zapdos_apricorn_4","Zapdos","cobblemon:red_apricorn",707,77,364,706,77,364,"minecraft:tuff","minecraft:tuff"),
  new Survey("zapdos_copper_wash","Zapdos","minecraft:raw_copper",705,82,376,706,82,376,"minecraft:basalt","minecraft:basalt"),
  new Survey("moltres_apricorn_1","Moltres","cobblemon:red_apricorn",-896,98,615,-895,98,615,"minecraft:terracotta","minecraft:terracotta"),
  new Survey("moltres_apricorn_2","Moltres","cobblemon:red_apricorn",-877,98,608,-877,98,609,"minecraft:tuff","minecraft:tuff"),
  new Survey("moltres_apricorn_3","Moltres","cobblemon:red_apricorn",-865,102,607,-865,102,608,"minecraft:tuff","minecraft:tuff"),
  new Survey("moltres_apricorn_4","Moltres","cobblemon:red_apricorn",-856,101,606,-855,101,606,"minecraft:tuff","minecraft:tuff"),
  new Survey("moltres_copper_wash","Moltres","minecraft:raw_copper",-856,94,594,-855,94,594,"minecraft:terracotta","minecraft:terracotta")
 );
 record Cell(int x,int y,int z,NativeCaptureNurseryPalette.State state){
  class_2338 pos(){return new class_2338(x,y,z);}
 }
 record Candidate(String id,String successorGeometry,String layoutProof,String rootGround,List<Cell> additions){
  Candidate{additions=List.copyOf(additions);}
 }
 record Witness(String id,String successorGeometry,String layoutProof,class_2338 target,class_2338 stance,
                String item,String realm){}
 static Survey survey(String id){return SURVEY.stream().filter(s->s.id.equals(id)).findFirst().orElse(null);}
 private static boolean hash(String x){return NativeCaptureStockReceipt.hash(x);}
 private static boolean eq(Cell c,int x,int y,int z){return c.x==x&&c.y==y&&c.z==z;}
 private static Cell get(List<Cell> cells,int x,int y,int z){return cells.stream().filter(c->eq(c,x,y,z)).findFirst().orElse(null);}
 private static boolean is(Cell c,NativeCaptureNurseryPalette.State s){return c!=null&&s.equals(c.state);}
 /** Exact shape derived from the source survey's native footprint rules; no
  * arbitrary native positions or larger structures may masquerade as this site. */
 static boolean shape(Candidate v){
  if(v==null||!hash(v.successorGeometry)||!hash(v.layoutProof)||FinalPhysicalStageScope.GEOMETRY.equals(v.successorGeometry)||
     FinalPhysicalStageScope.STAGE.equals(v.successorGeometry)||v.additions.isEmpty()||v.additions.size()>6||
     v.additions.stream().anyMatch(c->c==null||c.state==null)||v.additions.stream().map(Cell::pos).distinct().count()!=v.additions.size())return false;
  var s=survey(v.id);if(s==null)return false;
  if(NativeCaptureBallStock.RAW.equals(s.output))return v.rootGround==null&&v.additions.size()==1&&is(get(v.additions,s.hx,s.hy,s.hz),NativeCaptureNurseryPalette.ore());
  var fruit=get(v.additions,s.hx,s.hy+1,s.hz);
  if(fruit==null)fruit=get(v.additions,s.hx,s.hy+2,s.hz);
  if(v.rootGround==null||!v.rootGround.matches("minecraft:[a-z_]+")||Set.of("minecraft:air","minecraft:water").contains(v.rootGround))return false;
  if(fruit==null||!NativeCaptureNurseryPalette.APR.equals(fruit.state.name()))return false;
  String face=fruit.state.properties().get("facing");if(face==null||!NativeCaptureNurseryPalette.fruit(3,face).equals(fruit.state))return false;
  int dx,dz;
  switch(face){case "north"->{dx=0;dz=-1;}case "south"->{dx=0;dz=1;}case "west"->{dx=-1;dz=0;}case "east"->{dx=1;dz=0;}default->{return false;}}
  if(s.hx+dx==s.sx&&s.hz+dz==s.sz)return false; // attachment never faces into the player stance
  int y=fruit.y;var support=get(v.additions,s.hx+dx,y,s.hz+dz);var root=get(v.additions,s.hx+dx,y-1,s.hz+dz);
  var crown=get(v.additions,s.hx+dx,y+1,s.hz+dz);
  if(!is(support,NativeCaptureNurseryPalette.leaf(1))||!is(root,NativeCaptureNurseryPalette.trunk())||!is(crown,NativeCaptureNurseryPalette.leaf(2)))return false;
  int sideX=s.realm.equals("Moltres")?dz:-dz,sideZ=s.realm.equals("Moltres")?-dx:dx;
  for(Cell c:v.additions){
   if(c.equals(fruit)||c.equals(support)||c.equals(root)||c.equals(crown))continue;
   if(eq(c,s.hx+dx+sideX,y+1,s.hz+dz+sideZ)&&is(c,NativeCaptureNurseryPalette.leaf(3)))continue;
   if(s.realm.equals("Zapdos")&&eq(c,s.hx+dx-sideX,y,s.hz+dz-sideZ)&&is(c,NativeCaptureNurseryPalette.leaf(2)))continue;
   return false;
  }
  return true;
 }
 static boolean loaded(class_3218 w,class_2338 p){
  return w.method_8398().method_12123(p.method_10263()>>4,p.method_10260()>>4);
 }
 static boolean exact(class_3218 w,int x,int y,int z,String material){
  var p=new class_2338(x,y,z);if(!loaded(w,p))return false;var id=class_7923.field_41175.method_10221(w.method_8320(p).method_26204());
  return id!=null&&id.equals(class_2960.method_60654(material));
 }
 /** Must be called on the native server thread against actually loaded blocks.
  * The successor signed layout/file proof is not supplied by this witness. */
 static Witness physical(class_3218 w,Candidate v){
  if(w==null||!shape(v)||!w.method_8503().method_18854())return null;
  try{
   var s=survey(v.id);var registry=w.method_30349();
   if(!NativeCaptureNurseryPalette.fullNative(registry)||
      !exact(w,s.hx,s.hy-1,s.hz,s.hostGround)||!exact(w,s.sx,s.sy-1,s.sz,s.stanceGround)||
      !exact(w,s.sx,s.sy,s.sz,"minecraft:air")||!exact(w,s.sx,s.sy+1,s.sz,"minecraft:air"))return null;
   for(Cell c:v.additions){
    if(!loaded(w,c.pos())||w.method_8320(c.pos())!=NativeCaptureNurseryPalette.decode(c.state,registry))return null;
   }
   class_2338 target=s.host();
   if(NativeCaptureBallStock.APR.equals(s.output)){
    var fruit=v.additions.stream().filter(c->NativeCaptureNurseryPalette.APR.equals(c.state.name())).findFirst().orElse(null);var support=v.additions.stream().filter(c->is(c,NativeCaptureNurseryPalette.leaf(1))).findFirst().orElse(null);
    if(fruit==null||support==null||!exact(w,support.x,support.y-2,support.z,v.rootGround)||!NativeCaptureNurseryPalette.attachedMature(w,fruit.pos(),support.pos(),fruit.state.properties().get("facing"),registry))return null;
    target=fruit.pos();
   }
   return new Witness(s.id,v.successorGeometry,v.layoutProof,target,s.stance(),s.output,s.realm);
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 private NativeCaptureNurserySite(){}
}
