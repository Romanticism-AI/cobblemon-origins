package origins.qa;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import com.mojang.serialization.JsonOps;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashSet;

/** Official Java 1.21.1 ItemStack codec only. Does not create a world, inventory or stack grant. */
class VanillaDropStackAudit {
    @SuppressWarnings("unchecked")
    public static void main(String[] args) throws Exception {
        Class.forName("ab").getMethod("a").invoke(null);
        Class.forName("akt").getMethod("a").invoke(null);
        var lookupClass=Class.forName("jo$a");
        var lookup=Class.forName("pd").getMethod("a").invoke(null);
        var ops=(DynamicOps<JsonElement>)Class.forName("akp").getMethod("a",DynamicOps.class,lookupClass)
            .invoke(null,JsonOps.INSTANCE,lookup);
        var codec=(Codec<Object>)Class.forName("cuq").getField("b").get(null);
        var rows=JsonParser.parseReader(new InputStreamReader(System.in,StandardCharsets.UTF_8))
            .getAsJsonObject().getAsJsonArray("descriptors");
        var ids=new HashSet<String>();var slots=new HashSet<Integer>();
        for(var r:rows) {
            var row=r.getAsJsonObject();
            var desired=row.getAsJsonObject("nativeStackCandidate");
            var item=codec.parse(ops,desired).getOrThrow();
            var written=codec.encodeStart(ops,item).getOrThrow().getAsJsonObject();
            var canonical=desired.deepCopy();
            var canonicalComponents=canonical.getAsJsonObject("components");
            canonicalComponents.remove("minecraft:max_stack_size");
            canonicalComponents.addProperty("minecraft:item_name",new com.google.gson.JsonPrimitive(row.get("label").getAsString()).toString());
            if(!canonical.equals(written))throw new IllegalStateException("exact serialized descriptor mismatch");
            var check=codec.parse(ops,written).getOrThrow();
            var stable=codec.encodeStart(ops,check).getOrThrow().getAsJsonObject();
            if(!written.equals(stable)||!desired.get("id").equals(written.get("id"))
                ||(written.has("count")&&written.get("count").getAsInt()!=1))
                throw new IllegalStateException("noncanonical or wrong carrier");
            JsonObject components=written.getAsJsonObject("components");
            var marker=components.getAsJsonObject("minecraft:custom_data").getAsJsonObject("origins_drop");
            String id=marker.get("id").getAsString();
            int model=components.get("minecraft:custom_model_data").getAsInt();
            var name=components.get("minecraft:item_name");
            var component=JsonParser.parseString(name.getAsString());
            String label=component.isJsonObject()?component.getAsJsonObject().get("text").getAsString():component.getAsString();
            if(marker.get("schema").getAsInt()!=1||!id.equals(row.get("identity").getAsString())
                ||model!=row.get("modelId").getAsInt()||!label.equals(row.get("label").getAsString())
                ||((Number)Class.forName("cuq").getMethod("j").invoke(item)).intValue()!=64||!ids.add(id)||!slots.add(model))
                throw new IllegalStateException("identity/components changed during native codec roundtrip");
        }
        var negative=rows.get(0).getAsJsonObject().getAsJsonObject("nativeStackCandidate").deepCopy();
        negative.addProperty("id","minecraft:missing_fixture_item");
        if(codec.parse(ops,negative).isSuccess())throw new IllegalStateException("unknown stock item accepted");
        negative=rows.get(0).getAsJsonObject().getAsJsonObject("nativeStackCandidate").deepCopy();
        negative.getAsJsonObject("components").addProperty("origins:made_up_component",1);
        if(codec.parse(ops,negative).isSuccess())throw new IllegalStateException("unknown component accepted");
        if(ids.size()!=153)throw new IllegalStateException("wrong number of tested item descriptors");
        System.out.println("Official 1.21.1 ItemStack codec: 153 exact descriptors roundtripped, 2 negative controls rejected; no server launched");
    }
}
