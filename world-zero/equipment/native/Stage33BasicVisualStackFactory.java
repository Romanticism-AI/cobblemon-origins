package origins.equipment;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.serialization.JsonOps;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.class_1799;
import net.minecraft.class_2960;
import net.minecraft.class_5321;
import net.minecraft.class_6880;
import net.minecraft.class_7225;
import net.minecraft.class_7924;
import net.minecraft.class_8053;
import net.minecraft.class_8054;
import net.minecraft.class_8056;
import net.minecraft.class_9280;
import net.minecraft.class_9282;
import net.minecraft.class_9334;

/** OFF exact optional visual ItemStack factory. Requires independent per-title pack/registry proof.
 *  Neither this class nor synthetic test witnesses provide any live client admission or issuance. */
final class Stage33BasicVisualStackFactory {
    static final String INDEX="601f5b636d2ca7e01432b31f5675c71e67d5096d90da38ed42140e6e0ca86e7e";
    static final String ITEM_PACK="c7f274938fd3aa415310aa92d66f08516b3349ccaf2adbefde101f792770e4c8";
    static final String WEAR_RESOURCE="c836abe3109029455fef7456f993102927879ce8e58e605f8a37e2b15a206991";
    static final String WEAR_DATA="2d6d3a18a11e72f668b741191c9820fc6a50866343b69ebc7dbc2351eac72fad";
    static final String PROFILE="origins/stage33-basic-visual-stack/2";
    private static final Set<String> ARMOR=Set.of("head","chest","legs","feet");
    private record Wear(int rgb,String pattern,String material){}
    private record Row(String carrier,String slot,int tier,int code,String model,String blockingModel,Wear wear){}
    private final Stage33BasicNativeGear.Index basic;
    private final Map<String,Row> rows;
    private final Map<String,JsonObject> patterns,materials;
    private static String sha(byte[] raw)throws Exception{return raw==null?"":HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));}
    private static Map<String,JsonObject> objects(JsonObject j){
        var out=new TreeMap<String,JsonObject>();j.entrySet().forEach(e->out.put(e.getKey(),e.getValue().getAsJsonObject().deepCopy()));return Collections.unmodifiableMap(out);
    }
    Stage33BasicVisualStackFactory(byte[] raw,Stage33BasicNativeGear.Index basic,byte[] itemPack,byte[] resourcePack,byte[] dataPack)throws Exception{
        if(basic==null||!INDEX.equals(sha(raw))||!ITEM_PACK.equals(sha(itemPack))||!WEAR_RESOURCE.equals(sha(resourcePack))||!WEAR_DATA.equals(sha(dataPack)))throw new IllegalArgumentException("wrong exact visual-stack review inputs");
        var j=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();
        if(!"origins/stage33-basic-visual-stack-index/2".equals(j.get("schema").getAsString())||!Stage33BasicNativeGear.INDEX.equals(j.get("basicIndexSHA256").getAsString())||
            !ITEM_PACK.equals(j.get("itemPackSHA256").getAsString())||!WEAR_RESOURCE.equals(j.get("wearableResourcePackSHA256").getAsString())||!WEAR_DATA.equals(j.get("wearableDataPackSHA256").getAsString())||
            j.get("nativeIssuance").getAsBoolean()||j.get("mountAuthorized").getAsBoolean())throw new IllegalArgumentException("wrong OFF visual-stack scope");
        this.basic=basic;patterns=objects(j.getAsJsonObject("patterns"));materials=objects(j.getAsJsonObject("materials"));
        if(patterns.size()!=9||materials.size()!=5)throw new IllegalArgumentException("incomplete exact trim registry proposals");
        var ids=new ArrayList<>(basic.identities());Collections.sort(ids);var out=new TreeMap<String,Row>();var selectors=new HashSet<Integer>();int armor=0;
        for(var e:j.getAsJsonArray("rows")){
            var r=e.getAsJsonObject();String id=r.get("identity").getAsString(),carrier=r.get("carrier").getAsString(),slot=r.get("slot").getAsString(),model=r.get("modelSHA256").getAsString();
            String blocking=r.get("blockingModelSHA256").isJsonNull()?null:r.get("blockingModelSHA256").getAsString();
            int i=Collections.binarySearch(ids,id),tier=r.get("tier").getAsInt(),code=r.get("code").getAsInt();
            if(i<0||code!=670000+2*i||!basic.exactCarrier(id,carrier,slot,tier)||!model.matches("[a-f0-9]{64}")||!selectors.add(code)||!selectors.add(code+1)||
                ("shield".equals(slot)?blocking==null||!blocking.matches("[a-f0-9]{64}"):blocking!=null))throw new IllegalArgumentException("invalid exact visual descriptor");
            Wear wear=null;
            if(!r.get("wear").isJsonNull()){
                var w=r.getAsJsonObject("wear");int rgb=w.get("rgb").getAsInt();String p=w.get("pattern").getAsString(),m=w.get("material").getAsString();
                if(!ARMOR.contains(slot)||rgb<0||rgb>0xffffff||!patterns.containsKey(p)||!materials.containsKey(m))throw new IllegalArgumentException("invalid wearable descriptor");
                wear=new Wear(rgb,p,m);armor++;
            }else if(ARMOR.contains(slot))throw new IllegalArgumentException("missing wearable descriptor");
            if(out.putIfAbsent(id,new Row(carrier,slot,tier,code,model,blocking,wear))!=null)throw new IllegalArgumentException("duplicate visual identity");
        }
        if(!out.keySet().equals(basic.identities())||out.size()!=126||armor!=36)throw new IllegalArgumentException("incomplete exact visual roster");
        rows=Map.copyOf(out);
    }
    Set<String> identities(){return rows.keySet();}
    /** Must come from independently authenticated host/pack-admission/title authority, never from ItemStack NBT.
     * Exact session, canonical identity and custody revision are mandatory; source does not supply a live implementation. */
    record Witness(UUID owner,UUID session,UUID serial,String item,long epoch,long registryRevision,
                   class_7225.class_7874 lookup,String profile,String itemPack,String wearableResource,String wearableData,
                   boolean nativeAuthenticated,boolean resourcesAccepted,boolean registryDataMounted,boolean titleAppearanceApproved){}
    interface IndependentProof { Witness current(UUID owner,UUID session,UUID serial,String item,long epoch); }
    static final class Seat{
        private final Stage33BasicVisualStackFactory factory;
        private final UUID owner,session;
        private final long registryRevision;
        private final class_7225.class_7874 lookup;
        private final IndependentProof proof;
        private final Map<String,class_6880<class_8056>> patterns;
        private final Map<String,class_6880<class_8054>> materials;
        private Seat(Stage33BasicVisualStackFactory factory,UUID owner,UUID session,long revision,class_7225.class_7874 lookup,IndependentProof proof,
                     Map<String,class_6880<class_8056>> patterns,Map<String,class_6880<class_8054>> materials){
            this.factory=factory;this.owner=owner;this.session=session;registryRevision=revision;this.lookup=lookup;this.proof=proof;this.patterns=patterns;this.materials=materials;
        }
        boolean accepts(Stage33BasicNativeGear.Index basic){return factory.basic==basic;}
        boolean matches(UUID owner,UUID session,class_7225.class_7874 lookup){return this.owner.equals(owner)&&this.session.equals(session)&&this.lookup==lookup;}
        class_1799 expected(Stage33BasicNativeGear.Index basic,String item,UUID owner,UUID serial,int grade,long epoch,SecretKey key){
            return accepts(basic)?factory.detached(this,item,owner,serial,grade,epoch,key):null;
        }
    }
    private static boolean uuid(UUID u){return u!=null&&!new UUID(0,0).equals(u);}
    /** Resolve all nine registered custom patterns and five selected stock materials against exact codec values.
     * No registration/mount is attempted; registry provider must be independently pinned by current host evidence. */
    Seat open(UUID owner,UUID session,long registryRevision,class_7225.class_7874 lookup,IndependentProof proof){
        if(!uuid(owner)||!uuid(session)||owner.equals(session)||registryRevision<1||lookup==null||proof==null)return null;
        var pp=new TreeMap<String,class_6880<class_8056>>();var mm=new TreeMap<String,class_6880<class_8054>>();
        try{
            var ops=lookup.method_57093(JsonOps.INSTANCE);
            var pr=lookup.method_46762(class_7924.field_42082);var mr=lookup.method_46762(class_7924.field_42083);
            for(var e:patterns.entrySet()){
                var k=class_5321.method_29179(class_7924.field_42082,class_2960.method_60654(e.getKey()));
                var nativeEntry=pr.method_46746(k).orElse(null);
                if(nativeEntry==null||!nativeEntry.method_40225(k)||!nativeEntry.method_40227())return null;
                var exact=class_8056.field_42014.parse(ops,e.getValue()).result().orElse(null);
                if(exact==null||!exact.equals(nativeEntry.comp_349()))return null;
                pp.put(e.getKey(),nativeEntry);
            }
            for(var e:materials.entrySet()){
                var k=class_5321.method_29179(class_7924.field_42083,class_2960.method_60654(e.getKey()));
                var nativeEntry=mr.method_46746(k).orElse(null);
                if(nativeEntry==null||!nativeEntry.method_40225(k)||!nativeEntry.method_40227())return null;
                var exact=class_8054.field_42002.parse(ops,e.getValue()).result().orElse(null);
                if(exact==null||!exact.equals(nativeEntry.comp_349()))return null;
                mm.put(e.getKey(),nativeEntry);
            }
        }catch(RuntimeException refused){return null;}
        return new Seat(this,owner,session,registryRevision,lookup,proof,Map.copyOf(pp),Map.copyOf(mm));
    }
    private boolean authorized(Seat s,String item,UUID owner,UUID serial,long epoch){
        if(s==null||s.factory!=this||!uuid(owner)||!uuid(serial)||!owner.equals(s.owner)||item==null||epoch<1)return false;
        try{
            var w=s.proof.current(owner,s.session,serial,item,epoch);
            return w!=null&&owner.equals(w.owner)&&s.session.equals(w.session)&&serial.equals(w.serial)&&item.equals(w.item)&&epoch==w.epoch&&
                s.registryRevision==w.registryRevision&&s.lookup==w.lookup&&PROFILE.equals(w.profile)&&ITEM_PACK.equals(w.itemPack)&&WEAR_RESOURCE.equals(w.wearableResource)&&WEAR_DATA.equals(w.wearableData)&&
                w.nativeAuthenticated&&w.resourcesAccepted&&w.registryDataMounted&&w.titleAppearanceApproved;
        }catch(RuntimeException refused){return false;}
    }
    class_1799 detached(Seat s,String item,UUID owner,UUID serial,int grade,long epoch,SecretKey key){
        var row=item==null?null:rows.get(item);
        if(row==null||!authorized(s,item,owner,serial,epoch))return null;
        var stack=Stage33BasicNativeGear.detached(basic,item,owner,serial,grade,epoch,key);if(stack==null)return null;
        stack.method_57379(class_9334.field_49637,new class_9280(row.code));
        if(row.wear!=null){
            var p=s.patterns.get(row.wear.pattern);var m=s.materials.get(row.wear.material);
            if(p==null||m==null)return null;
            stack.method_57379(class_9334.field_49644,new class_9282(row.wear.rgb,false));
            stack.method_57379(class_9334.field_49607,new class_8053(m,p,false));
        }
        return Stage33GearSlotProjection.identity(stack)==null?null:stack;
    }
    boolean exact(Seat seat,class_1799 actual,SecretKey key){
        var id=Stage33GearSlotProjection.identity(actual);if(id==null||id.family()!=null)return false;
        var expected=detached(seat,id.item(),id.owner(),id.instance(),id.grade(),id.epoch(),key);
        return expected!=null&&class_1799.method_31577(expected,actual);
    }
    static boolean mounted(){return false;}
}
