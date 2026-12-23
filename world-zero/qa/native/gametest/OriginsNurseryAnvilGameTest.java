package origins.gametest;
import com.google.gson.*;
import com.cobblemon.mod.common.api.apricorn.Apricorn;
import com.cobblemon.mod.common.api.tags.CobblemonBlockTags;
import com.cobblemon.mod.common.block.ApricornBlock;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Isolated actual loaded Cobblemon native NBT/BlockState codec and heightmap
 * predicate check over exact changed Anvil packets, not a production world
 * mount or client/extraction/guard test. Test jar must contain pinned raw packets. */
public final class OriginsNurseryAnvilGameTest implements FabricGameTest{
 private static final String BASE="60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba",REVIEW="2b9f28d75b9f5b12239fdb70187d3f72d6dc65a6804a76fcfdfea1d5a16d385b",ROOT="/origins-nursery-review/";
 private static final Set<String> HEIGHT=Set.of("MOTION_BLOCKING","MOTION_BLOCKING_NO_LEAVES","OCEAN_FLOOR","WORLD_SURFACE");
 private static final int MIN=-64,SECTIONS=24;
 private static byte[] resource(String n)throws IOException{
  if(!n.matches("[A-Za-z0-9_.-]+"))throw new IOException("bad exact review resource");
  try(var s=OriginsNurseryAnvilGameTest.class.getResourceAsStream(ROOT+n)){if(s==null)throw new IOException("missing exact review resource "+n);var b=s.readNBytes(512001);if(b.length<1||b.length>512000)throw new IOException("bounded exact raw NBT expected");return b;}
 }
 private static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 private static class_2487 nbt(byte[] b)throws IOException{try(var s=new DataInputStream(new ByteArrayInputStream(b))){var v=class_2507.method_10627(s);if(s.read()!=-1)throw new IOException("trailing raw native chunk data");return v;}}
 private static class_2487 expected(JsonObject v){var n=new class_2487();n.method_10582("Name",v.get("Name").getAsString());if(v.has("Properties")){var p=new class_2487();for(var e:v.getAsJsonObject("Properties").entrySet())p.method_10582(e.getKey(),e.getValue().getAsString());n.method_10566("Properties",p);}return n;}
 private static class_2680 state(class_4516 c,class_2487 n){
  var ops=c.method_35943().method_30349().method_57093(class_2509.field_11560);
  var s=class_2680.field_24734.parse(ops,n).getOrThrow();var id=class_7923.field_41175.method_10221(s.method_26204()).toString();c.method_46226(id.equals(n.method_10558("Name")),"Actual native registry substituted a raw block: "+n);
  if(id.startsWith("cobblemon:"))c.method_46226(n.equals(class_2680.field_24734.encodeStart(ops,s).getOrThrow()),"Native Cobblemon BlockState codec round-trip differs: "+n);
  return s;
 }
 private static int word(long[] words,int bits,int i){int n=64/bits;return (int)((words[i/n]>>>(i%n*bits))&((1L<<bits)-1));}
 private static class_2680[] decode(class_4516 c,class_2487 n,int cx,int cz){
  c.method_46226(n.method_10550("DataVersion")==3955&&n.method_10550("xPos")==cx&&n.method_10550("zPos")==cz&&n.method_10550("yPos")==-4&&n.method_10558("Status").equals("minecraft:full"),"Raw native chunk identity/version differs");
  var air=class_2246.field_10124.method_9564();var out=new class_2680[SECTIONS*4096];Arrays.fill(out,air);var seen=new HashSet<Integer>();var sections=n.method_10554("sections",10);
  for(int j=0;j<sections.size();j++){var sec=sections.method_10602(j);int y=sec.method_10571("Y");c.method_46226(-4<=y&&y<=19&&seen.add(y),"Duplicate/foreign actual section");
   var bs=sec.method_10562("block_states");var raw=bs.method_10554("palette",10);c.method_46226(raw.size()>0&&raw.size()<=4096,"Native raw section palette bound");var palette=new class_2680[raw.size()];
   for(int k=0;k<palette.length;k++)palette[k]=state(c,raw.method_10602(k));int bits=Math.max(4,32-Integer.numberOfLeadingZeros(palette.length-1));var words=bs.method_10565("data");int base=(y+4)*4096;
   c.method_46226(palette.length==1?words.length==0:words.length==(4096+(64/bits)-1)/(64/bits),"Native raw padded palette array count");
   for(int i=0;i<4096;i++){int index=palette.length==1?0:word(words,bits,i);c.method_46226(index<palette.length,"Native raw palette index out of range");out[base+i]=palette[index];}
  }
  return out;
 }
 private static Map<String,java.util.function.Predicate<class_2680>> predicates(){var p=new HashMap<String,java.util.function.Predicate<class_2680>>();for(var t:class_2902.class_2903.values())if(HEIGHT.contains(t.method_12605()))p.put(t.method_12605(),t.method_16402());return p;}
 private static int index(int x,int y,int z){return (y-MIN)*256+(z&15)*16+(x&15);}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=120)
 public void actualCandidateNativeRawPaletteAndHeights(class_4516 c){
  try{
   var m=JsonParser.parseString(new String(resource("manifest.json"),StandardCharsets.US_ASCII)).getAsJsonObject();
   c.method_46226(m.get("schema").getAsString().equals("origins/capture-nursery-native-anvil-gametest-input/1")&&m.get("base").getAsString().equals(BASE)&&m.get("review").getAsString().equals(REVIEW)&&m.get("modifiedStates").getAsInt()==61&&m.get("preservedDryRouteEdges").getAsInt()==720&&!m.get("activation").getAsBoolean()&&!m.get("guardInstalled").getAsBoolean(),"Wrong exact prospective archive basis");
   var heightPred=predicates();c.method_46226(heightPred.keySet().equals(HEIGHT),"Native heightmap predicate names unavailable "+heightPred.keySet());
   var modPred=m.getAsJsonObject("nativeHeightmapPredicateCandidate");var total=new TreeMap<String,Integer>();int changes=0,oldOccupied=0,heightCols=0;var chunks=new HashSet<String>();var air=class_2246.field_10124.method_9564();
   for(var e:m.getAsJsonArray("chunks")){var row=e.getAsJsonObject();int cx=row.get("cx").getAsInt(),cz=row.get("cz").getAsInt();c.method_46226(chunks.add(cx+","+cz),"Repeated candidate chunk");
    byte[] oldRaw=resource(row.get("old").getAsString()),newRaw=resource(row.get("new").getAsString());
    c.method_46226(sha(oldRaw).equals(row.get("baseChunkSha256").getAsString())&&sha(newRaw).equals(row.get("candidateChunkSha256").getAsString()),"Exact candidate raw packet hash mismatch");
    var oldNbt=nbt(oldRaw);var newNbt=nbt(newRaw);var old=decode(c,oldNbt,cx,cz);var next=decode(c,newNbt,cx,cz);var edits=new HashMap<Integer,class_2680>();var cols=new HashSet<Integer>();
    for(var v:row.getAsJsonArray("states")){var q=v.getAsJsonObject();var a=q.getAsJsonArray("at");int x=a.get(0).getAsInt(),y=a.get(1).getAsInt(),z=a.get(2).getAsInt();
     c.method_46226(x>>4==cx&&z>>4==cz&&y>=MIN&&y<320,"Foreign mod overlay cell");int i=index(x,y,z);var raw=expected(q.getAsJsonObject("state"));var s=state(c,raw);String id=raw.method_10558("Name");
     c.method_46226(edits.put(i,s)==null&&old[i]==air&&next[i]==s,"Exact raw AIR→Cobblemon review cell mismatch");cols.add((x&15)+(z&15)*16);
     if(id.equals("cobblemon:red_apricorn"))c.method_46226(s.method_26204() instanceof ApricornBlock b&&b.getApricorn()==Apricorn.RED&&s.method_11654(ApricornBlock.Companion.getAGE())==3,"Not actual mature stock fruit");
     if(id.equals("cobblemon:apricorn_leaves"))c.method_46226(s.method_26164(CobblemonBlockTags.APRICORN_LEAVES),"Not actual stock support leaves");
     var actual=new TreeSet<String>();heightPred.forEach((k,p)->{if(p.test(s))actual.add(k);});var want=new TreeSet<String>();for(var t:modPred.getAsJsonArray(id))want.add(t.getAsString());
     c.method_46226(actual.equals(want),"Actual native height predicate changed for "+id+" actual="+actual+" expected="+want);
     total.merge(id,1,Integer::sum);
    }
    int occupied=0;
    for(int i=0;i<old.length;i++){if(old[i]!=air)occupied++;if(!edits.containsKey(i))c.method_46226(old[i]==next[i],"Previously existing raw/native cell changed at local index "+i);}
    c.method_46226(occupied==row.get("oldOccupiedExact").getAsInt(),"Actual previous occupied state count differs");oldOccupied+=occupied;changes+=edits.size();heightCols+=cols.size();
    var oh=oldNbt.method_10562("Heightmaps");var nh=newNbt.method_10562("Heightmaps");c.method_46226(oh.method_10541().equals(HEIGHT)&&nh.method_10541().equals(HEIGHT),"Wrong raw native heightmap roster");
    for(String name:HEIGHT){var before=oh.method_10565(name);var after=nh.method_10565(name);var predicate=heightPred.get(name);for(int col=0;col<256;col++){
      if(!cols.contains(col)){c.method_46226(word(before,9,col)==word(after,9,col),"Unrelated height column changed");continue;}
      int actual=0;for(int y=319;y>=MIN;y--)if(predicate.test(next[(y-MIN)*256+col])){actual=y-MIN+1;break;}
      c.method_46226(actual==word(after,9,col),"Actual loaded native height predicate differs at "+cx+","+cz+" col="+col+" map="+name+" actual="+actual+" expected="+word(after,9,col));
    }}
   }
   c.method_46226(changes==61&&total.equals(Map.of("cobblemon:red_apricorn",12,"cobblemon:apricorn_log",12,"cobblemon:apricorn_leaves",37)),"Actual native Anvil mod-state census differs");
   System.out.println("ORIGINS_NURSERY_ANVIL_NATIVE PASS chunks="+chunks.size()+" priorOccupied="+oldOccupied+" modStates="+changes+" changedHeightColumns="+heightCols+" candidate="+m.get("candidateArchive").getAsString());
   c.method_36036();
  }catch(Exception ex){throw new IllegalStateException("Actual nursery Anvil candidate codec review failed",ex);}
 }
}
