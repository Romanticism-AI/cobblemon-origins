import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import java.io.DataInput;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;

/** Exact Mojang 1.21.1 RegionFile and block-state codec, changed packets only.
 * Does not launch Minecraft, load a mod, bootstrap an actual world or install. */
public class VanillaCaptureNurseryGroundworksAudit{
 static Class<?> regionType,chunkPos,storageType,keyType,compound;
 static Object storage,ops;static java.lang.reflect.Method input,hasChunk,read,tagInt,tagList,tagCompound,getBlock,isAir;
 static Codec<Object> codec;
 @SuppressWarnings("unchecked")
 static void initialize()throws Exception{
  Class.forName("ab").getMethod("a").invoke(null);Class.forName("akt").getMethod("a").invoke(null);
  regionType=Class.forName("dwp");chunkPos=Class.forName("dcd");storageType=Class.forName("dws");keyType=Class.forName("akq");
  Object overworld=Class.forName("dcw").getField("h").get(null);storage=storageType.getConstructor(String.class,keyType,String.class).newInstance("offline-copy",overworld,"chunk");
  input=regionType.getMethod("a",chunkPos);hasChunk=regionType.getMethod("e",chunkPos);read=Class.forName("uo").getMethod("a",DataInput.class);
  compound=Class.forName("ub");tagInt=compound.getMethod("h",String.class);tagCompound=compound.getMethod("p",String.class);tagList=compound.getMethod("c",String.class,int.class);
  var section=Class.forName("dwi").getDeclaredField("h");section.setAccessible(true);codec=(Codec<Object>)section.get(null);ops=Class.forName("up").getField("a").get(null);
  getBlock=Class.forName("dvq").getMethod("a",int.class,int.class,int.class);isAir=Class.forName("dtc").getMethod("i");
 }
 static Map<String,String> chunk(Path region,int x,int z)throws Exception{
  try(var file=(AutoCloseable)regionType.getConstructor(storageType,Path.class,Path.class,boolean.class).newInstance(storage,region,region.getParent(),false)){
   Object pos=chunkPos.getConstructor(int.class,int.class).newInstance(x,z);
   if(!(boolean)hasChunk.invoke(file,pos))throw new IllegalStateException("missing changed packet "+x+","+z);
   try(var stream=(java.io.DataInputStream)input.invoke(file,pos)){
    Object chunk=read.invoke(null,stream);
    if((int)tagInt.invoke(chunk,"xPos")!=x||(int)tagInt.invoke(chunk,"zPos")!=z||(int)tagInt.invoke(chunk,"DataVersion")!=3955)throw new IllegalStateException("native chunk identity");
    var states=new TreeMap<String,String>();var sections=new HashSet<Integer>();
    for(Object section:(List<?>)tagList.invoke(chunk,"sections",10)){
     int sy=(int)tagInt.invoke(section,"Y");if(!sections.add(sy))throw new IllegalStateException("duplicate section");
     @SuppressWarnings("unchecked") Object box=codec.parse((DynamicOps<Object>)ops,tagCompound.invoke(section,"block_states")).getOrThrow();
     for(int by=0;by<16;by++)for(int bz=0;bz<16;bz++)for(int bx=0;bx<16;bx++){
      Object state=getBlock.invoke(box,bx,by,bz);
      if(!(boolean)isAir.invoke(state)){
       String desc=state.toString();if(desc.contains("waterlogged=true")||desc.startsWith("Block{minecraft:water}")||desc.startsWith("Block{minecraft:lava}"))throw new IllegalStateException("unexpected water at nursery changed packet");
       String xyz=(x*16+bx)+","+(sy*16+by)+","+(z*16+bz);
       if(states.put(xyz,desc)!=null)throw new IllegalStateException("duplicate decoded voxel");
      }
     }
    }return states;
   }
  }
 }
 static String state(String id){
  return "Block{"+id+"}"+(id.equals("minecraft:podzol")?"[snowy=false]":"");
 }
 static String key(int x,int y,int z){return x+","+y+","+z;}
 public static void main(String[] args)throws Exception{
  initialize();Path folder=Path.of(args[0]);
  var proof=JsonParser.parseString(Files.readString(folder.resolve("proof.json"))).getAsJsonObject();
  var expected=new TreeMap<String,List<String>>();
  for(var v:proof.getAsJsonArray("details"))for(var e:v.getAsJsonObject().getAsJsonArray("changes")){
   var c=e.getAsJsonObject();var p=c.getAsJsonArray("at");String k=key(p.get(0).getAsInt(),p.get(1).getAsInt(),p.get(2).getAsInt());
   if(expected.put(k,List.of(state(c.get("before").getAsString()),state(c.get("after").getAsString())))!=null)throw new IllegalStateException("duplicate expected change");
  }
  int exact=0,packets=0;var actual=new TreeMap<String,List<String>>();var seen=new HashSet<String>();
  for(var v:proof.getAsJsonArray("touched")){
   var e=v.getAsJsonObject();String r=e.get("region").getAsString();var sub=e.getAsJsonArray("chunk");int x=sub.get(0).getAsInt(),z=sub.get(1).getAsInt();
   if(!seen.add(x+","+z))throw new IllegalStateException("duplicate native changed packet");
   var before=chunk(folder.resolve("old").resolve(r),x,z);var after=chunk(folder.resolve("new").resolve(r),x,z);
   if(!after.keySet().containsAll(before.keySet()))throw new IllegalStateException("old occupied block disappeared");
   for(var entry:after.entrySet()){
    String old=before.getOrDefault(entry.getKey(),"Block{minecraft:air}");
    if(old.equals(entry.getValue()))exact++;else actual.put(entry.getKey(),List.of(old,entry.getValue()));
   }packets++;
  }
  if(packets!=15||exact!=21534||actual.size()!=61||!expected.equals(actual))throw new IllegalStateException("native nursery changed packet evidence differs");
  System.out.println("PASS official Mojang 1.21.1 codec: 15 changed packets, 21534 exact old occupied states, 61 exact native changes (26 add/35 soil); no mod palette or server started");
 }
}
