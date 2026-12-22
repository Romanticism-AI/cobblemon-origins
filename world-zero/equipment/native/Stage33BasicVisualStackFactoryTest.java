package origins.equipment;

import com.google.gson.*;
import com.mojang.serialization.JsonOps;
import com.mojang.serialization.Lifecycle;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2370;
import net.minecraft.class_2378;
import net.minecraft.class_2509;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_5321;
import net.minecraft.class_7225;
import net.minecraft.class_7887;
import net.minecraft.class_7924;
import net.minecraft.class_8054;
import net.minecraft.class_8056;
import net.minecraft.class_9280;
import net.minecraft.class_9282;
import net.minecraft.class_9334;

final class Stage33BasicVisualStackFactoryTest {
    static int n;
    static void need(boolean v){n++;if(!v)throw new AssertionError("all126 visual stack "+n);}
    static UUID u(int n){return new UUID(0,n);}
    static class_1799[] empty(){var a=new class_1799[41];Arrays.fill(a,class_1799.field_8037);return a;}
    static class_7225.class_7874 registry(class_7225.class_7874 base,JsonObject index,Path client)throws Exception{
        var ops=base.method_57093(JsonOps.INSTANCE);
        var pat=new class_2370<class_8056>(class_7924.field_42082,Lifecycle.stable());
        var mat=new class_2370<class_8054>(class_7924.field_42083,Lifecycle.stable());
        try(var zip=new ZipFile(client.toFile())){
            for(var e:Collections.list(zip.entries())){
                var path=e.getName();
                if(path.startsWith("data/minecraft/trim_pattern/")&&path.endsWith(".json")){
                    String slug=path.substring("data/minecraft/trim_pattern/".length(),path.length()-5);
                    var json=JsonParser.parseString(new String(zip.getInputStream(e).readAllBytes(),StandardCharsets.UTF_8));
                    class_2378.method_47984(pat,class_5321.method_29179(class_7924.field_42082,class_2960.method_60654("minecraft:"+slug)),class_8056.field_42014.parse(ops,json).getOrThrow());
                }
                if(path.startsWith("data/minecraft/trim_material/")&&path.endsWith(".json")){
                    String slug=path.substring("data/minecraft/trim_material/".length(),path.length()-5);
                    var json=JsonParser.parseString(new String(zip.getInputStream(e).readAllBytes(),StandardCharsets.UTF_8));
                    if(index.getAsJsonObject("materials").has("minecraft:"+slug))json=index.getAsJsonObject("materials").get("minecraft:"+slug);
                    class_2378.method_47984(mat,class_5321.method_29179(class_7924.field_42083,class_2960.method_60654("minecraft:"+slug)),class_8054.field_42002.parse(ops,json).getOrThrow());
                }
            }
        }
        for(var e:index.getAsJsonObject("patterns").entrySet())class_2378.method_47984(pat,class_5321.method_29179(class_7924.field_42082,class_2960.method_60654(e.getKey())),class_8056.field_42014.parse(ops,e.getValue()).getOrThrow());
        pat.method_40276();mat.method_40276();
        var wrappers=new ArrayList<class_7225.class_7226<?>>();
        for(var k:base.method_55282().toList())if(!k.equals(class_7924.field_42082)&&!k.equals(class_7924.field_42083))wrappers.add(base.method_46762(k));
        wrappers.add(pat.method_46771());wrappers.add(mat.method_46771());
        return class_7225.class_7874.method_46761(wrappers.stream());
    }
    static Stage33BasicVisualStackFactory.Witness proof(UUID owner,UUID session,UUID serial,String item,long epoch,class_7225.class_7874 reg,boolean approved){
        return new Stage33BasicVisualStackFactory.Witness(owner,session,serial,item,epoch,9,reg,Stage33BasicVisualStackFactory.PROFILE,
            Stage33BasicVisualStackFactory.ITEM_PACK,Stage33BasicVisualStackFactory.WEAR_RESOURCE,Stage33BasicVisualStackFactory.WEAR_DATA,true,true,true,approved);
    }
    static Stage33BasicVisualStackFactory.Witness badProof(int i,UUID o,UUID s,UUID serial,String item,long epoch,class_7225.class_7874 lookup,class_7225.class_7874 foreign){
        return new Stage33BasicVisualStackFactory.Witness(i==0?u(900):o,i==1?u(901):s,i==2?u(902):serial,i==3?"origins_equipment:articuno/iceglass_keeper_focus":item,
            i==4?epoch+1:epoch,i==5?10:9,i==6?foreign:lookup,i==7?"wrong-profile":Stage33BasicVisualStackFactory.PROFILE,
            i==8?"0".repeat(64):Stage33BasicVisualStackFactory.ITEM_PACK,i==9?"0".repeat(64):Stage33BasicVisualStackFactory.WEAR_RESOURCE,
            i==10?"0".repeat(64):Stage33BasicVisualStackFactory.WEAR_DATA,i!=11,i!=12,i!=13,i!=14);
    }
    public static void main(String[] args)throws Exception{
        class_155.method_36208();class_2966.method_12851();var stock=class_7887.method_46817();
        var basic=new Stage33BasicNativeGear.Index(Files.readAllBytes(Path.of(args[0])));
        byte[] raw=Files.readAllBytes(Path.of(args[1])),item=Files.readAllBytes(Path.of(args[2])),res=Files.readAllBytes(Path.of(args[3])),data=Files.readAllBytes(Path.of(args[4]));
        var index=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();
        var fabr=new Stage33BasicVisualStackFactory(raw,basic,item,res,data);
        var lookup=registry(stock,index,Path.of(args[5]));var ops=lookup.method_57093(class_2509.field_11560);
        var key=new SecretKeySpec("q".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");
        var owner=u(1);var session=u(2);
        Stage33BasicVisualStackFactory.IndependentProof gate=(o,s,serial,id,e)->proof(o,s,serial,id,e,lookup,true);
        var seat=fabr.open(owner,session,9,lookup,gate);
        need(seat!=null&&fabr.identities().size()==126&&!Stage33BasicVisualStackFactory.mounted());
        need(fabr.open(owner,session,9,stock,gate)==null); // unknown custom registered pattern fails
        var altered=index.deepCopy();altered.getAsJsonObject("patterns").entrySet().iterator().next().getValue().getAsJsonObject().addProperty("decal",true);
        var wrongLookup=registry(stock,altered,Path.of(args[5]));
        need(fabr.open(owner,session,9,wrongLookup,gate)==null);
        var wrongMaterial=index.deepCopy();wrongMaterial.getAsJsonObject("materials").entrySet().iterator().next().getValue().getAsJsonObject().addProperty("asset_name","wrong");
        need(fabr.open(owner,session,9,registry(stock,wrongMaterial,Path.of(args[5])),gate)==null);
        for(int z=0;z<15;z++){
            final int v=z;var foreignSeat=fabr.open(owner,session,9,lookup,(o,se,serial,id,e)->badProof(v,o,se,serial,id,e,lookup,stock));
            need(foreignSeat!=null&&fabr.detached(foreignSeat,"origins_equipment:articuno/frostpine_runewood_staff",owner,u(903),2,1,key)==null);
        }
        var blocked=fabr.open(owner,session,9,lookup,(o,s,serial,id,e)->proof(o,s,serial,id,e,lookup,false));
        var stale=fabr.open(owner,session,8,lookup,gate);
        need(blocked!=null&&stale!=null);
        var serial=100;int armor=0;
        for(var e:index.getAsJsonArray("rows")){
            var r=e.getAsJsonObject();String id=r.get("identity").getAsString();var s=u(serial++);
            var visual=fabr.detached(seat,id,owner,s,2,1,key);var old=Stage33BasicNativeGear.detached(basic,id,owner,s,2,1,key);
            need(visual!=null&&old!=null&&fabr.exact(seat,visual,key)&&!fabr.exact(seat,old,key));
            need(Stage33GearSlotProjection.identity(visual).equals(Stage33GearSlotProjection.identity(old))&&!class_1799.method_31577(visual,old));
            need(visual.method_57824(class_9334.field_49637).equals(new class_9280(r.get("code").getAsInt())));
            var decoded=class_1799.field_24671.parse(ops,class_1799.field_24671.encodeStart(ops,visual).getOrThrow()).getOrThrow();need(fabr.exact(seat,decoded,key));
            need(fabr.detached(blocked,id,owner,s,2,1,key)==null&&fabr.detached(stale,id,owner,s,2,1,key)==null&&fabr.detached(seat,id,u(9),s,2,1,key)==null);
            var tampered=visual.method_7972();tampered.method_57379(class_9334.field_49637,new class_9280(r.get("code").getAsInt()+1));need(!fabr.exact(seat,tampered,key));
            if(!r.get("wear").isJsonNull()){
                armor++;need(visual.method_57824(class_9334.field_49644).equals(new class_9282(r.getAsJsonObject("wear").get("rgb").getAsInt(),false))&&visual.method_57824(class_9334.field_49607)!=null);
                var dye=visual.method_7972();dye.method_57379(class_9334.field_49644,new class_9282(0,false));need(!fabr.exact(seat,dye,key));
                var stripped=visual.method_7972();stripped.method_57381(class_9334.field_49607);need(!fabr.exact(seat,stripped,key));
            }else need(visual.method_57824(class_9334.field_49644)==null&&visual.method_57824(class_9334.field_49607)==null);
        }
        need(armor==36);
        String staff="origins_equipment:articuno/frostpine_runewood_staff";
        var staffVisual=fabr.detached(seat,staff,owner,u(600),2,1,key);var staffPlain=Stage33BasicNativeGear.detached(basic,staff,owner,u(600),2,1,key);
        var identity=Stage33GearSlotProjection.identity(staffVisual);
        Stage33GearSlotProjection.Authority visualTitle=(o,s)->new Stage33GearSlotProjection.Title(identity,staffVisual,"a".repeat(64),Stage33GearSlotProjection.STAGE);
        Stage33GearSlotProjection.Authority plainTitle=(o,s)->new Stage33GearSlotProjection.Title(identity,staffPlain,"a".repeat(64),Stage33GearSlotProjection.STAGE);
        var inv=empty();inv[0]=staffVisual;var snap=new Stage33GearSlotProjection.Snapshot(owner,0,inv,Map.of());
        need(Stage33BasicNativeGear.project(basic,snap,visualTitle,"Mage",1,key)==null);
        var vstats=Stage33BasicNativeGear.projectVisual(basic,snap,visualTitle,"Mage",1,key,seat);need(vstats!=null&&vstats.get("power")>0);
        need(Stage33BasicNativeGear.projectVisual(basic,snap,plainTitle,"Mage",1,key,seat)==null);
        inv[0]=staffPlain;snap=new Stage33GearSlotProjection.Snapshot(owner,0,inv,Map.of());
        need(vstats.equals(Stage33BasicNativeGear.project(basic,snap,plainTitle,"Mage",1,key)));
        need(Stage33BasicNativeGear.projectVisual(basic,snap,plainTitle,"Mage",1,key,seat)==null);
        byte[] wrong=raw.clone();wrong[0]^=1;try{new Stage33BasicVisualStackFactory(wrong,basic,item,res,data);throw new AssertionError("wrong index accepted");}catch(IllegalArgumentException expected){n++;}
        wrong=item.clone();wrong[0]^=1;try{new Stage33BasicVisualStackFactory(raw,basic,wrong,res,data);throw new AssertionError("wrong pack accepted");}catch(IllegalArgumentException expected){n++;}
        wrong=res.clone();wrong[0]^=1;try{new Stage33BasicVisualStackFactory(raw,basic,item,wrong,data);throw new AssertionError("wrong resource accepted");}catch(IllegalArgumentException expected){n++;}
        wrong=data.clone();wrong[0]^=1;try{new Stage33BasicVisualStackFactory(raw,basic,item,res,wrong);throw new AssertionError("wrong data accepted");}catch(IllegalArgumentException expected){n++;}
        var recipes=new Stage33BasicCraftProjection.Index(Files.readAllBytes(Path.of(args[6])),lookup);
        for(String id:recipes.ids()){
            var r=recipes.recipe(id);var cells=empty();
            cells[0]=recipes.common(r.common());cells[0].method_7939(r.commonCount());
            cells[1]=recipes.template(r.frame(),r.tier());cells[1].method_7939(r.frameCount());
            int slot=3;for(var e:r.reserves().entrySet()){var p=recipes.template(e.getKey().replace("_q1",""),1);p.method_7939(e.getValue());cells[slot++]=p;}
            cells[40]=recipes.common(r.common());cells[40].method_7939(1);
            var q=new Stage33BasicCraftProjection.Request(owner,u(serial++),id,r.realm(),r.profession(),r.tier(),r.tier());
            var b=new Stage33GearSlotProjection.Snapshot(owner,0,cells,Map.of());
            var plain=Stage33BasicCraftProjection.project(recipes,basic,q,b,key);
            var visual=Stage33BasicCraftProjection.projectVisual(recipes,basic,q,b,key,seat);
            need(plain!=null&&visual!=null&&plain.outputSlot()==visual.outputSlot()&&plain.grade()==visual.grade()&&fabr.exact(seat,visual.output(),key));
            need(!class_1799.method_31577(plain.output(),visual.output())&&Stage33GearSlotProjection.identity(plain.output()).equals(Stage33GearSlotProjection.identity(visual.output())));
            for(int i=0;i<41;i++)if(i!=plain.outputSlot())need(class_1799.method_31577(plain.inventory()[i],visual.inventory()[i]));
            need(Stage33BasicCraftProjection.projectVisual(recipes,basic,q,b,key,blocked)==null);
            var bad=cells.clone();bad[0]=class_1799.field_8037;
            need(Stage33BasicCraftProjection.projectVisual(recipes,basic,q,new Stage33GearSlotProjection.Snapshot(owner,0,bad,Map.of()),key,seat)==null);
            var scope=new Stage33GearOperationReceipt.Scope(owner,session,u(3),u(4),u(serial++),Stage33GearOperationReceipt.STAGE,Stage33GearOperationReceipt.GEOMETRY);
            var beforeHash=Stage33GearOperationReceipt.digest(b,lookup);var va=new Stage33GearSlotProjection.Snapshot(owner,0,visual.inventory(),Map.of());
            var vdetail=new Stage33BasicCraftReceipt.Detail(id,r.realm(),r.profession(),r.tier(),r.tier(),visual.grade(),visual.outputSlot(),q.instance(),5,1,beforeHash,Stage33GearOperationReceipt.digest(va,lookup),Stage33BasicCraftProjection.INDEX,Stage33GearOperationReceipt.itemDigest(visual.output(),lookup));
            var vm=new Stage33BasicCraftReceipt.Mark(scope,vdetail);
            need(Stage33BasicCraftReceipt.projectVisual(vm,b,recipes,basic,lookup,key,seat)!=null);
            need(Stage33BasicCraftReceipt.project(vm,b,recipes,basic,lookup,key)==null);
            var pa=new Stage33GearSlotProjection.Snapshot(owner,0,plain.inventory(),Map.of());
            var pd=new Stage33BasicCraftReceipt.Detail(id,r.realm(),r.profession(),r.tier(),r.tier(),plain.grade(),plain.outputSlot(),q.instance(),5,1,beforeHash,Stage33GearOperationReceipt.digest(pa,lookup),Stage33BasicCraftProjection.INDEX,Stage33GearOperationReceipt.itemDigest(plain.output(),lookup));
            var pm=new Stage33BasicCraftReceipt.Mark(scope,pd);
            need(Stage33BasicCraftReceipt.project(pm,b,recipes,basic,lookup,key)!=null);
            need(Stage33BasicCraftReceipt.projectVisual(pm,b,recipes,basic,lookup,key,seat)==null&&!pd.outputFingerprint().equals(vdetail.outputFingerprint()));
        }
        System.out.println("PASS "+n+" exact all126 visual-stack, 36 registered trim/dye, plain/visual projection isolation and all126 visual craft conservation checks; no native issuance or mount");
    }
}
