package origins.qa;
import com.google.gson.*;
import java.util.*;
import java.util.zip.ZipFile;
import javax.imageio.ImageIO;
/** Actual native stock model/parser cross-carrier proof for all376 art routes. */
public final class CompleteInventoryAudit {
 static void need(boolean x,String m){if(!x)throw new IllegalStateException(m);}
 static boolean fallback(String s,String c){return c.equals("prismarine_crystals")?s.equals("origins_drop:item/base_prismarine_crystals"):NativeSignatureCarrierAudit.fallback(s,c);}
 public static void main(String[] args)throws Exception{
  NativeSignatureCarrierAudit.main(args);var type=Class.forName("ggb");var parse=type.getMethod("a",String.class);var elements=type.getMethod("a");
  try(var pack=new ZipFile(args[0]);var stock=new ZipFile(args[1])){
   var full=NativeSignatureCarrierAudit.json(pack,"origins-complete-visual-review.json");var drops=NativeSignatureCarrierAudit.json(pack,"origins-stage33-drop-review.json").getAsJsonArray("items");var sig=NativeSignatureCarrierAudit.json(pack,"origins-stage33-signature-native-review.json").getAsJsonArray("items");var base=NativeSignatureCarrierAudit.json(pack,"origins-basic-all-preview.json").getAsJsonArray("items");
   need(full.get("selectedInventoryRoutes").getAsInt()==376&&drops.size()==153&&base.size()==126&&sig.size()==106&&!full.get("mounted").getAsBoolean(),"exact complete roster");
   var routes=new ArrayList<JsonObject>();var codes=new HashSet<Integer>();
   for(var j:sig){var r=j.getAsJsonObject();routes.add(r);if(!r.get("code").isJsonNull()){int c=r.get("code").getAsInt();need(codes.add(c)&&codes.add(c+1),"signature reservation unique");}}
   for(var j:base){var r=j.getAsJsonObject();r.addProperty("selected",true);if(!r.get("blockingPose").isJsonNull())r.addProperty("blockingModel",r.getAsJsonObject("blockingPose").get("model").getAsString());routes.add(r);int c=r.get("code").getAsInt();need(codes.add(c)&&codes.add(c+1),"basic reservation unique");}
   int n16=0,n32=0;
   for(var j:drops){var d=j.getAsJsonObject();int code=d.get("modelId").getAsInt();need(codes.add(code)&&codes.add(code+1),"drop reservation unique");String id=d.get("identity").getAsString(),model=d.get("modelPath").getAsString(),path="assets/"+model.replace(":","/models/")+".json",tex="assets/"+model.replace(":","/textures/")+".png";
    var ob=parse.invoke(null,NativeSignatureCarrierAudit.text(pack,path));need(((List<?>)elements.invoke(ob)).isEmpty()&&NativeSignatureCarrierAudit.overrides(ob,type).isEmpty()&&NativeSignatureCarrierAudit.resolve(ob,type,"layer0").equals(model),"native drop model/texture path");
    need(NativeSignatureCarrierAudit.sha(NativeSignatureCarrierAudit.bytes(pack,tex)).equals(d.get("pngSha256").getAsString()),"byte-exact drop source PNG");var im=ImageIO.read(pack.getInputStream(pack.getEntry(tex)));int size=d.get("size").getAsInt();need(im.getWidth()==size&&im.getHeight()==size&&(size==16||size==32),"native drop icon dimensions");if(size==16)n16++;else n32++;byte[] rgba=new byte[size*size*4];int k=0;for(int y=0;y<size;y++)for(int x=0;x<size;x++){int q=im.getRGB(x,y),a=q>>>24;need((a==0||a==255)&&(!(x==0||x==size-1||y==0||y==size-1)||a==0),"drop alpha border");rgba[k++]=(byte)(q>>>16);rgba[k++]=(byte)(q>>>8);rgba[k++]=(byte)q;rgba[k++]=(byte)a;}need(NativeSignatureCarrierAudit.sha(rgba).equals(d.get("rgbaSha256").getAsString()),"exact drop native pixel bytes");
    var r=new JsonObject();r.addProperty("code",code);r.addProperty("identity",id);r.addProperty("carrier","minecraft:prismarine_crystals");r.addProperty("model",model);r.addProperty("selected",true);routes.add(r);
   }
   int expected32=3;
   if(args.length==3){need(args[2].equals("targeted-v3")&&full.has("targetedAlternativeSource")&&full.get("targetedAlternativeSource").getAsString().equals("6fae181869f66c2297e415d234a1daa55531c0671a1d715b50e48469d3b6fd30")&&full.getAsJsonArray("targetedAlternatives").size()==10,"explicit targeted source only");expected32=6;}else need(args.length==2,"unexpected audit mode");
   need(codes.size()==762&&n16==153-expected32&&n32==expected32,"381 independent reservations and all153 drop sizes");
   String carrierPath="assets/minecraft/models/item/prismarine_crystals.json";var old=parse.invoke(null,NativeSignatureCarrierAudit.text(stock,carrierPath));var model=parse.invoke(null,NativeSignatureCarrierAudit.text(pack,carrierPath));var fb=parse.invoke(null,NativeSignatureCarrierAudit.text(pack,"assets/origins_drop/models/item/base_prismarine_crystals.json"));need(NativeSignatureCarrierAudit.resolve(old,type,"layer0").equals(NativeSignatureCarrierAudit.resolve(fb,type,"layer0"))&&NativeSignatureCarrierAudit.resolve(model,type,"layer0").equals("minecraft:item/prismarine_crystals")&&NativeSignatureCarrierAudit.overrides(fb,type).isEmpty()&&NativeSignatureCarrierAudit.overrides(model,type).size()==306,"actual prismarine stock fallback and all native predicates");
   int tests=0,carrierCount=0;
   for(var e:full.getAsJsonArray("actualStockCarrierFiles")){
    String path=e.getAsString(),c=path.substring(path.lastIndexOf('/')+1,path.length()-5);var nativeRows=NativeSignatureCarrierAudit.overrides(parse.invoke(null,NativeSignatureCarrierAudit.text(pack,path)),type);String def=c.equals("prismarine_crystals")?"origins_drop:item/base_prismarine_crystals":"origins_signature_design:item/fallback/"+c;carrierCount++;
    for(var r:routes){if(r.get("code").isJsonNull())continue;int code=r.get("code").getAsInt();boolean yes=r.get("selected").getAsBoolean()&&!r.get("carrier").isJsonNull()&&r.get("carrier").getAsString().equals("minecraft:"+c);
     for(int block=0;block<=1;block++){
      String v=NativeSignatureCarrierAudit.select(nativeRows,code,block,def);if(yes){String dst=block==1&&NativeSignatureCarrierAudit.has(r,"blockingModel")?r.get("blockingModel").getAsString():r.get("model").getAsString();if(dst.equals("item/shield_blocking"))dst="minecraft:item/shield_blocking";need(v.equals(dst),"exact native route "+r.get("identity"));}else need(fallback(v,c),"wrong carrier or held leak "+r.get("identity"));
      need(fallback(NativeSignatureCarrierAudit.select(nativeRows,code+1,block,def),c),"exact guarded fallback");tests+=2;
     }
    }
   }
   need(carrierCount==7&&tests==10668,"complete all-carrier test matrix");System.out.println("Complete native 1.21.1 inventory review: 376 exact selected routes (126 basic, 97 signature, 153 drop), 381 disjoint code/fallback reservations, 7 actual carriers, 10,668 native cross-carrier threshold/fallback checks; 153 exact drop ImageIO pixels incl "+n16+"x16 and "+n32+"x32; no mounted world/client/render");
  }
 }
}
