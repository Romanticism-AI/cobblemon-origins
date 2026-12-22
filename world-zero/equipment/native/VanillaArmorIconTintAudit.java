package origins.equipment;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.DynamicOps;
import com.mojang.serialization.JsonOps;
import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;
import java.util.zip.ZipFile;
import javax.imageio.ImageIO;

/** Actual released client color provider + JSON model texture lookup, no launched client/GPU. */
public final class VanillaArmorIconTintAudit {
    private static void need(boolean b,String m){if(!b)throw new IllegalStateException(m);}
    private static JsonObject json(ZipFile z,String e)throws Exception{return JsonParser.parseString(new String(z.getInputStream(z.getEntry(e)).readAllBytes(),StandardCharsets.UTF_8)).getAsJsonObject();}
    private static String texture(Object model,String layer)throws Exception{return model.getClass().getMethod("c",String.class).invoke(model,layer).getClass().getMethod("b").invoke(model.getClass().getMethod("c",String.class).invoke(model,layer)).toString();}
    public static void main(String[] args)throws Exception{
        Class.forName("ab").getMethod("a").invoke(null);Class.forName("akt").getMethod("a").invoke(null);
        Class<?> lookup=Class.forName("jo$a"),stack=Class.forName("cuq"),color=Class.forName("fhu"),blockColors=Class.forName("fhq"),model=Class.forName("ggb");
        Object stock=Class.forName("pd").getMethod("a").invoke(null);
        Object ops=lookup.getMethod("a",DynamicOps.class).invoke(stock,JsonOps.INSTANCE);
        Object codec=stack.getField("d").get(null);
        Object colors=color.getMethod("a",blockColors).invoke(null,new Object[]{null});
        JsonObject index=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();
        int tested=0;
        try(ZipFile pack=new ZipFile(Path.of(args[1]).toFile())){
            JsonObject manifest=json(pack,"origins-basic-all-preview.json");
            Map<String,JsonObject> indexed=new java.util.HashMap<>();
            for(var s:manifest.getAsJsonArray("items"))indexed.put(s.getAsJsonObject().get("identity").getAsString(),s.getAsJsonObject());
            var blank=ImageIO.read(new ByteArrayInputStream(pack.getInputStream(pack.getEntry("assets/origins_basic_all_review/textures/item/transparent_tint_layer.png")).readAllBytes()));
            need(blank.getWidth()==16&&blank.getHeight()==16,"blank layer size");
            for(int y=0;y<16;y++)for(int x=0;x<16;x++)need((blank.getRGB(x,y)>>>24)==0,"layer0 must be fully transparent");
            for(var e:index.getAsJsonArray("rows")){
                var r=e.getAsJsonObject();if(r.get("wear").isJsonNull())continue;var w=r.getAsJsonObject("wear");
                var v=indexed.get(r.get("identity").getAsString());String path=v.get("modelFile").getAsString();
                var raw=pack.getInputStream(pack.getEntry(path)).readAllBytes();
                Object nativeModel=model.getMethod("a",String.class).invoke(null,new String(raw,StandardCharsets.UTF_8));
                need(Boolean.TRUE.equals(model.getMethod("b",String.class).invoke(nativeModel,"layer0"))&&Boolean.TRUE.equals(model.getMethod("b",String.class).invoke(nativeModel,"layer1")),"native generated layer existence");
                String layer0=texture(nativeModel,"layer0"),layer1=texture(nativeModel,"layer1"),particle=texture(nativeModel,"particle");
                String expected=v.get("textureFile").getAsString().replace("assets/origins_basic_all_review/textures/","origins_basic_all_review:").replace(".png","");
                need(layer0.equals("origins_basic_all_review:item/transparent_tint_layer")&&layer1.equals(expected)&&particle.equals(expected),"native layer resource IDs");
                JsonObject item=new JsonObject(),components=new JsonObject(),dye=new JsonObject();
                item.addProperty("id",r.get("carrier").getAsString());item.addProperty("count",1);
                dye.addProperty("rgb",w.get("rgb").getAsInt());dye.addProperty("show_in_tooltip",false);components.add("minecraft:dyed_color",dye);item.add("components",components);
                Object nativeStack=((DataResult<?>)Codec.class.getMethod("parse",DynamicOps.class,Object.class).invoke(codec,ops,item)).getOrThrow();
                int c0=(Integer)color.getMethod("a",stack,int.class).invoke(colors,nativeStack,0),c1=(Integer)color.getMethod("a",stack,int.class).invoke(colors,nativeStack,1);
                need((c0&0xffffff)==w.get("rgb").getAsInt()&&c1==-1,"native leather tintIndex0/1 behavior");
                tested++;
            }
        }
        need(tested==36,"exact 36 armor icon models");
        System.out.println("Native 1.21.1 model parser all36 layer0/1/particle IDs and registered leather item color provider 36x tintIndex0=dye / tintIndex1=-1; blank layer0 fully transparent; no client window or generated sprite bake");
    }
}
