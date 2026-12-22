package origins.equipment;

import com.google.gson.*;
import com.mojang.serialization.JsonOps;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.class_1799;
import net.minecraft.class_2509;
import net.minecraft.class_2522;
import net.minecraft.class_6903;
import net.minecraft.class_7225;

/** Actual native exact-slot lowest-grade debit, intact protected repair reserves and one unique basic output.
 * Detached only; no paid profession authority, XP grant or native writer is provisioned. */
final class Stage33BasicCraftProjection {
    static final String INDEX="a42ec6cd10ea0a1a8707e5c62734cae93219e494b44ef0bb7789616402e83147";
    record Recipe(String id,String realm,String profession,int tier,String frame,int frameCount,String common,int commonCount,Map<String,Integer> reserves){}
    record Request(UUID owner,UUID instance,String id,String realm,String profession,int rank,int requestedGrade){}
    record Result(class_1799[] inventory,int outputSlot,int grade,class_1799 output){
        Result{inventory=copy(inventory);output=output.method_7972();}
        @Override public class_1799[] inventory(){return copy(inventory);}
        @Override public class_1799 output(){return output.method_7972();}
    }
    static final class Index{
        private final Map<String,Recipe> recipes;private final Map<String,List<class_1799>> materials;private final Map<String,class_1799> common;
        Index(byte[] raw,class_7225.class_7874 registry)throws Exception{
            if(raw==null||registry==null||!INDEX.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw))))throw new IllegalArgumentException("wrong exact native basic craft index");
            var data=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();
            if(!"origins/stage33-basic-craft-native-index/1".equals(data.get("schema").getAsString())||data.get("nativeIssue").getAsBoolean())throw new IllegalArgumentException("not reviewed basic proposal");
            var nativeOps=registry.method_57093(class_2509.field_11560);var jsonOps=class_6903.method_46632(JsonOps.INSTANCE,registry);
            var materialMap=new TreeMap<String,List<class_1799>>();
            for(var e:data.getAsJsonObject("materials").entrySet()){
                var grades=new ArrayList<class_1799>();for(int q=1;q<=3;q++){
                    var unit=class_1799.field_24671.parse(nativeOps,class_2522.method_10718(e.getValue().getAsJsonObject().get(Integer.toString(q)).getAsString())).getOrThrow();
                    if(unit.method_7960()||unit.method_7947()!=1)throw new IllegalArgumentException("native material is not one unit");grades.add(unit);
                }
                materialMap.put(e.getKey(),List.copyOf(grades));
            }
            var commonMap=new TreeMap<String,class_1799>();
            for(var e:data.getAsJsonObject("common").entrySet()){
                var unit=class_1799.field_24671.parse(jsonOps,e.getValue()).getOrThrow();
                if(unit.method_7960()||unit.method_7947()!=1)throw new IllegalArgumentException("native common is not one unit");
                commonMap.put(e.getKey(),unit);
            }
            var out=new TreeMap<String,Recipe>();
            for(var e:data.getAsJsonArray("rows")){
                var d=e.getAsJsonObject();var reserves=new TreeMap<String,Integer>();
                d.getAsJsonObject("reserves").entrySet().forEach(x->reserves.put(x.getKey(),x.getValue().getAsInt()));
                var r=new Recipe(d.get("identity").getAsString(),d.get("realm").getAsString(),d.get("profession").getAsString(),
                    d.get("tier").getAsInt(),d.get("frame").getAsString(),d.get("frameCount").getAsInt(),d.get("common").getAsString(),d.get("commonCount").getAsInt(),Map.copyOf(reserves));
                if(!Set.of("Articuno","Zapdos","Moltres").contains(r.realm)||!Set.of("Artisan","Blacksmith").contains(r.profession)||
                    r.tier<1||r.tier>3||!materialMap.containsKey(r.frame)||!commonMap.containsKey(r.common)||r.frameCount<1||r.frameCount>16||
                    r.commonCount<1||r.commonCount>16||r.reserves.isEmpty()||r.reserves.entrySet().stream().anyMatch(x->!materialMap.containsKey(x.getKey().replace("_q1",""))||x.getValue()<1||x.getValue()>16)||
                    out.putIfAbsent(r.id,r)!=null)throw new IllegalArgumentException("invalid native recipe");
            }
            if(out.size()!=126)throw new IllegalArgumentException("incomplete exact basic recipe index");
            recipes=Map.copyOf(out);materials=Map.copyOf(materialMap);common=Map.copyOf(commonMap);
        }
        Set<String> ids(){return recipes.keySet();}
        Recipe recipe(String id){return recipes.get(id);}
        class_1799 template(String key,int q){return materials.get(key).get(q-1).method_7972();}
        class_1799 common(String key){return common.get(key).method_7972();}
    }
    private static class_1799[] copy(class_1799[] a){if(a==null||a.length!=41)throw new IllegalArgumentException("native inventory must contain 41 cells");return Arrays.stream(a).map(s->{if(s==null)throw new IllegalArgumentException("missing native inventory cell");return s.method_7972();}).toArray(class_1799[]::new);}
    private static boolean unit(class_1799 a,class_1799 b){
        if(a==null||a.method_7960()||b==null||b.method_7960()||a.method_7947()<1||a.method_7947()>a.method_7914())return false;
        var single=a.method_7972();single.method_7939(1);return class_1799.method_31577(single,b);
    }
    private static int debit(class_1799[] inv,class_1799 template,int n){
        for(int i=0;i<36&&n>0;i++)if(unit(inv[i],template)){
            int take=Math.min(inv[i].method_7947(),n);int left=inv[i].method_7947()-take;
            if(left==0)inv[i]=class_1799.field_8037;else inv[i].method_7939(left);n-=take;
        }
        return n;
    }
    private static int count(class_1799[] inv,class_1799 template){int n=0;for(int i=0;i<36;i++)if(unit(inv[i],template))n+=inv[i].method_7947();return n;}
    static Result project(Index index,Stage33BasicNativeGear.Index gear,Request q,Stage33GearSlotProjection.Snapshot before,SecretKey qualityKey){
        return projectInternal(index,gear,q,before,qualityKey,null);
    }
    /** Separate visual-only projection: same debit and reserve conservation, exact new title appearance proof. */
    static Result projectVisual(Index index,Stage33BasicNativeGear.Index gear,Request q,Stage33GearSlotProjection.Snapshot before,SecretKey qualityKey,Stage33BasicVisualStackFactory.Seat visuals){
        if(visuals==null||!visuals.accepts(gear))return null;
        return projectInternal(index,gear,q,before,qualityKey,visuals);
    }
    private static Result projectInternal(Index index,Stage33BasicNativeGear.Index gear,Request q,Stage33GearSlotProjection.Snapshot before,SecretKey qualityKey,Stage33BasicVisualStackFactory.Seat visuals){
        if(index==null||gear==null||q==null||before==null||q.owner==null||q.instance==null||!q.owner.equals(before.owner())||q.owner.equals(q.instance)||q.rank<1||q.rank>3||q.requestedGrade<1||q.requestedGrade>q.rank)return null;
        try{
            var r=index.recipes.get(q.id);if(r==null||!r.realm.equals(q.realm)||!r.profession.equals(q.profession)||q.rank<r.tier||q.requestedGrade<r.tier)return null;
            var result=new class_1799[41];for(int i=0;i<41;i++)result[i]=before.stack(i);
            var seen=new HashSet<UUID>();
            var all=new ArrayList<class_1799>(Arrays.asList(result));all.addAll(before.virtual().values());
            for(var s:all)if(Stage33GearSlotProjection.marked(s)){
                var identity=Stage33GearSlotProjection.identity(s);
                if(identity==null||!q.owner.equals(identity.owner())||identity.instance().equals(q.instance)||!seen.add(identity.instance()))return null;
            }
            if(debit(result,index.common.get(r.common),r.commonCount)!=0)return null;
            int left=r.frameCount,grade=4;
            for(int g=q.requestedGrade;g<=3;g++){
                var template=index.materials.get(r.frame).get(g-1);
                int protectedAtGrade=g==1?r.reserves.getOrDefault(r.frame+"_q1",0):0;
                int spend=Math.min(left,Math.max(0,count(result,template)-protectedAtGrade));
                int after=left-spend+debit(result,template,spend);
                if(after<left)grade=Math.min(grade,g);
                left=after;if(left==0)break;
            }
            if(left!=0||grade>3)return null;grade=Math.min(grade,q.rank);
            for(var e:r.reserves.entrySet()){
                boolean q1=e.getKey().endsWith("_q1");var stock=index.materials.get(e.getKey().replace("_q1",""));int total=0;
                for(int n=0;n<(q1?1:3);n++)total+=count(result,stock.get(n));
                if(total<e.getValue())return null;
            }
            int destination=-1;for(int i=0;i<36;i++)if(result[i].method_7960()){destination=i;break;}
            if(destination<0)return null;
            var output=visuals==null?Stage33BasicNativeGear.detached(gear,r.id,q.owner,q.instance,grade,1,qualityKey):visuals.expected(gear,r.id,q.owner,q.instance,grade,1,qualityKey);if(output==null)return null;
            result[destination]=output;
            return new Result(result,destination,grade,output);
        }catch(RuntimeException|LinkageError refusal){return null;}
    }
    private Stage33BasicCraftProjection(){}
}
