package origins.qa;

import java.awt.image.BufferedImage;
import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.lang.reflect.Proxy;
import java.util.*;
import java.util.function.IntUnaryOperator;
import java.util.zip.ZipFile;
import javax.imageio.ImageIO;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

/** Actual released native atlas load/source merge and palette operator; no native image/GPU/window. */
public final class CombinedWearAtlasAudit {
    private static void need(boolean ok,String why){if(!ok)throw new IllegalStateException(why);}
    private static byte[] read(ZipFile z,String path)throws Exception{return z.getInputStream(z.getEntry(path)).readAllBytes();}
    private static JsonObject json(ZipFile z,String path)throws Exception{return JsonParser.parseString(new String(read(z,path),StandardCharsets.UTF_8)).getAsJsonObject();}
    private static int abgr(int v){return (v&0xff00ff00)|((v&0xff0000)>>>16)|((v&0x0000ff)<<16);}
    private static int[] pixels(BufferedImage im){return Arrays.stream(im.getRGB(0,0,im.getWidth(),im.getHeight(),null,0,im.getWidth())).map(CombinedWearAtlasAudit::abgr).toArray();}
    private static BufferedImage image(ZipFile z,String path)throws Exception{var im=ImageIO.read(new ByteArrayInputStream(read(z,path)));need(im!=null,"PNG decode");return im;}
    public static void main(String[] args)throws Exception{
        Class<?> idType=Class.forName("akr"),managerType=Class.forName("aue"),resType=Class.forName("auc"),packType=Class.forName("asq"),ioType=Class.forName("atw"),loaderType=Class.forName("gqq"),sourceType=Class.forName("gqp"),outType=Class.forName("gqp$a"),spriteSupplier=Class.forName("gqp$b");
        var resConstructor=resType.getConstructor(packType,ioType);
        var loader=loaderType.getMethod("a",managerType,idType);
        var sourceList=loaderType.getDeclaredField("c");sourceList.setAccessible(true);
        var mapFunction=Class.forName("gqw").getDeclaredMethod("a",int[].class,int[].class);mapFunction.setAccessible(true);
        try(ZipFile review=new ZipFile(Path.of(args[0]).toFile());ZipFile stock=new ZipFile(Path.of(args[1]).toFile())){
            JsonObject extraAtlas=json(review,"assets/minecraft/atlases/armor_trims.json");
            final Map<String,List<Object>> resources=new HashMap<>();
            Object stockPack=Proxy.newProxyInstance(packType.getClassLoader(),new Class<?>[]{packType},(proxy,m,v)->{if(m.getName().equals("b"))return "stock-1.21.1";if(m.getName().equals("close"))return null;throw new UnsupportedOperationException(m.toString());});
            Object reviewPack=Proxy.newProxyInstance(packType.getClassLoader(),new Class<?>[]{packType},(proxy,m,v)->{if(m.getName().equals("b"))return "review-origins";if(m.getName().equals("close"))return null;throw new UnsupportedOperationException(m.toString());});
            for(int k=0;k<2;k++){
                ZipFile file=k==0?stock:review;Object pack=k==0?stockPack:reviewPack;
                String prefix="assets/";
                var it=file.entries();
                while(it.hasMoreElements()){
                    String path=it.nextElement().getName();
                    if(!path.startsWith(prefix))continue;
                    String rel=path.substring(prefix.length());if(!rel.contains("/"))continue;String namespace=rel.split("/",2)[0];String filename=rel.split("/",2)[1];
                    if(!(filename.equals("atlases/armor_trims.json")||filename.startsWith("textures/trims/")))continue;
                    byte[] bytes=read(file,path);
                    Object supplier=Proxy.newProxyInstance(ioType.getClassLoader(),new Class<?>[]{ioType},(proxy,m,v)->{if(m.getName().equals("get"))return new ByteArrayInputStream(bytes);throw new UnsupportedOperationException(m.toString());});
                    Object resource=resConstructor.newInstance(pack,supplier);
                    resources.computeIfAbsent(namespace+":"+filename,key->new ArrayList<>()).add(resource);
                }
            }
            Object rm=Proxy.newProxyInstance(managerType.getClassLoader(),new Class<?>[]{managerType},(proxy,m,v)->{
                if(m.getName().equals("getResource")&&v.length==1){List<Object> l=resources.getOrDefault(v[0].toString(),List.of());return l.isEmpty()?Optional.empty():Optional.of(l.get(l.size()-1));}
                if(m.getName().equals("a")&&v!=null&&v.length==1&&idType.isInstance(v[0]))return resources.getOrDefault(v[0].toString(),List.of());
                if(m.getName().equals("a")&&(v==null||v.length==0))return Set.of("minecraft","origins_wear","origins_signature_wear");
                throw new UnsupportedOperationException(m.toString());
            });
            Object atlasId=idType.getMethod("a",String.class).invoke(null,"minecraft:armor_trims");
            Object atlasLoader=loader.invoke(null,rm,atlasId);List<?> origins=(List<?>)sourceList.get(atlasLoader);
            need(origins.size()==3,"native atlas did not append stock plus custom sources");
            Set<String> ids=new TreeSet<>();
            Object out=Proxy.newProxyInstance(outType.getClassLoader(),new Class<?>[]{outType},(proxy,m,v)->{
                if(m.getName().equals("a")&&v.length==2&&spriteSupplier.isInstance(v[1])){need(ids.add(v[0].toString()),"duplicate atlas sprite "+v[0]);return null;}
                throw new UnsupportedOperationException(m.toString());
            });
            for(Object src:origins)sourceType.getMethod("a",managerType,outType).invoke(src,rm,out);
            Set<String> exactCustom=new TreeSet<>();Map<String,Set<String>> sourceMaterials=new TreeMap<>();
            for(JsonElement source:extraAtlas.getAsJsonArray("sources")){
                var src=source.getAsJsonObject();Set<String> mats=src.getAsJsonObject("permutations").keySet();
                for(JsonElement texture:src.getAsJsonArray("textures")){
                    String tex=texture.getAsString();need(sourceMaterials.put(tex,Set.copyOf(mats))==null,"duplicate UV source");
                    for(String mat:mats)need(exactCustom.add(tex+"_"+mat),"duplicate custom sprite ID");
                }
            }
            Set<String> actualCustom=new TreeSet<>();for(String s:ids)if(s.startsWith("origins_wear:")||s.startsWith("origins_signature_wear:"))actualCustom.add(s);
            need(exactCustom.equals(actualCustom)&&actualCustom.size()==94&&ids.size()==598&&sourceMaterials.size()==20,"native atlas combined cardinality mismatch "+ids.size());
            int[] sourcePalette=pixels(image(stock,"assets/minecraft/textures/trims/color_palettes/trim_palette.png"));
            int mapPixels=0,permutations=0;
            for(var entry:sourceMaterials.entrySet()){
                String pattern=entry.getKey();String pngPath="assets/"+pattern.replace(":","/textures/")+".png";
                int[] src=pixels(image(review,pngPath));need(src.length==2048,"native 64x32 texture size");
                for(String mat:entry.getValue()){
                    int[] dst=pixels(image(stock,"assets/minecraft/textures/trims/color_palettes/"+mat+".png"));
                    IntUnaryOperator map=(IntUnaryOperator)mapFunction.invoke(null,sourcePalette,dst);
                    for(int pixel:src){
                        int expected=pixel;
                        if((pixel>>>24)!=0){boolean found=false;for(int i=0;i<sourcePalette.length;i++)if(pixel==sourcePalette[i]){expected=dst[i];found=true;break;}need(found,"opaque source outside native palette");}
                        need(map.applyAsInt(pixel)==expected,"native palette transform mismatch");mapPixels++;
                    }
                    permutations++;
                }
            }
            need(permutations==94&&mapPixels==192512,"native combined palette scope");
            System.out.println("Native 1.21.1 atlas loader merged 3 sources across stock and combined candidate; 504 stock + 94 custom unique sprite IDs, 94 exact palette permutations / 192512 pixels; actual stock palette operator, ImageIO PNG decode; no native texture stitch/GPU/world/client/server");
        }
    }
}
