package origins.equipment;

import com.google.gson.*;
import com.mojang.serialization.JsonOps;
import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.ZipInputStream;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2960;
import net.minecraft.class_5321;
import net.minecraft.class_6880;
import net.minecraft.class_7225;
import net.minecraft.class_7924;
import net.minecraft.class_8053;
import net.minecraft.class_8054;
import net.minecraft.class_8056;
import net.minecraft.class_9279;
import net.minecraft.class_9282;
import net.minecraft.class_9334;

/** Separate combined-signature visual definition (OFF). Existing detached title shape, role and
 *  custody remain authoritative. No acquisition, migration, issue writer, Guardian seat or mount. */
final class Stage33CompleteSignatureVisualFactory {
    private static final String PILOT="2261fdd85142944a86c70bdad3aa649113f8ff0f557adfbcce20a3418c27de0a";
    static final String PROFILE="origins/stage33-complete-signature-visual-stack/1";
    private static final String TRACK="origins_signature:f028/trackplate_greaves",ORE="origins_signature:f033/riveted_oreguard";
    private final Stage33SignatureNativeFactory.Index index;
    private final Set<String> selected;
    private final Map<String,JsonObject> patterns,materials;
    private final String trackPattern,trackMaterial;
    private final int trackRgb;
    private static String sha(byte[] raw)throws Exception{return raw==null?"":HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));}
    private static JsonObject object(byte[] raw){return JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();}
    private static Map<String,JsonObject> objects(JsonObject j){var out=new TreeMap<String,JsonObject>();j.entrySet().forEach(e->out.put(e.getKey(),e.getValue().getAsJsonObject().deepCopy()));return Map.copyOf(out);}
    private static JsonObject member(byte[] archive,String path)throws Exception{
        JsonObject result=null;try(var zip=new ZipInputStream(new ByteArrayInputStream(archive))){for(var e=zip.getNextEntry();e!=null;e=zip.getNextEntry())if(e.getName().equals(path)){if(result!=null)throw new IllegalArgumentException("duplicate review path");result=object(zip.readAllBytes());}}
        if(result==null)throw new IllegalArgumentException("missing exact visual review path");return result;
    }
    Stage33CompleteSignatureVisualFactory(byte[] signatureIndex,byte[] basicVisualIndex,byte[] combinedResource,byte[] combinedData,byte[] pilot)throws Exception{
        if(!Stage33SignatureNativeFactory.INDEX.equals(sha(signatureIndex))||!Stage33BasicVisualStackFactory.INDEX.equals(sha(basicVisualIndex))||!Stage33BasicVisualStackFactory.COMPLETE_RESOURCE.equals(sha(combinedResource))||!Stage33BasicVisualStackFactory.COMPLETE_DATA.equals(sha(combinedData))||!PILOT.equals(sha(pilot)))throw new IllegalArgumentException("wrong exact combined signature inputs");
        index=new Stage33SignatureNativeFactory.Index(signatureIndex);var exact=object(signatureIndex);var basic=object(basicVisualIndex);var manifest=member(combinedResource,"origins-stage33-signature-native-review.json");
        if(!Stage33SignatureNativeFactory.INDEX.equals(manifest.get("nativeCarrierIndexSHA256").getAsString())||manifest.get("mounted").getAsBoolean()||manifest.get("nativeIssuance").getAsBoolean())throw new IllegalArgumentException("wrong visual authority scope");
        var all=new TreeMap<String,JsonObject>();for(var e:exact.getAsJsonArray("rows")){var r=e.getAsJsonObject();all.put(r.get("identity").getAsString(),r);}
        var eligible=new TreeSet<String>();int visuals=0;var seen=new HashSet<String>();
        for(var e:manifest.getAsJsonArray("items")){
            var r=e.getAsJsonObject();String id=r.get("identity").getAsString();var d=all.get(id);
            if(d==null||!seen.add(id)||!d.get("label").equals(r.get("label"))||!d.get("carrier").equals(r.get("carrier"))||!d.get("model").equals(r.get("code"))||d.get("detachedEligible").getAsBoolean()!=r.get("historicalDetachedEligible").getAsBoolean()||r.get("approvedForIssue").getAsBoolean())throw new IllegalArgumentException("wrong exact signature visual identity");
            boolean chosen=r.get("selected").getAsBoolean();if(chosen)visuals++;if(index.eligible(id)){if(!chosen)throw new IllegalArgumentException("eligible carrier lacks reviewed art");eligible.add(id);}
        }
        if(!seen.equals(index.identities())||eligible.size()!=79||visuals!=97||!eligible.contains(TRACK)||eligible.contains(ORE))throw new IllegalArgumentException("wrong exact signature visual roster");selected=Set.copyOf(eligible);
        var pilotProof=member(pilot,"Review-Only.json");var cp=pilotProof.getAsJsonObject("armorComponentProposals");var track=cp.getAsJsonObject(TRACK);var ore=cp.getAsJsonObject(ORE);
        if(!pilotProof.get("nativeCarrierIndexSHA256").getAsString().equals(Stage33SignatureNativeFactory.INDEX)||pilotProof.get("mounted").getAsBoolean()||track.get("approvedForIssue").getAsBoolean()||ore.get("historicalDetachedEligible").getAsBoolean()||!track.get("existingModel").equals(all.get(TRACK).get("model"))||!track.get("nativeCarrierProposal").equals(all.get(TRACK).get("carrier")))throw new IllegalArgumentException("wrong exact pilot custody/visual source");
        var t=track.getAsJsonObject("trim");trackPattern=t.get("pattern").getAsString();trackMaterial=t.get("material").getAsString();trackRgb=track.getAsJsonObject("dyed_color").get("rgb").getAsInt();
        var expected=objects(basic.getAsJsonObject("patterns"));materials=objects(basic.getAsJsonObject("materials"));var pp=new TreeMap<String,JsonObject>();
        try(var zip=new ZipInputStream(new ByteArrayInputStream(combinedData))){for(var entry=zip.getNextEntry();entry!=null;entry=zip.getNextEntry()){
            String n=entry.getName();if(!n.matches("data/(origins_wear|origins_signature_wear)/trim_pattern/[a-z0-9_]+\\.json"))continue;String[] p=n.split("/");String id=p[1]+":"+p[3].substring(0,p[3].length()-5);var d=object(zip.readAllBytes());if(!id.equals(d.get("asset_id").getAsString())||pp.putIfAbsent(id,d)!=null)throw new IllegalArgumentException("wrong registered combined pattern identity");
        }}
        if(pp.size()!=11||expected.size()!=9||materials.size()!=5||!pp.keySet().containsAll(Set.of(trackPattern,ore.getAsJsonObject("trim").get("pattern").getAsString()))||!materials.containsKey(trackMaterial)||!expected.entrySet().stream().allMatch(e->e.getValue().equals(pp.get(e.getKey()))))throw new IllegalArgumentException("incomplete exact combined wearable registry");patterns=Map.copyOf(pp);
    }
    Set<String> eligible(){return selected;}
    private static boolean uuid(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    static final class Seat{
        private final Stage33CompleteSignatureVisualFactory factory;private final UUID owner,session;private final long revision;private final class_7225.class_7874 lookup;
        private final Stage33CompleteVisualAuthority.Proof proof;private final Stage33CompleteVisualAuthority.Keys keys;
        private final class_6880<class_8056> trackPattern;private final class_6880<class_8054> trackMaterial;
        private Seat(Stage33CompleteSignatureVisualFactory f,UUID owner,UUID session,long revision,class_7225.class_7874 lookup,Stage33CompleteVisualAuthority.Proof proof,Stage33CompleteVisualAuthority.Keys keys,class_6880<class_8056> p,class_6880<class_8054> m){this.factory=f;this.owner=owner;this.session=session;this.revision=revision;this.lookup=lookup;this.proof=proof;this.keys=keys;trackPattern=p;trackMaterial=m;}
        boolean matches(UUID owner,UUID session,class_7225.class_7874 lookup){return this.owner.equals(owner)&&this.session.equals(session)&&this.lookup==lookup;}
        class_1799 expected(String item,UUID owner,UUID serial,int grade,long epoch){return factory.detached(this,item,owner,serial,grade,epoch);}
    }
    Seat open(UUID owner,UUID session,long revision,class_7225.class_7874 lookup,Stage33CompleteVisualAuthority.Proof proof,Stage33CompleteVisualAuthority.Keys keys){
        if(!uuid(owner)||!uuid(session)||owner.equals(session)||revision<1||lookup==null||proof==null||keys==null||!keys.valid())return null;
        class_6880<class_8056> p=null;class_6880<class_8054> m=null;
        try{var ops=lookup.method_57093(JsonOps.INSTANCE);var pr=lookup.method_46762(class_7924.field_42082);var mr=lookup.method_46762(class_7924.field_42083);
            for(var e:patterns.entrySet()){
                var k=class_5321.method_29179(class_7924.field_42082,class_2960.method_60654(e.getKey()));var v=pr.method_46746(k).orElse(null);var exact=class_8056.field_42014.parse(ops,e.getValue()).result().orElse(null);
                if(v==null||!v.method_40225(k)||!v.method_40227()||exact==null||!exact.equals(v.comp_349()))return null;if(e.getKey().equals(trackPattern))p=v;
            }
            for(var e:materials.entrySet()){
                var k=class_5321.method_29179(class_7924.field_42083,class_2960.method_60654(e.getKey()));var v=mr.method_46746(k).orElse(null);var exact=class_8054.field_42002.parse(ops,e.getValue()).result().orElse(null);
                if(v==null||!v.method_40225(k)||!v.method_40227()||exact==null||!exact.equals(v.comp_349()))return null;if(e.getKey().equals(trackMaterial))m=v;
            }
        }catch(RuntimeException refused){return null;}
        return p==null||m==null?null:new Seat(this,owner,session,revision,lookup,proof,keys,p,m);
    }
    private boolean authorized(Seat s,String item,UUID owner,UUID serial,int grade,long epoch){
        if(s==null||s.factory!=this||!uuid(owner)||!uuid(serial)||!owner.equals(s.owner)||!selected.contains(item)||grade<1||grade>3||TRACK.equals(item)&&grade!=1||epoch<1)return false;
        try{var w=Stage33CompleteVisualAuthority.verified(s.keys,s.proof.current(owner,s.session,serial,item,grade,epoch),grade);
            return w!=null&&owner.equals(w.owner())&&s.session.equals(w.session())&&serial.equals(w.serial())&&item.equals(w.item())&&epoch==w.epoch()&&s.revision==w.registryRevision()&&s.lookup==w.lookup()&&PROFILE.equals(w.profile())&&Stage33BasicVisualStackFactory.COMPLETE_RESOURCE.equals(w.itemPack())&&Stage33BasicVisualStackFactory.COMPLETE_RESOURCE.equals(w.wearableResource())&&Stage33BasicVisualStackFactory.COMPLETE_DATA.equals(w.wearableData())&&w.nativeAuthenticated()&&w.resourcesAccepted()&&w.registryDataMounted()&&w.titleAppearanceApproved();
        }catch(RuntimeException refused){return false;}
    }
    class_1799 detached(Seat s,String item,UUID owner,UUID serial,int grade,long epoch){
        if(item==null||!authorized(s,item,owner,serial,grade,epoch))return null;var stack=Stage33SignatureNativeFactory.detached(index,item,owner,serial,grade,epoch);if(stack==null)return null;
        if(TRACK.equals(item)){stack.method_57379(class_9334.field_49644,new class_9282(trackRgb,false));stack.method_57379(class_9334.field_49607,new class_8053(s.trackMaterial,s.trackPattern,false));}
        var data=stack.method_57824(class_9334.field_49628);if(data==null)return null;var root=data.method_57461();var mark=new class_2487();mark.method_10582("profile",PROFILE);mark.method_10582("resource_sha256",Stage33BasicVisualStackFactory.COMPLETE_RESOURCE);mark.method_10582("data_sha256",Stage33BasicVisualStackFactory.COMPLETE_DATA);mark.method_10582("wear_surface",TRACK.equals(item)?"pilot_outer_trim":"stock_no_new_worn_pattern");root.method_10566("origins_visual_review",mark);stack.method_57379(class_9334.field_49628,class_9279.method_57456(root));
        return Stage33GearSlotProjection.identity(stack)==null?null:stack;
    }
    boolean exact(Seat seat,class_1799 actual){var id=Stage33GearSlotProjection.identity(actual);if(id==null||id.family()==null)return false;var expected=detached(seat,id.item(),id.owner(),id.instance(),id.grade(),id.epoch());return expected!=null&&class_1799.method_31577(expected,actual);}
    static boolean mounted(){return false;}
}
