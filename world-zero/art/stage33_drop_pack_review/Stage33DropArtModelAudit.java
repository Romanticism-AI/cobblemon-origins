package origins.qa;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.zip.ZipFile;
import java.util.stream.Stream;
import java.security.MessageDigest;
import javax.imageio.ImageIO;
/** Official obfuscated Minecraft 1.21.1 JSON parser; no client, GPU, or runtime issue. */
public final class Stage33DropArtModelAudit {
  private static void need(boolean b,String s){if(!b)throw new IllegalStateException(s);}
  private static final String CARRIER="assets/minecraft/models/item/prismarine_crystals.json";
  private static final String ROOT="assets/origins_drop/";
  private static final String FALLBACK="origins_drop:item/base_prismarine_crystals";
  private static String text(ZipFile p,String n)throws Exception {
    var e=p.getEntry(n);need(e!=null,"missing "+n);
    try(var in=p.getInputStream(e)){return new String(in.readAllBytes(),StandardCharsets.UTF_8);}
  }
  private static String str(JsonObject r,String k){return r.get(k).getAsString();}
  private static String resolve(Object nativeModel,Class<?> type)throws Exception {
    var x=type.getMethod("c",String.class).invoke(nativeModel,"layer0");
    need("minecraft:textures/atlas/blocks.png".equals(x.getClass().getMethod("a").invoke(x).toString()),"unexpected atlas");
    return x.getClass().getMethod("b").invoke(x).toString();
  }
  public static void main(String[] args)throws Exception{
    Class<?> type=Class.forName("ggb");
    var parse=type.getMethod("a",String.class);var overrides=type.getMethod("e");
    var elements=type.getMethod("a");var parents=type.getMethod("f");
    try(var pack=new ZipFile(args[0]);var stock=new ZipFile(args[1])){
      JsonObject m=JsonParser.parseString(text(pack,"origins-stage33-drop-review.json")).getAsJsonObject();
      var rows=m.getAsJsonArray("items");need(rows.size()==153,"manifest row count");
      Map<Integer,String> expect=new TreeMap<>();Set<String> textures=new HashSet<>();Set<String> models=new HashSet<>();
      int n16=0,n32=0;
      for(var v:rows){
        JsonObject r=v.getAsJsonObject();int code=r.get("modelId").getAsInt();String ref=str(r,"modelPath");
        need(expect.put(code,ref)==null&&expect.put(code+1,FALLBACK)==null,"selector collision");
        need(ref.equals("origins_drop:item/"+str(r,"identity").split(":")[1]),"identity path");
        String stem=ref.split(":item/")[1],path=ROOT+"models/item/"+stem+".json",tex=ROOT+"textures/item/"+stem+".png";
        need(models.add(path)&&textures.add(tex),"unique file roster");
        Object obj=parse.invoke(null,text(pack,path));need(((List<?>)overrides.invoke(obj)).isEmpty(),"unexpected local overrides");
        need(((List<?>)elements.invoke(obj)).isEmpty(),"unexpected local cuboids");
        need(parents.invoke(obj).toString().equals("[minecraft:item/generated]"),"stock parent mismatch");
        need(resolve(obj,type).equals(ref),"exact native texture location");
        int size=r.get("size").getAsInt();need(size==16||size==32,"manifest size");
        if(size==16)n16++;else n32++;
        var entry=pack.getEntry(tex);need(entry!=null,"texture exists");
        try(var in=pack.getInputStream(entry)){
          var image=ImageIO.read(in);need(image!=null&&image.getWidth()==size&&image.getHeight()==size&&image.getColorModel().hasAlpha(),"PNG geometry");
          byte[] rgba=new byte[size*size*4];int q=0;
          for(int y=0;y<size;y++)for(int x=0;x<size;x++){
            int n=image.getRGB(x,y),a=n>>>24;need(a==0||a==255,"invalid alpha");
            if(x==0||x==size-1||y==0||y==size-1)need(a==0,"clipped texture edge");
            rgba[q++]=(byte)(n>>>16);rgba[q++]=(byte)(n>>>8);rgba[q++]=(byte)n;rgba[q++]=(byte)a;
          }
          need(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(rgba)).equals(str(r,"rgbaSha256")),"native ImageIO exact RGBA hash");
        }
      }
      need(n16==150&&n32==3,"exact native size distribution");
      Object carrier=parse.invoke(null,text(pack,CARRIER));
      Object fallback=parse.invoke(null,text(pack,ROOT+"models/item/base_prismarine_crystals.json"));
      Object vanilla=parse.invoke(null,text(stock,CARRIER));
      for(Object x:List.of(carrier,fallback,vanilla)){
        need(resolve(x,type).equals("minecraft:item/prismarine_crystals"),"stock fallback texture");
        need(parents.invoke(x).toString().contains("minecraft:item/generated"),"stock parent");
      }
      need(stock.getEntry("assets/minecraft/textures/item/prismarine_crystals.png")!=null,"exact stock texture exists");
      var decoded=(List<?>)overrides.invoke(carrier);need(decoded.size()==306,"official threshold count");
      Map<Integer,String> got=new LinkedHashMap<>();
      for(Object o:decoded){
        String ref=o.getClass().getMethod("a").invoke(o).toString();
        try(Stream<?> predicates=(Stream<?>)o.getClass().getMethod("b").invoke(o)){
          var p=predicates.toList();need(p.size()==1,"native predicate count");
          Object clause=p.getFirst();need(clause.getClass().getMethod("a").invoke(clause).toString().equals("minecraft:custom_model_data"),"native predicate resource id");
          float f=(Float)clause.getClass().getMethod("b").invoke(clause);int code=(int)f;
          need(f==code&&got.put(code,ref)==null,"native code exact integer unique");
        }
      }
      need(got.equals(expect)&&new ArrayList<>(got.keySet()).equals(new ArrayList<>(expect.keySet())),"full native order and exact thresholds/model refs");
      need(((List<?>)overrides.invoke(fallback)).isEmpty(),"fallback no overrides");
      long modelCount=pack.stream().filter(e->e.getName().contains("/models/")&&e.getName().endsWith(".json")).count();
      long texCount=pack.stream().filter(e->e.getName().endsWith(".png")).count();
      need(modelCount==155&&texCount==153&&pack.size()==310,"exact archive model/PNG counts");
      System.out.println("Official Java 1.21.1 parser: 155 flat models, 306 exact ordered native predicate thresholds and paths, 153 native ImageIO RGBA hashes (150x16,3x32), stock fallback reference only; no graphical client.");
    }
  }
}
