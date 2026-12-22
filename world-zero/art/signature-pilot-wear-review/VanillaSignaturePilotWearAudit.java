package origins.qa;

import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;
import java.util.zip.ZipFile;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.DynamicOps;
import com.mojang.serialization.JsonOps;
import com.mojang.serialization.Lifecycle;

/** In-memory native frozen registry and actual ItemStack codec; no mounted world, packet, client or server. */
public final class VanillaSignaturePilotWearAudit {
    private static void need(boolean ok,String why){if(!ok)throw new IllegalStateException(why);}
    private static JsonElement read(ZipFile z,String name)throws Exception{return JsonParser.parseString(new String(z.getInputStream(z.getEntry(name)).readAllBytes(),StandardCharsets.UTF_8));}
    private static DataResult<?> parse(Object codec,Object ops,JsonElement x)throws Exception{return (DataResult<?>)Codec.class.getMethod("parse",DynamicOps.class,Object.class).invoke(codec,ops,x);}
    private static JsonElement encode(Object codec,Object ops,Object value)throws Exception{return (JsonElement)((DataResult<?>)Codec.class.getMethod("encodeStart",DynamicOps.class,Object.class).invoke(codec,ops,value)).getOrThrow();}
    public static void main(String[] args)throws Exception{
        Class.forName("ab").getMethod("a").invoke(null);Class.forName("akt").getMethod("a").invoke(null);
        Class<?> lookup=Class.forName("jo$a"),registry=Class.forName("jz"),key=Class.forName("akq"),id=Class.forName("akr"),pattern=Class.forName("cxa"),trim=Class.forName("cwx"),hold=Class.forName("jm"),stack=Class.forName("cuq"),component=Class.forName("kp"),data=Class.forName("kq");
        Object stock=Class.forName("pd").getMethod("a").invoke(null);
        Object stockOps=lookup.getMethod("a",DynamicOps.class).invoke(stock,JsonOps.INSTANCE);
        Object patternCodec=pattern.getField("a").get(null),stackCodec=stack.getField("d").get(null);
        Object keyPattern=Class.forName("lu").getField("aX").get(null),keyMaterial=Class.forName("lu").getField("aW").get(null);
        Object materialCodec=Class.forName("cwy").getField("a").get(null);
        Object localMaterial=Class.forName("ju").getConstructor(key,Lifecycle.class).newInstance(keyMaterial,Lifecycle.stable());
        Object local=Class.forName("ju").getConstructor(key,Lifecycle.class).newInstance(keyPattern,Lifecycle.stable());
        Object leather=Class.forName("csh").getField("a").get(null);
        int stockCount=0,stockMaterials=0,customCount=0,round=0,neg=0,pathChecks=0;
        try(ZipFile review=new ZipFile(Path.of(args[0]).toFile());ZipFile client=new ZipFile(Path.of(args[1]).toFile())){
            var it=client.entries();
            while(it.hasMoreElements()){
                String path=it.nextElement().getName();
                if(path.startsWith("data/minecraft/trim_material/")&&path.endsWith(".json")){
                    String slug=path.substring("data/minecraft/trim_material/".length(),path.length()-5);
                    Object mat=parse(materialCodec,stockOps,read(client,path)).getOrThrow();
                    Object rid=id.getMethod("a",String.class).invoke(null,"minecraft:"+slug);
                    registry.getMethod("b",registry,id,Object.class).invoke(null,localMaterial,rid,mat);stockMaterials++;continue;
                }
                if(!path.startsWith("data/minecraft/trim_pattern/")||!path.endsWith(".json"))continue;
                String slug=path.substring("data/minecraft/trim_pattern/".length(),path.length()-5);
                Object p=parse(patternCodec,stockOps,read(client,path)).getOrThrow();
                Object rid=id.getMethod("a",String.class).invoke(null,"minecraft:"+slug);
                registry.getMethod("b",registry,id,Object.class).invoke(null,local,rid,p);stockCount++;
            }
            JsonObject proof=read(review,"Review-Only.json").getAsJsonObject();
            Object atlasCodec=Class.forName("gqs").getField("h").get(null);
            for(JsonElement atlas:List.of(read(review,"OPTIONAL_RESOURCE_REVIEW/assets/minecraft/atlases/armor_trims.json"),read(client,"assets/minecraft/atlases/armor_trims.json"))){
                Object parsed=parse(atlasCodec,JsonOps.INSTANCE,atlas).getOrThrow();
                need(parsed instanceof List<?> && ((List<?>)parsed).size()==1,"native atlas source count");
            }
            for(Map.Entry<String,JsonElement> entry:proof.getAsJsonObject("patterns").entrySet()){
                String idText=entry.getKey(),slug=idText.split(":")[1];
                Object p=parse(patternCodec,stockOps,read(review,"OPTIONAL_DATA_REVIEW/data/origins_signature_wear/trim_pattern/"+slug+".json")).getOrThrow();
                Object rid=id.getMethod("a",String.class).invoke(null,idText);
                registry.getMethod("b",registry,id,Object.class).invoke(null,local,rid,p);customCount++;
            }
            registry.getMethod("m").invoke(local);registry.getMethod("m").invoke(localMaterial);
            List<Object> wrappers=new ArrayList<>();
            try(Stream<?> keys=(Stream<?>)lookup.getMethod("a").invoke(stock)){
                for(Object k:keys.toList())if(!k.equals(keyPattern)&&!k.equals(keyMaterial))wrappers.add(lookup.getMethod("b",key).invoke(stock,k));
            }
            wrappers.add(registry.getMethod("q").invoke(local));wrappers.add(registry.getMethod("q").invoke(localMaterial));
            Object merged=lookup.getMethod("a",Stream.class).invoke(null,wrappers.stream());
            Object ops=lookup.getMethod("a",DynamicOps.class).invoke(merged,JsonOps.INSTANCE);
            Object trimComponent=data.getField("K").get(null),dyeComponent=data.getField("z").get(null);
            for(Map.Entry<String,JsonElement> entry:proof.getAsJsonObject("armorComponentProposals").entrySet()){
                JsonObject v=entry.getValue().getAsJsonObject(),item=new JsonObject(),components=new JsonObject();
                item.addProperty("id",v.get("nativeCarrierProposal").getAsString());item.addProperty("count",1);
                components.add("minecraft:trim",v.get("trim"));components.addProperty("minecraft:custom_model_data",v.get("existingModel").getAsInt());components.add("minecraft:dyed_color",v.get("dyed_color"));
                JsonObject dataValue=new JsonObject();dataValue.addProperty("origins_signature_visual_probe",entry.getKey());components.add("minecraft:custom_data",dataValue);
                item.add("components",components);
                need(parse(stackCodec,stockOps,item).error().isPresent(),"unknown custom pattern accepted by unextended registry");neg++;
                Object obj=parse(stackCodec,ops,item).getOrThrow();
                Object nativeTrim=stack.getMethod("a",component).invoke(obj,trimComponent);
                Object nativeDye=stack.getMethod("a",component).invoke(obj,dyeComponent);
                need(nativeTrim!=null&&nativeDye!=null,"missing native component");
                JsonObject encoded=encode(stackCodec,ops,obj).getAsJsonObject();
                need(encoded.get("id").equals(item.get("id"))&&encoded.get("count").getAsInt()==1&&encoded.getAsJsonObject("components").equals(components),"exact stack component round trip");
                Object decoded=parse(stackCodec,ops,encoded).getOrThrow();
                need(encode(stackCodec,ops,decoded).equals(encoded),"second native round trip");
                need(v.get("slot").getAsString().equals("feet")||v.get("slot").getAsString().equals("chest"),"outer slot only");
                String patternId=v.getAsJsonObject("trim").get("pattern").getAsString(),slug=patternId.split(":")[1],mat=v.getAsJsonObject("trim").get("material").getAsString().split(":")[1];
                need(trim.getMethod("a",hold).invoke(nativeTrim,leather).toString().equals("origins_signature_wear:trims/models/armor/"+slug+"_leggings_"+mat),"native registered trim leggings sprite");
                need(trim.getMethod("b",hold).invoke(nativeTrim,leather).toString().equals("origins_signature_wear:trims/models/armor/"+slug+"_"+mat),"native registered trim outer sprite");
                need(review.getEntry("OPTIONAL_RESOURCE_REVIEW/assets/origins_signature_wear/textures/trims/models/armor/"+slug+".png")!=null,"exact outer source exists");
                need(review.getEntry("OPTIONAL_RESOURCE_REVIEW/assets/origins_signature_wear/textures/trims/models/armor/"+slug+"_leggings.png")==null,"never implies leggings compatibility");
                JsonObject wrong=item.deepCopy();wrong.getAsJsonObject("components").getAsJsonObject("minecraft:trim").addProperty("pattern","origins_signature_wear:unknown");
                need(parse(stackCodec,ops,wrong).error().isPresent(),"unknown custom trim accepted");neg++;
                round++;pathChecks+=2;
            }
            need(stockCount==18&&stockMaterials==10&&customCount==2&&round==2&&neg==4&&pathChecks==4,"incomplete native registry/stack coverage");
            System.out.println("Native offline frozen trim registry: "+stockCount+" vanilla plus "+customCount+" custom and "+stockMaterials+" stock materials, "+round+" exact validated ItemStack component round trips twice, "+pathChecks+" registered trim sprite path checks (outer supplied; leggings absent), two native atlas source parses, "+neg+" negative unknown pattern controls; no mounted world/server/client/network");
        }
    }
}
