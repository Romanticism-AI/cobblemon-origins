package origins.equipment;
import com.google.gson.Gson;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2509;
import net.minecraft.class_7225;

/** Actual basic craft conservation receipt. Material debit and unique output in same native player data. */
final class Stage33BasicCraftReceipt {
    static final String ID="origins:stage33_basic_gear_craft_v1";
    record Detail(String item,String realm,String profession,int rank,int requestedGrade,int actualGrade,int outputSlot,UUID serial,long tick,long revision,String before,String after,String recipeIndex,String outputFingerprint){}
    record Mark(Stage33GearOperationReceipt.Scope scope,Detail detail){}
    record Projection(Stage33GearSlotProjection.Snapshot expected,class_1799 output,int outputSlot,int grade){}
    static boolean valid(Mark m){
        if(m==null||m.scope==null||m.detail==null)return false;var s=m.scope;var d=m.detail;
        var ids=Arrays.asList(s.owner(),s.session(),s.world(),s.deployment(),s.nonce(),d.serial);
        return ids.stream().allMatch(Stage33GearOperationReceipt::uuid)&&new HashSet<>(ids).size()==6&&Stage33GearOperationReceipt.STAGE.equals(s.stage())&&
            Stage33GearOperationReceipt.GEOMETRY.equals(s.geometry())&&d.item!=null&&d.item.matches("origins_equipment:(articuno|zapdos|moltres)/[a-z0-9_]{1,64}")&&
            d.realm!=null&&Set.of("Articuno","Zapdos","Moltres").contains(d.realm)&&d.item.startsWith("origins_equipment:"+d.realm.toLowerCase(Locale.ROOT)+"/")&&
            d.profession!=null&&Set.of("Artisan","Blacksmith").contains(d.profession)&&d.rank>=1&&d.rank<=3&&d.requestedGrade>=1&&d.actualGrade>=d.requestedGrade&&d.actualGrade<=d.rank&&
            d.outputSlot>=0&&d.outputSlot<36&&d.tick>=0&&d.revision>=1&&Stage33GearOperationReceipt.hash(d.before)&&Stage33GearOperationReceipt.hash(d.after)&&
            !d.before.equals(d.after)&&Stage33BasicCraftProjection.INDEX.equals(d.recipeIndex)&&Stage33GearOperationReceipt.hash(d.outputFingerprint);
    }
    static final Codec<Detail> DETAIL=RecordCodecBuilder.create(x->x.group(
        Codec.STRING.fieldOf("item").forGetter(Detail::item),Codec.STRING.fieldOf("realm").forGetter(Detail::realm),Codec.STRING.fieldOf("profession").forGetter(Detail::profession),
        Codec.INT.fieldOf("rank").forGetter(Detail::rank),Codec.INT.fieldOf("requested_grade").forGetter(Detail::requestedGrade),Codec.INT.fieldOf("actual_grade").forGetter(Detail::actualGrade),
        Codec.INT.fieldOf("output_slot").forGetter(Detail::outputSlot),Stage33GearOperationReceipt.UUID_CODEC.fieldOf("serial").forGetter(Detail::serial),
        Codec.LONG.fieldOf("tick").forGetter(Detail::tick),Codec.LONG.fieldOf("revision").forGetter(Detail::revision),Codec.STRING.fieldOf("before").forGetter(Detail::before),
        Codec.STRING.fieldOf("after").forGetter(Detail::after),Codec.STRING.fieldOf("recipe_index").forGetter(Detail::recipeIndex),Codec.STRING.fieldOf("output_fingerprint").forGetter(Detail::outputFingerprint)).apply(x,Detail::new));
    static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(Stage33GearOperationReceipt.SCOPE.fieldOf("scope").forGetter(Mark::scope),DETAIL.fieldOf("detail").forGetter(Mark::detail)).apply(x,Mark::new))
        .validate(m->valid(m)?DataResult.success(m):DataResult.error(()->"invalid native basic gear craft"));
    static boolean previous(Mark prior,Mark next){
        if(!valid(next))return false;if(prior==null)return next.detail.revision==1;
        return valid(prior)&&prior.scope.owner().equals(next.scope.owner())&&prior.scope.world().equals(next.scope.world())&&prior.scope.deployment().equals(next.scope.deployment())&&
            !prior.scope.nonce().equals(next.scope.nonce())&&!prior.detail.serial.equals(next.detail.serial)&&prior.detail.revision<Long.MAX_VALUE&&prior.detail.revision+1==next.detail.revision&&prior.detail.tick<=next.detail.tick;
    }
    static Projection project(Mark m,Stage33GearSlotProjection.Snapshot before,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,class_7225.class_7874 registry,SecretKey quality){
        return projectInternal(m,before,recipes,gear,registry,quality,null);
    }
    /** Explicit separate projection only; legacy writer continues calling plain project. Native title fingerprint must
     * match issued visual output (including trim/CMD), not a plain output or an unrelated visual profile. */
    static Projection projectVisual(Mark m,Stage33GearSlotProjection.Snapshot before,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,class_7225.class_7874 registry,SecretKey quality,Stage33BasicVisualStackFactory.Seat visuals){
        if(!valid(m)||visuals==null||!visuals.accepts(gear)||!visuals.matches(m.scope.owner(),m.scope.session(),registry))return null;
        return projectInternal(m,before,recipes,gear,registry,quality,visuals);
    }
    private static Projection projectInternal(Mark m,Stage33GearSlotProjection.Snapshot before,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,class_7225.class_7874 registry,SecretKey quality,Stage33BasicVisualStackFactory.Seat visuals){
        if(!valid(m)||before==null||!m.scope.owner().equals(before.owner())||!m.detail.before.equals(Stage33GearOperationReceipt.digest(before,registry)))return null;
        var d=m.detail;var q=new Stage33BasicCraftProjection.Request(m.scope.owner(),d.serial,d.item,d.realm,d.profession,d.rank,d.requestedGrade);
        var p=visuals==null?Stage33BasicCraftProjection.project(recipes,gear,q,before,quality):Stage33BasicCraftProjection.projectVisual(recipes,gear,q,before,quality,visuals);
        if(p==null||p.outputSlot()!=d.outputSlot||p.grade()!=d.actualGrade||!d.outputFingerprint.equals(Stage33GearOperationReceipt.itemDigest(p.output(),registry)))return null;
        var expected=new Stage33GearSlotProjection.Snapshot(before.owner(),before.selected(),p.inventory(),before.virtual());
        return d.after.equals(Stage33GearOperationReceipt.digest(expected,registry))?new Projection(expected,p.output(),p.outputSlot(),p.grade()):null;
    }
    static Mark read(class_2487 root,class_7225.class_7874 reg){
        if(root==null||reg==null||!root.method_10573("fabric:attachments",10))return null;
        var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))return null;
        var record=holder.method_10562(ID);if(!record.method_10541().equals(Set.of("scope","detail"))||!record.method_10573("scope",10)||!record.method_10573("detail",10))return null;
        var s=record.method_10562("scope");var d=record.method_10562("detail");
        var sk=Set.of("owner","session","world","deployment","nonce","stage","geometry");
        if(!s.method_10541().equals(sk)||!d.method_10541().equals(Set.of("item","realm","profession","rank","requested_grade","actual_grade","output_slot","serial","tick","revision","before","after","recipe_index","output_fingerprint")))return null;
        for(var k:sk)if(!s.method_10573(k,8))return null;
        for(var k:List.of("item","realm","profession","serial","before","after","recipe_index","output_fingerprint"))if(!d.method_10573(k,8))return null;
        for(var k:List.of("rank","requested_grade","actual_grade","output_slot"))if(!d.method_10573(k,3))return null;
        for(var k:List.of("tick","revision"))if(!d.method_10573(k,4))return null;
        try{return CODEC.parse(reg.method_57093(class_2509.field_11560),record).getOrThrow();}catch(RuntimeException|LinkageError refused){return null;}
    }
    static boolean readback(Mark mark,class_2487 root,Projection expected,class_7225.class_7874 reg){
        if(!valid(mark)||expected==null||!mark.equals(read(root,reg)))return false;
        var actual=Stage33GearSavedProjection.read(root,mark.scope.owner(),reg);
        if(actual==null||!Stage33GearSavedProjection.same(expected.expected,actual)||!mark.detail.after.equals(Stage33GearOperationReceipt.digest(actual,reg)))return false;
        return class_1799.method_31577(actual.stack(mark.detail.outputSlot),expected.output)&&mark.detail.outputFingerprint.equals(Stage33GearOperationReceipt.itemDigest(actual.stack(mark.detail.outputSlot),reg));
    }
    static byte[] canonical(Mark m,String fileSha){
        if(!valid(m)||fileSha!=null&&!Stage33GearOperationReceipt.hash(fileSha))throw new IllegalArgumentException("invalid basic craft evidence");
        var s=m.scope;var d=m.detail;var fields=new TreeMap<String,Object>();fields.put("schema","origins/stage33-basic-craft/1");
        fields.put("owner",s.owner().toString());fields.put("session",s.session().toString());fields.put("world",s.world().toString());fields.put("deployment",s.deployment().toString());fields.put("nonce",s.nonce().toString());
        fields.put("stage",s.stage());fields.put("geometry",s.geometry());fields.put("item",d.item);fields.put("realm",d.realm);fields.put("profession",d.profession);fields.put("rank",d.rank);fields.put("requestedGrade",d.requestedGrade);
        fields.put("actualGrade",d.actualGrade);fields.put("outputSlot",d.outputSlot);fields.put("serial",d.serial.toString());fields.put("tick",d.tick);fields.put("revision",d.revision);fields.put("before",d.before);fields.put("after",d.after);fields.put("recipeIndex",d.recipeIndex);fields.put("outputFingerprint",d.outputFingerprint);
        if(fileSha!=null)fields.put("nativeFileSha",fileSha);return new Gson().toJson(fields).getBytes(StandardCharsets.US_ASCII);
    }
    static byte[] committedCanonical(Mark m,String fileSha,long committedTick){
        if(!Stage33GearOperationReceipt.hash(fileSha)||committedTick<m.detail.tick||committedTick-m.detail.tick>40)throw new IllegalArgumentException("invalid actual basic craft commit clock");
        var raw=new String(canonical(m,fileSha),StandardCharsets.US_ASCII);
        var json=com.google.gson.JsonParser.parseString(raw).getAsJsonObject();json.addProperty("committedTick",committedTick);
        var sorted=new TreeMap<String,com.google.gson.JsonElement>();json.entrySet().forEach(e->sorted.put(e.getKey(),e.getValue()));return new Gson().toJson(sorted).getBytes(StandardCharsets.US_ASCII);
    }
    static String planSha(Mark m){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(canonical(m,null)));}catch(Exception e){return null;}}
    private Stage33BasicCraftReceipt(){}
}
