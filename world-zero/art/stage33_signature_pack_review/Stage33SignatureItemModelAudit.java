package origins.qa;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.zip.ZipFile;
import java.util.stream.Stream;
import java.security.MessageDigest;
import javax.imageio.ImageIO;
/** Official 1.21.1 native JSON model parser (no equip/wear/graphical client proof). */
public final class Stage33SignatureItemModelAudit {
 static final String ROOT="assets/origins_signature_design/",NS="origins_signature_design:",STOCK="assets/minecraft/models/item/heart_of_the_sea.json",BASE=NS+"item/vanilla_fallback";
 private static void need(boolean ok,String why){if(!ok)throw new IllegalStateException(why);}
 private static byte[] bytes(ZipFile p,String n)throws Exception{
  var e=p.getEntry(n);need(e!=null,"missing "+n);try(var in=p.getInputStream(e)){return in.readAllBytes();}
 }
 private static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 private static String text(ZipFile p,String n)throws Exception{return new String(bytes(p,n),StandardCharsets.UTF_8);}
 private static String str(JsonObject p,String key){return p.get(key).getAsString();}
 private static String resolve(Object nativeModel,Class<?> type,String key)throws Exception{
  var x=type.getMethod("c",String.class).invoke(nativeModel,key);
  need(x.getClass().getMethod("a").invoke(x).toString().equals("minecraft:textures/atlas/blocks.png"),"native atlas mismatch");
  return x.getClass().getMethod("b").invoke(x).toString();
 }
 private static void icon(ZipFile z,String path,int n,String expected)throws Exception{
  try(var in=z.getInputStream(z.getEntry(path))){
   var im=ImageIO.read(in);need(im!=null&&im.getWidth()==n&&im.getHeight()==n&&im.getColorModel().hasAlpha(),"native inventory size");
   byte[] rgba=new byte[n*n*4];int pos=0;
   for(int y=0;y<n;y++)for(int x=0;x<n;x++){
    int q=im.getRGB(x,y),a=q>>>24;need(a==0||a==255,"native pixel alpha");
    if(x==0||x==n-1||y==0||y==n-1)need(a==0,"native inventory border");
    rgba[pos++]=(byte)(q>>>16);rgba[pos++]=(byte)(q>>>8);rgba[pos++]=(byte)q;rgba[pos++]=(byte)a;
   }
   need(sha(rgba).equals(expected),"native inventory RGBA");
  }
 }
 public static void main(String[] args)throws Exception{
  var type=Class.forName("ggb");var parse=type.getMethod("a",String.class);var elems=type.getMethod("a");var ovs=type.getMethod("e");
  try(var pack=new ZipFile(args[0]);var stock=new ZipFile(args[1])){
   JsonObject doc=JsonParser.parseString(text(pack,"origins-stage33-signature-review.json")).getAsJsonObject();
   var items=doc.getAsJsonArray("items");need(items.size()==106,"exact named roster");
   int models=0,flat=0,cubes=0,held=0,unallocated=0,refs=0;Map<Integer,String> expect=new TreeMap<>();Set<String> files=new HashSet<>();
   for(var row:items){
    JsonObject r=row.getAsJsonObject();String mode=str(r,"mode");String label=str(r,"label");
    if(mode.equals("unallocated")){need(r.get("modelReservation").isJsonNull(),"slot unallocated must lack model");unallocated++;continue;}
    if(mode.equals("hold")){
     held++;if(r.has("unboundReference")){String f=str(r,"unboundReference");need(files.add(f),"unique held reference");icon(pack,f,r.get("size").getAsInt(),str(r,"rawRGBA"));refs++;}continue;
    }
    int code=r.get("modelReservation").getAsInt();String ref=str(r,"prospectiveModel");need(expect.put(code,ref)==null&&expect.put(code+1,BASE)==null,"exact distinct reserved codes");
    String suffix=ref.substring(NS.length()),path=ROOT+"models/"+suffix+".json";need(files.add(path),"unique exact model path");
    byte[] b=bytes(pack,path);need(sha(b).equals(str(r,"candidateModelSHA256")),"exact selected model file");
    Object obj=parse.invoke(null,new String(b,StandardCharsets.UTF_8));need(((List<?>)ovs.invoke(obj)).isEmpty(),"no embedded dispatch");
    int c=((List<?>)elems.invoke(obj)).size();need(c==r.get("cuboids").getAsInt(),"exact native cuboids");cubes+=c;
    String tex=str(r,"referenceTexture");String iconfile=ROOT+"textures/"+suffix+(mode.equals("model")?"_inventory.png":".png");
    need(files.add(iconfile),"unique inventory file");need(sha(bytes(pack,iconfile)).equals(str(r,"inventoryPNG")),"native inventory PNG bytes");icon(pack,iconfile,r.get("size").getAsInt(),str(r,"inventoryRGBA"));
    if(mode.equals("model")){
     models++;var keys=r.getAsJsonArray("originalTextureKeys");for(var k:keys)need(resolve(obj,type,k.getAsString()).equals(tex),"native geometry atlas ref");
     String p=ROOT+"textures/"+suffix+"_atlas.png";need(files.add(p)&&sha(bytes(pack,p)).equals(str(r,"atlasPNG")),"atlas exact bytes");
     try(var in=pack.getInputStream(pack.getEntry(p))){var im=ImageIO.read(in);var size=r.getAsJsonArray("atlasSize");need(im!=null&&im.getWidth()==size.get(0).getAsInt()&&im.getHeight()==size.get(1).getAsInt(),"atlas actual size");}
    }else{
     flat++;need(mode.equals("flat")&&c==0&&resolve(obj,type,"layer0").equals(tex),"native flat texture ref");
    }
   }
   need(models==42&&flat==55&&cubes==1075&&held==5&&unallocated==4&&refs==4,"selected source counts");
   Object carrier=parse.invoke(null,text(pack,STOCK));Object fallback=parse.invoke(null,text(pack,ROOT+"models/item/vanilla_fallback.json"));Object vanilla=parse.invoke(null,text(stock,STOCK));
   for(Object obj:List.of(carrier,fallback,vanilla))need(resolve(obj,type,"layer0").equals("minecraft:item/heart_of_the_sea"),"exact unchanged stock fallback");
   need(((List<?>)ovs.invoke(fallback)).isEmpty(),"fallback no override");
   var all=(List<?>)ovs.invoke(carrier);need(all.size()==194,"exact selector count");Map<Integer,String> actual=new LinkedHashMap<>();
   for(Object o:all){
    String dest=o.getClass().getMethod("a").invoke(o).toString();
    try(Stream<?> pred=(Stream<?>)o.getClass().getMethod("b").invoke(o)){
     var a=pred.toList();need(a.size()==1,"exact custom model predicate");Object p=a.getFirst();
     need(p.getClass().getMethod("a").invoke(p).toString().equals("minecraft:custom_model_data"),"correct native predicate type");
     float f=(Float)p.getClass().getMethod("b").invoke(p);int n=(int)f;need(f==n&&actual.put(n,dest)==null,"exact native threshold uniqueness");
    }
   }
   need(actual.equals(expect)&&new ArrayList<>(actual.keySet()).equals(new ArrayList<>(expect.keySet())),"exact native threshold ordering/ref");
   need(pack.stream().filter(x->x.getName().endsWith(".png")).count()==143&&pack.stream().filter(x->x.getName().contains("/models/")&&x.getName().endsWith(".json")).count()==99,"exact pack footprint");
   System.out.println("Official Java 1.21.1 parser: 99 models (42 item-display, 55 flat, carrier/fallback), 1075 cuboids, 194 decoded thresholds/paths, 143 PNGs (97 inventory +42 atlas +4 unbound references), 5 visual holds and 4 unresolved names not selected.");
  }
 }
}
