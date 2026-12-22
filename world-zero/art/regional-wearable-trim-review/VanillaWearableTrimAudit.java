package origins.qa;

import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import java.util.zip.ZipFile;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.DynamicOps;
import com.mojang.serialization.JsonOps;

/** Actual released 1.21.1 registry bootstrap and codec/path methods. No world/server/client/window. */
public final class VanillaWearableTrimAudit {
    private static void need(boolean ok, String why) {
        if(!ok)throw new IllegalStateException(why);
    }
    private static JsonElement read(ZipFile zip,String entry)throws Exception {
        return JsonParser.parseString(new String(zip.getInputStream(zip.getEntry(entry)).readAllBytes(),StandardCharsets.UTF_8));
    }
    private static DataResult<?> parse(Object rawCodec,Object ops,JsonElement element)throws Exception {
        return (DataResult<?>)Codec.class.getMethod("parse",DynamicOps.class,Object.class).invoke(rawCodec,ops,element);
    }
    public static void main(String[] args)throws Exception {
        Class.forName("ab").getMethod("a").invoke(null); // SharedConstants.createGameVersion
        Class.forName("akt").getMethod("a").invoke(null); // Bootstrap.initialize, no world
        Class<?> lookup=Class.forName("jo$a"),hold=Class.forName("jm"),pattern=Class.forName("cxa"),material=Class.forName("cwy"),trim=Class.forName("cwx"),dye=Class.forName("cxk");
        Object registries=Class.forName("pd").getMethod("a").invoke(null); // BuiltinRegistries.createWrapperLookup
        Object ops=lookup.getMethod("a",DynamicOps.class).invoke(registries,JsonOps.INSTANCE);
        Object leather=Class.forName("csh").getField("a").get(null);
        need(leather.toString().contains("minecraft:leather"),"not native leather registry entry");
        Object patternCodec=pattern.getField("a").get(null),materialCodec=material.getField("a").get(null),dyeCodec=dye.getField("a").get(null);
        Object atlasCodec=Class.forName("gqs").getField("h").get(null);
        int patterns=0,dyes=0,paths=0,neg=0;
        try(ZipFile review=new ZipFile(Path.of(args[0]).toFile());ZipFile client=new ZipFile(Path.of(args[1]).toFile())){
            JsonObject proof=read(review,"Review-Only.json").getAsJsonObject();
            JsonObject patternList=proof.getAsJsonObject("patterns");
            JsonObject componentList=proof.getAsJsonObject("armorComponentProposals");
            JsonElement atlas=read(review,"OPTIONAL_RESOURCE_REVIEW/assets/minecraft/atlases/armor_trims.json");
            Object nativeAtlas=parse(atlasCodec,JsonOps.INSTANCE,atlas).getOrThrow();
            need(nativeAtlas instanceof List<?> && ((List<?>)nativeAtlas).size()==1,"one additive native atlas source required");
            Object stockAtlas=parse(atlasCodec,JsonOps.INSTANCE,read(client,"assets/minecraft/atlases/armor_trims.json")).getOrThrow();
            need(stockAtlas instanceof List<?> && ((List<?>)stockAtlas).size()==1,"stock atlas baseline");
            JsonObject badAtlas=atlas.deepCopy().getAsJsonObject();
            badAtlas.getAsJsonArray("sources").get(0).getAsJsonObject().addProperty("type","origins_wear:unknown");
            need(parse(atlasCodec,JsonOps.INSTANCE,badAtlas).error().isPresent(),"native atlas unknown source accepted");neg++;
            for(Map.Entry<String,JsonElement> entry:patternList.entrySet()){
                String id=entry.getKey();JsonObject info=entry.getValue().getAsJsonObject();
                String slug=id.substring(id.indexOf(':')+1),asset=info.get("material").getAsString().split(":")[1];
                JsonObject dp=read(review,"OPTIONAL_DATA_REVIEW/data/origins_wear/trim_pattern/"+slug+".json").getAsJsonObject();
                Object p=parse(patternCodec,ops,dp).getOrThrow();patterns++;
                need(pattern.getMethod("a").invoke(p).toString().equals(id),"native pattern asset path");
                JsonObject badPat=dp.deepCopy();badPat.addProperty("template_item","origins_wear:missing_template");
                need(parse(patternCodec,ops,badPat).error().isPresent(),"native unknown template accepted");neg++;
                Object m=parse(materialCodec,ops,read(client,"data/minecraft/trim_material/"+asset+".json")).getOrThrow();
                Object hp=hold.getMethod("a",Object.class).invoke(null,p),hm=hold.getMethod("a",Object.class).invoke(null,m);
                Object t=trim.getConstructor(hold,hold,boolean.class).newInstance(hm,hp,false);
                String leggings=trim.getMethod("a",hold).invoke(t,leather).toString(),generic=trim.getMethod("b",hold).invoke(t,leather).toString();
                need(leggings.equals("origins_wear:trims/models/armor/"+slug+"_leggings_"+asset),"native leggings sprite path");
                need(generic.equals("origins_wear:trims/models/armor/"+slug+"_"+asset),"native outer sprite path");paths+=2;
            }
            for(Map.Entry<String,JsonElement> entry:componentList.entrySet()){
                JsonObject dd=entry.getValue().getAsJsonObject().getAsJsonObject("dyed_color");
                Object nativeDye=parse(dyeCodec,JsonOps.INSTANCE,dd).getOrThrow();
                need(dye.getMethod("a").invoke(nativeDye).equals(dd.get("rgb").getAsInt()) && dye.getMethod("b").invoke(nativeDye).equals(false),"native dyed_color round trip");
                dyes++;
            }
            need(patterns==9&&dyes==36&&paths==18&&neg==10,"incomplete native proof");
            System.out.println("OFF native registry JSON codec "+patterns+" pattern records, "+dyes+" dyed_color records, "+paths+" exact custom namespace sprite paths, "+neg+" negative controls, additive atlas source codec; no world/server/client/GPU");
        }
    }
}
