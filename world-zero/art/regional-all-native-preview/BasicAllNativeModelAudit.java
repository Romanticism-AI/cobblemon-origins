import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.ZipFile;
import java.util.stream.Stream;
import javax.imageio.ImageIO;
/** Actual official 1.21.1 model parser, not a client rendering claim. */
public final class BasicAllNativeModelAudit {
 record Override(String model,Map<String,Float> predicates){}
 static void need(boolean ok,String reason){if(!ok)throw new IllegalStateException(reason);}
 static byte[] bytes(ZipFile z,String p)throws Exception{var e=z.getEntry(p);need(e!=null,"missing "+p);try(var in=z.getInputStream(e)){return in.readAllBytes();}}
 static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static String text(ZipFile z,String p)throws Exception{return new String(bytes(z,p),StandardCharsets.UTF_8);}
 static String str(JsonObject r,String k){return r.get(k).getAsString();}
 static List<Override> overrides(Object ob,Class<?> type)throws Exception{
  var result=new ArrayList<Override>();
  for(Object o:(List<?>)type.getMethod("e").invoke(ob)){
   String target=o.getClass().getMethod("a").invoke(o).toString();
   Map<String,Float> pred=new TreeMap<>();
   try(Stream<?> s=(Stream<?>)o.getClass().getMethod("b").invoke(o)){
    for(Object p:s.toList()){
     String k=p.getClass().getMethod("a").invoke(p).toString();
     float v=(Float)p.getClass().getMethod("b").invoke(p);
     need(Float.isFinite(v)&&pred.put(k,v)==null,"native predicate");
    }
   }result.add(new Override(target,Map.copyOf(pred)));
  }return result;
 }
 static String select(List<Override> o,Map<String,Float> input,String defaultValue){
  String v=defaultValue;
  for(Override row:o)if(row.predicates().entrySet().stream().allMatch(e->input.getOrDefault(e.getKey(),0f)>=e.getValue()))v=row.model();
  return v;
 }
 static String resolve(Object ob,Class<?> type,String key)throws Exception{
  Object p=type.getMethod("c",String.class).invoke(ob,key);
  need(p.getClass().getMethod("a").invoke(p).toString().equals("minecraft:textures/atlas/blocks.png"),"native atlas");
  return p.getClass().getMethod("b").invoke(p).toString();
 }
 public static void main(String[] args)throws Exception{
  var type=Class.forName("ggb");var parse=type.getMethod("a",String.class);var elems=type.getMethod("a");
  try(var pack=new ZipFile(args[0]);var stock=new ZipFile(args[1])){
   var doc=JsonParser.parseString(text(pack,"origins-basic-all-preview.json")).getAsJsonObject();
   var rows=doc.getAsJsonArray("items");need(rows.size()==126,"exact tier roster");
   Map<String,List<JsonObject>> byCarrier=new TreeMap<>();Set<Integer> occupied=new HashSet<>();int cubes=0,models=0,flat=0,tests=0;
   for(var j:rows){var r=j.getAsJsonObject();int code=r.get("code").getAsInt();
    need(occupied.add(code)&&occupied.add(code+1)&&r.get("fallback").getAsInt()==code+1,"exact pair codes");
    String path=str(r,"modelFile"),tex=str(r,"textureFile");need(sha(bytes(pack,path)).equals(str(r,"modelSHA256"))&&sha(bytes(pack,tex)).equals(str(r,"textureSHA256")),"exact file hashes");
    var ob=parse.invoke(null,text(pack,path));int n=((List<?>)elems.invoke(ob)).size();need(n==r.get("cuboids").getAsInt()&&overrides(ob,type).isEmpty(),"native model shape");
    var model=JsonParser.parseString(text(pack,path)).getAsJsonObject();
    if(!r.get("blockingPose").isJsonNull()){var block=r.getAsJsonObject("blockingPose");String file=str(block,"file");need(sha(bytes(pack,file)).equals(str(block,"sha256")),"exact shield raised file");var b=parse.invoke(null,text(pack,file));need(((List<?>)elems.invoke(b)).size()==n&&overrides(b,type).isEmpty(),"exact native shield raised cuboids");var raised=JsonParser.parseString(text(pack,file)).getAsJsonObject();need(model.get("elements").equals(raised.get("elements"))&&model.get("textures").equals(raised.get("textures"))&&!model.get("display").equals(raised.get("display")),"shield geometry preserved, different pose");}String texRef=tex.substring(7,tex.indexOf("/textures/"))+":"+tex.substring(tex.indexOf("/textures/")+10,tex.length()-4);
    for(String k:model.getAsJsonObject("textures").keySet())need(resolve(ob,type,k).equals(texRef),"actual resolved texture");
    var image=ImageIO.read(pack.getInputStream(pack.getEntry(tex)));need(image!=null&&(n>0||image.getColorModel().hasAlpha()),"texture native alpha");
    String reference=str(r,"referenceIconFile");byte[] original=bytes(pack,reference);need(sha(original).equals(str(r,"sourceOriginalInventoryPNG")),"original inventory reference PNG");
    var ref=ImageIO.read(pack.getInputStream(pack.getEntry(reference)));need(ref!=null&&ref.getWidth()==16&&ref.getHeight()==16&&ref.getColorModel().hasAlpha(),"original icon shape");
    byte[] actualPixels=new byte[1024];int pix=0;
    for(int y=0;y<16;y++)for(int x=0;x<16;x++){int q=ref.getRGB(x,y),a=q>>>24;need((a==0||a==255)&&(!(x==0||x==15||y==0||y==15)||a==0),"exact original pixels");actualPixels[pix++]=(byte)(q>>>16);actualPixels[pix++]=(byte)(q>>>8);actualPixels[pix++]=(byte)q;actualPixels[pix++]=(byte)a;}
    need(sha(actualPixels).equals(str(r,"sourceOriginalInventoryRGBA")),"exact original art RGBA");

    if(n==0){need(image.getWidth()==16&&image.getHeight()==16&&str(r,"mode").equals("flat"),"flat native size");
     byte[] rgba=new byte[1024];int p=0;for(int y=0;y<16;y++)for(int x=0;x<16;x++){int q=image.getRGB(x,y),a=q>>>24;need((a==0||a==255)&&(!(x==0||x==15||y==0||y==15)||a==0),"pixel alpha/edge");rgba[p++]=(byte)(q>>>16);rgba[p++]=(byte)(q>>>8);rgba[p++]=(byte)q;rgba[p++]=(byte)a;}
     need(sha(rgba).equals(str(r,"sourceOriginalInventoryRGBA")),"exact pixel source");flat++;
    }else{need(str(r,"mode").equals("model"),"3D model");models++;cubes+=n;}
    byCarrier.computeIfAbsent(str(r,"carrier").substring(10),k->new ArrayList<>()).add(r);
   }
   need(models==54&&flat==72&&cubes==891&&byCarrier.size()==6,"roster counts");
   for(var e:byCarrier.entrySet()){
    String c=e.getKey(),path="assets/minecraft/models/item/"+c+".json";var receipt=doc.getAsJsonObject("carrierReceipts").getAsJsonObject(c);
    need(sha(bytes(stock,path)).equals(str(receipt,"stockSHA256"))&&sha(bytes(pack,str(receipt,"fallbackFile"))).equals(str(receipt,"fallbackSHA256")),"stock/fallback hashes");
    var vanilla=parse.invoke(null,text(stock,path));var candidate=parse.invoke(null,text(pack,path));var fallback=parse.invoke(null,text(pack,str(receipt,"fallbackFile")));
    var stockOverrides=overrides(vanilla,type);var all=overrides(candidate,type);
    need(overrides(fallback,type).isEmpty()&&all.size()==receipt.get("overrideCount").getAsInt()&&all.subList(0,stockOverrides.size()).equals(stockOverrides),"native original predicates retained");
    var fallbackJson=JsonParser.parseString(text(pack,str(receipt,"fallbackFile"))).getAsJsonObject();
    var originalJson=JsonParser.parseString(text(stock,path)).getAsJsonObject();originalJson.remove("overrides");need(originalJson.equals(fallbackJson),"exact fallback original values");
    var properties=new ArrayList<Map<String,Float>>();properties.add(Map.of());
    for(var old:stockOverrides)properties.add(old.predicates());
    for(var property:properties){
     String defaultModel="origins_basic_all_review:item/fallback/"+c;
     String expect=select(stockOverrides,property,defaultModel);
     for(var r:e.getValue()){int code=r.get("code").getAsInt();var input=new HashMap<>(property);
      input.put("minecraft:custom_model_data",(float)code);String dest=str(r,"model");if(!r.get("blockingPose").isJsonNull()&&input.getOrDefault("minecraft:blocking",0f)>=1f)dest=str(r.getAsJsonObject("blockingPose"),"model");need(select(all,input,defaultModel).equals(dest),"exact native selected candidate");
      input.put("minecraft:custom_model_data",(float)(code+1));need(select(all,input,defaultModel).equals(expect),"exact native guarded fallback");tests+=2;
     }
    }
   }
   System.out.println("official native model parser: "+models+" 3D, "+flat+" flat, "+cubes+" cuboids, "+byCarrier.size()+" actual stock carriers, "+tests+" native threshold/fallback cases; no rendering or mount");
  }
 }
}
