package origins.equipment;

import com.google.gson.JsonElement;
import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import com.mojang.serialization.JsonOps;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HashSet;
import java.util.HexFormat;

final class SignatureDesignCodecAudit {
    private SignatureDesignCodecAudit(){}
    private static void expect(boolean v,String why){if(!v)throw new AssertionError(why);}
    @SuppressWarnings("unchecked")
    public static void main(String[] args)throws Exception{
        Path file=Path.of(args[0]);
        byte[] body=Files.readAllBytes(file);
        expect(body.length<=400_000&&HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(body))
              .equals(args[1]),"proof index content changed");
        var doc=JsonParser.parseString(new String(body,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject();
        expect(doc.get("rootFamilies").getAsInt()==90&&doc.get("noEquipActivation").getAsBoolean(),"not offline design");
        Class.forName("ab").getMethod("a").invoke(null);
        Class.forName("akt").getMethod("a").invoke(null);
        var registryType=Class.forName("jo$a");
        var registry=Class.forName("pd").getMethod("a").invoke(null);
        var ops=(DynamicOps<JsonElement>)Class.forName("akp")
            .getMethod("a",DynamicOps.class,registryType).invoke(null,JsonOps.INSTANCE,registry);
        var owner=Class.forName("cuq");
        var codec=(Codec<Object>)owner.getField("b").get(null);
        var same=owner.getMethod("c",owner,owner);
        var count=owner.getMethod("H");
        var max=owner.getMethod("j");
        var seen=new HashSet<Integer>();
        int resolved=0,blocked=0;
        for(var j:doc.getAsJsonArray("descriptors")){
            var row=j.getAsJsonObject();var raw=row.get("proposedStack");
            if(raw.isJsonNull()){blocked++;continue;}
            var candidate=codec.parse(ops,raw).getOrThrow();
            var encoded=codec.encodeStart(ops,candidate).getOrThrow().getAsJsonObject();
            var roundTrip=codec.parse(ops,encoded).getOrThrow();
            expect(encoded.get("id").getAsString().equals("minecraft:heart_of_the_sea"),"wrong carrier");
            expect((Integer)count.invoke(candidate)==1&&(Integer)max.invoke(candidate)==1
                &&(Boolean)same.invoke(null,roundTrip,candidate),"native codec did not conserve exact components");
            var c=encoded.getAsJsonObject("components");
            expect(seen.add(c.get("minecraft:custom_model_data").getAsInt()),"duplicate native selector");
            var tag=c.getAsJsonObject("minecraft:custom_data").getAsJsonObject("origins_signature_design");
            expect(tag.get("id").getAsString().equals(row.get("identity").getAsString())
                &&tag.get("slot").getAsString().equals(row.get("slot").getAsString())
                &&!tag.has("owner")&&!tag.has("instance")&&!tag.has("custody_epoch"),
                 "draft inadvertently masquerades as a native-issued gear reference");
            if(resolved==0){
                var spoof=raw.deepCopy().getAsJsonObject();
                spoof.getAsJsonObject("components").getAsJsonObject("minecraft:custom_data")
                     .getAsJsonObject("origins_signature_design").addProperty("role","Mage");
                var altered=codec.parse(ops,spoof).getOrThrow();
                expect(!(Boolean)same.invoke(null,altered,candidate),"changed role provenance accepted as identical");
            }
            resolved++;
        }
        expect(resolved==102&&blocked==4,"unexpected draft coverage");
        System.out.println("Official Minecraft 1.21.1: 102 signature draft codecs exact, 4 unavailable descriptors, no owner or issuance");
    }
}
