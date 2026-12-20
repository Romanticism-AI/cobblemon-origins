package origins.equipment;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.regex.Pattern;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2509;
import net.minecraft.class_2522;
import net.minecraft.class_7225;

/** OFF: exact read-only F028 common-only, Q1 payment evidence. No access to a mutable inventory. */
final class NativeSignatureDebitEvidence {
    static final String SCOPE="origins:signature_workshop/v1/f028/trackplate_greaves/common_only/q1";
    private static final Pattern HASH=Pattern.compile("[0-9a-f]{64}");
    record PaidScope(String recipe,UUID world,UUID owner,UUID session,UUID serial,UUID order,UUID payment,
                     int outputSlot,long beforeGeneration,String beforeDigest) {}
    record PrimaryDebit(PaidScope scope,long generation,String primaryDigest) {}
    record Line(int slot,String key,int grade,int before,int after) {}
    record Evidence(PrimaryDebit primary,List<Line> debits) {}

    interface ClosedPrimaryReader {
        // Closed host must authenticate the original reserved seat/workshop with the sealed before-image,
        // and resolve exact durable primary record and debit receipt (not player-save fallback).
        PaidScope sealedOrder(UUID world,UUID serial);
        PrimaryDebit durablePrimary(UUID world,UUID serial);
        class_2499 copySealedBefore(PaidScope scope);
        class_2499 copyPrimaryAfter(PrimaryDebit primary);
    }

    private NativeSignatureDebitEvidence(){}
    static boolean hash(String s){return s!=null&&HASH.matcher(s).matches();}
    static boolean uuid(UUID id){return id!=null&&(id.getMostSignificantBits()!=0||id.getLeastSignificantBits()!=0);}
    static class_1799 definition(int n,class_7225.class_7874 registry)throws Exception {
        // Exact pinned canonical Glacial Shard and issued Articuno material representations.
        var model=switch(n){case 0->640012;case 1,3,4->423211;case 2->423214;default->throw new IllegalArgumentException();};
        int timberGrade=n==3?2:n==4?3:1;
        var id=n==0?"prismarine_crystals":n==2?"iron_ingot":"stick";
        var name=n==0?"Glacial Shard":n==2?"Frostiron Ingot Q1":"Frostpine Timber · Q"+timberGrade;
        var mark=switch(n){
            case 0->"{origins_drop:{schema:1,id:\"origins:drop_shared_glacial_shard\"}}";
            case 2->"{origins_forge:{realm:1,quality:1,ingot:1b}}";
            default->"{stillwing:{timber:1b,quality:"+timberGrade+"}}";
        };
        var nbt=class_2522.method_10718("{id:\"minecraft:"+id+"\",count:1,components:{"
            +"\"minecraft:custom_model_data\":"+model+",\"minecraft:custom_data\":"+mark+",\"minecraft:"
            +(n==0?"item_name":"custom_name")+"\":'{\"text\":\""+name+"\"}'}}");
        return class_1799.field_24671.parse(registry.method_57093(class_2509.field_11560),nbt).getOrThrow();
    }
    static class_1799[] inventory(class_2499 v,class_7225.class_7874 registry){
        if(v==null||v.size()>41)return null;
        var out=new class_1799[41];
        var seen=new boolean[41];
        java.util.Arrays.fill(out,class_1799.field_8037);
        var ops=registry.method_57093(class_2509.field_11560);
        for(var element:v){
            if(!(element instanceof class_2487 slot)||!slot.method_10573("Slot",1))return null;
            int raw=Byte.toUnsignedInt(slot.method_10571("Slot"));
            int index=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;
            if(index<0||seen[index])return null;
            seen[index]=true;
            var decoded=class_1799.field_24671.parse(ops,slot).getOrThrow();
            if(decoded.method_7960()||decoded.method_7947()<1||decoded.method_7947()>decoded.method_7914())return null;
            out[index]=decoded;
        }
        return out;
    }
    static boolean equal(class_1799[] a,class_1799[] b){
        if(a==null||b==null)return false;
        for(int j=0;j<41;j++)if(!class_1799.method_7973(a[j],b[j]))return false;
        return true;
    }
    static Evidence inspect(ClosedPrimaryReader host,UUID world,UUID serial,class_7225.class_7874 registry){
        if(host==null||!uuid(world)||!uuid(serial)||registry==null)return null;
        try {
            var i=host.sealedOrder(world,serial);
            if(i==null||!SCOPE.equals(i.recipe())||!world.equals(i.world())||!serial.equals(i.serial())
                ||!uuid(i.owner())||!uuid(i.session())||!uuid(i.order())||!uuid(i.payment())||i.outputSlot()<0
                ||i.outputSlot()>=36||i.beforeGeneration()<0||i.beforeGeneration()==Long.MAX_VALUE||!hash(i.beforeDigest()))return null;
            var p=host.durablePrimary(world,serial);
            if(p==null||!i.equals(p.scope())||p.generation()!=i.beforeGeneration()+1
                ||!hash(p.primaryDigest())||p.primaryDigest().equals(i.beforeDigest()))return null;
            var a=inventory(host.copySealedBefore(i),registry);var b=inventory(host.copyPrimaryAfter(p),registry);
            if(a==null||b==null||!a[i.outputSlot()].method_7960()||!b[i.outputSlot()].method_7960())return null;
            var defs=new class_1799[5];
            for(int j=0;j<defs.length;j++)defs[j]=definition(j,registry);
            int[] charges=new int[3];int reserve=0;
            var rows=new ArrayList<Line>();
            var keys=new String[]{"origins:drop_shared_glacial_shard","material/frostpine_timber","material/frostiron_ingot"};
            for(int j=0;j<41;j++){
                var old=a[j];var now=b[j];
                if(j<36&&!now.method_7960()&&(class_1799.method_31577(now,defs[1])
                    ||class_1799.method_31577(now,defs[3])||class_1799.method_31577(now,defs[4])))reserve+=now.method_7947();
                if(class_1799.method_7973(old,now))continue;
                if(j>=36||old.method_7960()||j==i.outputSlot())return null;
                int kind=-1;
                for(int k=0;k<3;k++)if(class_1799.method_31577(old,defs[k])){kind=k;break;}
                if(kind==-1||!now.method_7960()&&!class_1799.method_31577(old,now))return null;
                int current=now.method_7960()?0:now.method_7947();
                int delta=old.method_7947()-current;
                if(delta<1)return null;
                charges[kind]+=delta;
                rows.add(new Line(j,keys[kind],kind==0?0:1,old.method_7947(),current));
            }
            if(charges[0]!=12||charges[1]!=2||charges[2]!=1||reserve<2)return null;
            if(!i.equals(host.sealedOrder(world,serial))||!p.equals(host.durablePrimary(world,serial))
                ||!equal(a,inventory(host.copySealedBefore(i),registry))||!equal(b,inventory(host.copyPrimaryAfter(p),registry)))return null;
            return new Evidence(p,List.copyOf(rows));
        } catch(Exception|LinkageError refused){return null;}
    }
}
