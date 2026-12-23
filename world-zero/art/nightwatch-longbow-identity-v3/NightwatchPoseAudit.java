package origins.qa;

import com.google.gson.*;
import java.nio.file.*;
import java.util.*;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Actual Mojang 1.21.1 client model parser and stock ItemTransform / PoseStack
 * matrices, no window, GPU rendering, player admission or resource mounting. */
public final class NightwatchPoseAudit {
 static void require(boolean ok,String message){if(!ok)throw new IllegalStateException(message);}
 static boolean near(float x,float y){return Math.abs(x-y)<0.0002f;}
 static void vector(Object v,JsonArray expected)throws Exception{
  var p=(Vector3f)v;require(near(p.x,expected.get(0).getAsFloat())&&near(p.y,expected.get(1).getAsFloat())&&near(p.z,expected.get(2).getAsFloat()),"actual parsed cuboid changed");
 }
 public static void main(String[] a)throws Exception{
  String raw=Files.readString(Path.of(a[0]));var source=JsonParser.parseString(raw).getAsJsonObject();
  var modelType=Class.forName("ggb");var model=modelType.getMethod("a",String.class).invoke(null,raw);
  var elements=(List<?>)modelType.getMethod("a").invoke(model);var expected=source.getAsJsonArray("elements");require(elements.size()==expected.size(),"stock element count");
  var partType=Class.forName("gfx");var fType=Class.forName("gfy");var uvType=Class.forName("gga");
  int faces=0,rotated=0;var rotationType=Class.forName("gfz");
  for(int i=0;i<elements.size();i++){
   var p=elements.get(i);var e=expected.get(i).getAsJsonObject();vector(partType.getField("a").get(p),e.getAsJsonArray("from"));vector(partType.getField("b").get(p),e.getAsJsonArray("to"));
   var rotation=partType.getField("d").get(p);
   if(e.has("rotation")){
    var exact=e.getAsJsonObject("rotation");require(rotation!=null,"stock rotation missing");
    var pivot=(Vector3f)rotationType.getMethod("a").invoke(rotation);var origin=exact.getAsJsonArray("origin");
    require(near(pivot.x,origin.get(0).getAsFloat()/16)&&near(pivot.y,origin.get(1).getAsFloat()/16)&&near(pivot.z,origin.get(2).getAsFloat()/16),"native rotation pivot changed");
    require(exact.get("axis").getAsString().equals(rotationType.getMethod("b").invoke(rotation).toString().toLowerCase(Locale.ROOT))&&near((Float)rotationType.getMethod("c").invoke(rotation),exact.get("angle").getAsFloat())&&((Boolean)rotationType.getMethod("d").invoke(rotation))==exact.get("rescale").getAsBoolean(),"actual stock rotation mismatch");rotated++;
   }else require(rotation==null,"unexpected stock rotation");
   var map=(Map<?,?>)partType.getField("c").get(p);var wanted=e.getAsJsonObject("faces");require(map.size()==wanted.size(),"stock model face count");
   for(var entry:map.entrySet()){
    String direction=entry.getKey().toString().toLowerCase(Locale.ROOT);var f=wanted.getAsJsonObject(direction);require(f!=null,"stock parsed face name "+direction);
    var uv=fType.getMethod("d").invoke(entry.getValue());var coords=(float[])uvType.getField("a").get(uv);var exact=f.getAsJsonArray("uv");for(int n=0;n<4;n++)require(near(coords[n],exact.get(n).getAsFloat()),"actual stock UV differs");
    require(f.get("texture").getAsString().equals(fType.getMethod("c").invoke(entry.getValue())),"stock face texture differs");faces++;
   }
  }
  var display=modelType.getMethod("h").invoke(model);var transforms=Class.forName("ggi");var enumeration=Class.forName("cun");var transformType=Class.forName("ggh");var poseType=Class.forName("fbi");var topType=Class.forName("fbi$a");
  var matrices=new TreeMap<String,float[]>();var grips=new TreeMap<String,float[]>();var grip=new Vector3f(Float.parseFloat(a[2])/16-.5f,Float.parseFloat(a[3])/16-.5f,Float.parseFloat(a[4])/16-.5f);
  for(Object position:enumeration.getEnumConstants()){
   String name=(String)enumeration.getMethod("c").invoke(position);
   if(!source.getAsJsonObject("display").has(name))continue;
   var transform=transforms.getMethod("a",enumeration).invoke(display,position);var pose=poseType.getConstructor().newInstance();
   boolean left=name.endsWith("lefthand");transformType.getMethod("a",boolean.class,poseType).invoke(transform,left,pose);
   var state=poseType.getMethod("c").invoke(pose);var matrix=(Matrix4f)topType.getMethod("a").invoke(state);
   matrices.put(name,matrix.get(new float[16]));var pos=matrix.transformPosition(new Vector3f(grip));grips.put(name,new float[]{pos.x*16,pos.y*16,pos.z*16});
  }
  require(matrices.keySet().equals(source.getAsJsonObject("display").keySet()),"native missing declared item display");
  var out=new TreeMap<String,Object>();out.put("elements",elements.size());out.put("faces",faces);out.put("rotatedElements",rotated);out.put("nativePoseMatricesColumnMajor",matrices);out.put("nativeGripAnchorsModelUnits",grips);out.put("nativeClientWindow",false);out.put("gpuRender",false);
  Files.writeString(Path.of(a[1]),new GsonBuilder().setPrettyPrinting().create().toJson(out)+"\n");
  System.out.println("PASS actual official client model: "+elements.size()+" cuboids, "+faces+" exact UV faces, "+matrices.size()+" stock display matrices");
 }
}
