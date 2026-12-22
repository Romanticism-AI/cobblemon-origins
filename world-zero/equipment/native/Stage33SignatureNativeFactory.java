package origins.equipment;

import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2561;
import net.minecraft.class_2960;
import net.minecraft.class_7923;
import net.minecraft.class_9279;
import net.minecraft.class_9280;
import net.minecraft.class_9285;
import net.minecraft.class_9300;
import net.minecraft.class_9334;

/** Exact detached future native carrier definition, not a paid recipe, legacy pilot conversion or issuer.
 * Vanilla attribute modifiers are suppressed; native signature effects still require the separate combat host.
 * Signature gear is unbreakable in this candidate to avoid undocumented vanilla wear revoking the immutable title. */
final class Stage33SignatureNativeFactory {
    static final String INDEX="7ca80bf3f6f3a49fa826de954434e7ab9afc82a9e7c1e2d0c09c065343be3176";
    static final String RECIPES="b41211f14c88724d4622f5d5a24cd65e4e02a2b5dd60564264b4f18104b6389c";
    private static final Map<String,String> CARRIERS=Map.of("head","minecraft:leather_helmet","chest","minecraft:leather_chestplate",
        "legs","minecraft:leather_leggings","feet","minecraft:leather_boots","shield","minecraft:shield","weapon","minecraft:heart_of_the_sea",
        "ring","minecraft:heart_of_the_sea","necklace","minecraft:heart_of_the_sea","relic","minecraft:heart_of_the_sea");
    private static final Set<String> ROLES=Set.of("Warrior","Rogue","Hunter","Mage","Priest");
    private record Definition(String item,String label,String family,String species,String role,String slot,String carrier,int model,boolean eligible){}
    static final class Index{
        private final Map<String,Definition> rows;
        Index(byte[] raw)throws Exception{
            if(raw==null||!INDEX.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw))))throw new IllegalArgumentException("wrong exact signature carrier index");
            var source=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();
            if(!"origins/stage33-signature-native-carriers/1".equals(source.get("schema").getAsString())||!RECIPES.equals(source.get("recipeSource").getAsString())||source.get("nativeIssuance").getAsBoolean())throw new IllegalArgumentException("unreviewed signature carrier authority");
            var out=new TreeMap<String,Definition>();var models=new HashSet<Integer>();int eligible=0;
            for(var entry:source.getAsJsonArray("rows")){
                var r=entry.getAsJsonObject();String item=text(r,"identity"),label=text(r,"label"),family=text(r,"family"),species=text(r,"species"),role=text(r,"role"),slot=text(r,"slot"),carrier=text(r,"carrier");
                int model=r.get("model").isJsonNull()?0:r.get("model").getAsInt();boolean allow=r.get("detachedEligible").getAsBoolean();
                if(!item.matches("origins_signature:f[0-9]{3}/[a-z0-9_]{1,56}")||!family.matches("F00[1-9]|F0[1-8][0-9]|F090")||
                    !item.startsWith("origins_signature:"+family.toLowerCase(Locale.ROOT)+"/")||!species.matches("cobblemon:[a-z0-9_]{1,48}")||
                    label==null||label.length()>70||(!ROLES.contains(role)&&!"Guardian".equals(role))||
                    (slot==null?carrier!=null||model!=0||allow:!CARRIERS.containsKey(slot)||!CARRIERS.get(slot).equals(carrier)||model<660000||model>666000||!models.add(model))||
                    (allow&&!ROLES.contains(role)))throw new IllegalArgumentException("unreviewed signature descriptor");
                if(allow)eligible++;if(out.putIfAbsent(item,new Definition(item,label,family,species,role,slot,carrier,model,allow))!=null)throw new IllegalArgumentException("duplicate signature");
            }
            if(out.size()!=106||models.size()!=102||eligible!=79)throw new IllegalArgumentException("unexpected exact carrier roster");
            rows=Map.copyOf(out);
        }
        Set<String> identities(){return rows.keySet();}
        boolean eligible(String id){var a=rows.get(id);return a!=null&&a.eligible;}
    }
    private static String text(JsonObject r,String key){return r.get(key).isJsonNull()?null:r.get(key).getAsString();}
    private static boolean uuid(UUID u){return u!=null&&(u.getLeastSignificantBits()!=0||u.getMostSignificantBits()!=0);}
    static class_1799 detached(Index i,String identity,UUID owner,UUID serial,int grade,long epoch){
        if(i==null||identity==null||!uuid(owner)||!uuid(serial)||owner.equals(serial)||grade<1||grade>3||epoch<1)return null;
        var d=i.rows.get(identity);if(d==null||!d.eligible)return null;
        var nativeItem=class_7923.field_41178.method_10223(class_2960.method_60654(d.carrier));
        if(nativeItem==null||!d.carrier.equals(class_7923.field_41178.method_10221(nativeItem).toString()))return null;
        var item=new class_1799(nativeItem,1);
        item.method_57379(class_9334.field_50071,1);
        item.method_57379(class_9334.field_49637,new class_9280(d.model));
        item.method_57379(class_9334.field_50239,class_2561.method_43470(d.label));
        item.method_57379(class_9334.field_49636,new class_9285(List.of(),false));
        if(item.method_7936()>0)item.method_57379(class_9334.field_49630,new class_9300(false));
        var n=new class_2487();n.method_10569("schema",2);n.method_25927("owner",owner);n.method_25927("instance",serial);
        n.method_10582("item",d.item);n.method_10582("slot",d.slot);n.method_10582("family",d.family);n.method_10582("species",d.species);
        n.method_10569("grade",grade);n.method_10544("custody_epoch",epoch);
        var root=new class_2487();root.method_10566("origins_equipment",n);
        item.method_57379(class_9334.field_49628,class_9279.method_57456(root));
        return Stage33GearSlotProjection.identity(item)==null?null:item;
    }
    static boolean mounted(){return false;}
}
