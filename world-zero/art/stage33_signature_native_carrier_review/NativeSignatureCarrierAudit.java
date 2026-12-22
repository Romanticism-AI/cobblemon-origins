package origins.qa;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.ZipFile;
import java.util.stream.Stream;
import javax.imageio.ImageIO;
/** Actual stock 1.21.1 item model and predicate parser, no client rendering or resource mount. */
public final class NativeSignatureCarrierAudit {
 record Override(String model,Map<String,Float> predicates){}
 static void need(boolean ok,String reason){if(!ok)throw new IllegalStateException(reason);}
 static byte[] bytes(ZipFile z,String p)throws Exception{var e=z.getEntry(p);need(e!=null,"missing "+p);try(var in=z.getInputStream(e)){return in.readAllBytes();}}
 static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static String text(ZipFile z,String p)throws Exception{return new String(bytes(z,p),StandardCharsets.UTF_8);}
 static String str(JsonObject r,String k){return r.get(k).getAsString();}
 static List<Override> overrides(Object ob,Class<?> type)throws Exception{
  var result=new ArrayList<Override>();
  for(Object o:(List<?>)type.getMethod("e").invoke(ob)){
   String target=o.getClass().getMethod("a").invoke(o).toString();Map<String,Float> pred=new TreeMap<>();
   try(Stream<?> s=(Stream<?>)o.getClass().getMethod("b").invoke(o)){
    for(Object p:s.toList()){
     String k=p.getClass().getMethod("a").invoke(p).toString();float v=(Float)p.getClass().getMethod("b").invoke(p);need(Float.isFinite(v)&&pred.put(k,v)==null,"native predicate");
    }
   }result.add(new Override(target,Map.copyOf(pred)));
  }return result;
 }
 static String select(List<Override> rows,int code,int block,String def){
  String v=def;Map<String,Float> input=Map.of("minecraft:custom_model_data",(float)code,"minecraft:blocking",(float)block);
  for(Override row:rows)if(row.predicates().entrySet().stream().allMatch(e->input.getOrDefault(e.getKey(),0f)>=e.getValue()))v=row.model();return v;
 }
 static String resolve(Object ob,Class<?> type,String key)throws Exception{
  Object p=type.getMethod("c",String.class).invoke(ob,key);need(p.getClass().getMethod("a").invoke(p).toString().equals("minecraft:textures/atlas/blocks.png"),"native atlas");return p.getClass().getMethod("b").invoke(p).toString();
 }
 static String ref(String path){return path.substring(7,path.indexOf("/textures/"))+":"+path.substring(path.indexOf("/textures/")+10,path.length()-4);}
 static JsonObject json(ZipFile z,String p)throws Exception{return JsonParser.parseString(text(z,p)).getAsJsonObject();}
 static boolean has(JsonObject r,String k){return r.has(k)&&!r.get(k).isJsonNull();}
 static boolean fallback(String result,String carrier){return result.equals("origins_signature_design:item/fallback/"+carrier)||result.equals("origins_basic_all_review:item/fallback/"+carrier)||carrier.equals("shield")&&result.equals("minecraft:item/shield_blocking");}
 public static void main(String[] args)throws Exception{
  var type=Class.forName("ggb");var parse=type.getMethod("a",String.class);var elems=type.getMethod("a");
  try(var pack=new ZipFile(args[0]);var stock=new ZipFile(args[1])){
   var doc=json(pack,"origins-stage33-signature-native-review.json");var rows=doc.getAsJsonArray("items");need(rows.size()==106&&!doc.get("mounted").getAsBoolean(),"exact OFF signature roster");int basic=doc.get("baseBasicCount").getAsInt();need(basic==0||basic==126,"exact basic optional count");
   var allRows=new ArrayList<JsonObject>();var codes=new HashSet<Integer>();Map<String,List<Override>> dispatch=new TreeMap<>();int models=0,flat=0,cubes=0,untinted=0,raised=0,held=0,tests=0,basicModels=0;
   for(var j:rows){var r=j.getAsJsonObject();allRows.add(r);if(has(r,"code")){int code=r.get("code").getAsInt();need(codes.add(code)&&codes.add(code+1),"exact reservation pairs");}if(!r.get("selected").getAsBoolean()){held++;continue;}
    String path=str(r,"modelFile"),tex=str(r,"textureFile"),ic=str(r,"iconFile");need(sha(bytes(pack,path)).equals(str(r,"modelSHA256"))&&sha(bytes(pack,tex)).equals(str(r,"textureSHA256"))&&sha(bytes(pack,ic)).equals(str(r,"iconSHA256")),"exact model/texture/icon hashes");
    Object ob=parse.invoke(null,text(pack,path));int n=((List<?>)elems.invoke(ob)).size();need(n==r.get("cuboids").getAsInt()&&overrides(ob,type).isEmpty(),"selected native model shape");var model=json(pack,path);String ref=ref(tex);
    if(r.get("untintedLeatherIcon").getAsBoolean()){
     need(n==0&&resolve(ob,type,"layer1").equals(ref)&&resolve(ob,type,"particle").equals(ref),"actual tint-safe native layer1 and particle");String blank=resolve(ob,type,"layer0");String blankPath="assets/"+blank.replace(":","/textures/")+".png";var empty=ImageIO.read(pack.getInputStream(pack.getEntry(blankPath)));int size=r.get("iconSize").getAsInt();need(empty.getWidth()==size&&empty.getHeight()==size,"blank same native icon size");for(int y=0;y<size;y++)for(int x=0;x<size;x++)need((empty.getRGB(x,y)>>>24)==0,"blank alpha all zero");untinted++;
    }else for(String k:model.getAsJsonObject("textures").keySet())need(resolve(ob,type,k).equals(ref),"actual native texture reference");
    if(n>0){models++;cubes+=n;}else flat++;
    if(has(r,"blockingFile")){
     String file=str(r,"blockingFile");need(sha(bytes(pack,file)).equals(str(r,"blockingSHA256")),"raised exact file");var b=parse.invoke(null,text(pack,file));need(((List<?>)elems.invoke(b)).size()==n&&overrides(b,type).isEmpty(),"native raised cuboid parity");var br=json(pack,file);need(br.get("elements").equals(model.get("elements"))&&br.get("textures").equals(model.get("textures"))&&!br.get("display").equals(model.get("display")),"shield shape/atlas preserved, distinct pose");raised++;
    }
    var image=ImageIO.read(pack.getInputStream(pack.getEntry(ic)));int size=r.get("iconSize").getAsInt();need(image!=null&&image.getWidth()==size&&image.getHeight()==size&&(size==16||size==32)&&image.getColorModel().hasAlpha(),"original native bitmap size");byte[] rgba=new byte[size*size*4];int pos=0;
    for(int y=0;y<size;y++)for(int x=0;x<size;x++){int q=image.getRGB(x,y),a=q>>>24;need((a==0||a==255)&&(!(x==0||x==size-1||y==0||y==size-1)||a==0),"original alpha margin");rgba[pos++]=(byte)(q>>>16);rgba[pos++]=(byte)(q>>>8);rgba[pos++]=(byte)q;rgba[pos++]=(byte)a;}need(sha(rgba).equals(str(r,"iconRGBA")),"original raw RGBA exact");
   }
   need(models==42&&flat==55&&cubes==1075&&untinted==18&&raised==5&&held==9,"exact selected scope");
   if(basic==126){
    var base=json(pack,"origins-basic-all-preview.json");var bs=base.getAsJsonArray("items");need(bs.size()==basic,"exact basic roster");
    for(var j:bs){var r=j.getAsJsonObject();r.addProperty("selected",true);allRows.add(r);int code=r.get("code").getAsInt();need(codes.add(code)&&codes.add(code+1),"base/signature disjoint reservations");
     need(sha(bytes(pack,str(r,"modelFile"))).equals(str(r,"modelSHA256"))&&sha(bytes(pack,str(r,"textureFile"))).equals(str(r,"textureSHA256"))&&sha(bytes(pack,str(r,"referenceIconFile"))).equals(str(r,"sourceOriginalInventoryPNG")),"exact preserved basic model/atlas/icon bytes");var ob=parse.invoke(null,text(pack,str(r,"modelFile")));need(((List<?>)elems.invoke(ob)).size()==r.get("cuboids").getAsInt(),"native base model parity");
     if(has(r,"blockingPose")){var b=r.getAsJsonObject("blockingPose");need(sha(bytes(pack,str(b,"file"))).equals(str(b,"sha256")),"exact basic block pose");parse.invoke(null,text(pack,str(b,"file")));r.addProperty("blockingModel",str(b,"model"));}
     basicModels++;
    }
   }
   for(var entry:doc.getAsJsonObject("carrierReceipts").entrySet()){
    String c=entry.getKey(),path="assets/minecraft/models/item/"+c+".json";var receipt=entry.getValue().getAsJsonObject();need(sha(bytes(stock,path)).equals(str(receipt,"stockSHA256"))&&sha(bytes(pack,str(receipt,"fallbackFile"))).equals(str(receipt,"fallbackSHA256")),"exact stock carrier fallback");
    var old=overrides(parse.invoke(null,text(stock,path)),type);var rowsNative=overrides(parse.invoke(null,text(pack,path)),type);need(rowsNative.size()==receipt.get("overrideCount").getAsInt()&&rowsNative.subList(0,old.size()).equals(old),"stock predicates preserved");dispatch.put(c,rowsNative);
   }need(dispatch.size()==6,"six native carriers");
   for(var e:dispatch.entrySet())for(var r:allRows){if(!has(r,"code"))continue;String carrier=e.getKey(),definition=has(r,"carrier")?str(r,"carrier"):"";int code=r.get("code").getAsInt();boolean selected=r.get("selected").getAsBoolean()&&definition.equals("minecraft:"+carrier);String def="origins_signature_design:item/fallback/"+carrier;
    for(int block=0;block<=1;block++){
     String v=select(e.getValue(),code,block,def);if(selected){String dest=block==1&&has(r,"blockingModel")?str(r,"blockingModel"):str(r,"model");if(dest.equals("item/shield_blocking"))dest="minecraft:item/shield_blocking";need(v.equals(dest),"native selected route "+str(r,"identity"));}else need(fallback(v,carrier),"wrong carrier or held leaked selection "+str(r,"identity"));
     need(fallback(select(e.getValue(),code+1,block,def),carrier),"native fallback guard "+str(r,"identity"));tests+=2;
    }
   }
   need(basicModels==basic,"base preservation count");System.out.println("official native model parser: "+models+" signature 3D, "+flat+" signature flat, "+cubes+" cuboids, "+untinted+" tint-safe flat leather, "+raised+" raised shields, "+held+" held/unallocated, "+basicModels+" unchanged basic source models, "+dispatch.size()+" stock carriers, "+tests+" native threshold and cross-carrier fallback cases; no render or mount");
  }
 }
}
