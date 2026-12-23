package origins.fishing;
import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import java.io.DataInput;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.*;

/** Actual Mojang 1.21.1 RegionFile and block-state codec. Only an offline
 * copied region is read, never native gameplay. First argument exact raw
 * corrected r.-3.-1.mca, second JSON exported independently by Book.
 */
public final class CorrectedFishingRawGeometryAudit{
 @SuppressWarnings("unchecked")
 public static void main(String[] args)throws Exception{
  var path=Path.of(args[0]);var book=JsonParser.parseString(Files.readString(Path.of(args[1]))).getAsJsonObject();
  String region=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(path)));
  if(!region.equals("e8632435b864cd72e44f822f8dcdd37ca275346fb0d8bcefa164002bb0e43fb1")||!region.equals(book.get("region").getAsString())||!book.get("source").getAsString().equals("d4ea8f5e7a7a29fe83082c081128861c05a25300dd643fb6bc82984abd1d9c58"))throw new AssertionError("wrong corrected wet source");
  Class.forName("ab").getMethod("a").invoke(null);Class.forName("akt").getMethod("a").invoke(null);
  var regionType=Class.forName("dwp");var chunkPos=Class.forName("dcd");var storageType=Class.forName("dws");var keyType=Class.forName("akq");Object overworld=Class.forName("dcw").getField("h").get(null);
  Object storage=storageType.getConstructor(String.class,keyType,String.class).newInstance("corrected-offline-copy",overworld,"chunk");
  var pos=chunkPos.getConstructor(int.class,int.class).newInstance(-81,-28);var stream=regionType.getMethod("a",chunkPos);var read=Class.forName("uo").getMethod("a",DataInput.class);var compound=Class.forName("ub");var tagInt=compound.getMethod("h",String.class);var tagCompound=compound.getMethod("p",String.class);var tagList=compound.getMethod("c",String.class,int.class);
  var field=Class.forName("dwi").getDeclaredField("h");field.setAccessible(true);var codec=(Codec<Object>)field.get(null);var ops=(DynamicOps<Object>)Class.forName("up").getField("a").get(null);var getBlock=Class.forName("dvq").getMethod("a",int.class,int.class,int.class);var sections=new HashMap<Integer,Object>();
  try(var file=(AutoCloseable)regionType.getConstructor(storageType,Path.class,Path.class,boolean.class).newInstance(storage,path,path.getParent(),false);var input=(java.io.DataInputStream)stream.invoke(file,pos)){
   Object chunk=read.invoke(null,input);if((int)tagInt.invoke(chunk,"DataVersion")!=3955||(int)tagInt.invoke(chunk,"xPos")!=-81||(int)tagInt.invoke(chunk,"zPos")!=-28)throw new AssertionError("wrong exact raw native chunk");
   for(Object section:(List<?>)tagList.invoke(chunk,"sections",10)){int y=(int)tagInt.invoke(section,"Y");Object box=codec.parse(ops,tagCompound.invoke(section,"block_states")).getOrThrow();if(sections.put(y,box)!=null)throw new AssertionError("duplicate native section");}
   var guards=book.getAsJsonArray("guards");if(guards.size()!=49)throw new AssertionError("wrong 49 guard roster");var seen=new HashSet<String>();int water=0,fern=0,moss=0;
   for(var entry:guards){var a=entry.getAsJsonArray();var xyz=a.get(0).getAsJsonArray();int x=xyz.get(0).getAsInt(),y=xyz.get(1).getAsInt(),z=xyz.get(2).getAsInt();String material=a.get(1).getAsString();var props=a.get(2).getAsJsonObject();String expected="Block{"+material+"}";
    if(Math.floorDiv(x,16)!=-81||Math.floorDiv(z,16)!=-28||!seen.add(x+","+y+","+z))throw new AssertionError("foreign raw native guard");
    if(material.equals("minecraft:water")){if(props.size()!=1||!props.get("level").getAsString().equals("0"))throw new AssertionError("foreign format");expected+="[level=0]";water++;}else if(props.size()!=0)throw new AssertionError("unexpected native properties");
    Object box=sections.get(Math.floorDiv(y,16));String actual=box==null?"Block{minecraft:air}":getBlock.invoke(box,Math.floorMod(x,16),Math.floorMod(y,16),Math.floorMod(z,16)).toString();if(!actual.equals(expected))throw new AssertionError("actual native guard "+x+","+y+","+z+" "+actual+" != "+expected);
    if(material.equals("minecraft:fern"))fern++;if(material.equals("minecraft:moss_block"))moss++;
   }
   if(water!=5||fern!=2||moss!=2)throw new AssertionError("corrected shoreline identity");
  }
  System.out.println("PASS Mojang 1.21.1 native RegionFile/block state codec: 49 exact corrected water/bank/shore guards, five source-water cells, two ferns and two moss blocks, no gameplay mounted.");
 }
}
