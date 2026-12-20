package origins.equipment;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.class_1799;
import net.minecraft.class_2509;
import net.minecraft.class_2522;
import net.minecraft.class_7225;


/** Additive unregistered pilot dispatch. F033 does not enter NativeSignatureDebitEvidence.inventory or mastery readers. */
final class NativePilotSignatureDebits {
    private static final String ROOT="origins:signature_workshop/v1/";
    static final String F028_RARE=ROOT+"f028/trackplate_greaves/rare_substitution/q1";
    static final String F033_COMMON=ROOT+"f033/riveted_oreguard/common_only/q2";
    static final String F033_RARE=ROOT+"f033/riveted_oreguard/rare_substitution/q2";
    static final String F075_COMMON=ROOT+"f075/pursuit_horn/common_only/q3";
    static final String F075_RARE=ROOT+"f075/pursuit_horn/rare_substitution/q3";

    /** Host resolves separately witnessed paid Moltres Artisan practice, not a client rank or boolean. */
    record Practice(UUID owner,UUID world,UUID session,String realm,String profession,long generation,String saveDigest,int paid) {}
    interface Reader extends NativeSignatureDebitEvidence.ClosedPrimaryReader {
        Practice paidPractice(NativeSignatureDebitEvidence.PaidScope scope);
    }

    private record Charge(String key,int grade,int units,int definition) {}
    private record Rule(List<Charge> charges,int reserveUnits,int[] reserve,boolean requireMoltresPractice) {}
    private static final List<Charge> HOUND_MATERIALS=List.of(
        new Charge("material/cistern_fitting",3,1,8), new Charge("material/blackglass_rivet",3,1,9));

    private NativePilotSignatureDebits(){}

    private static Rule rule(String scope){
        if(F028_RARE.equals(scope))return new Rule(List.of(
            new Charge("origins:drop_shared_glacial_shard",0,5,0),
            new Charge("origins:drop_f028_scentstone_nodule",0,1,5),
            new Charge("material/frostpine_timber",1,2,1),
            new Charge("material/frostiron_ingot",1,1,2)),2,new int[]{1,3,4},false);
        if(F075_COMMON.equals(scope)||F075_RARE.equals(scope)){
            boolean rare=F075_RARE.equals(scope);
            var lines=new ArrayList<Charge>();
            lines.add(new Charge("origins:drop_f075_dusk_soot",0,rare?4:11,6));
            if(rare)lines.add(new Charge("origins:drop_f075_hollow_hornstone",0,1,7));
            lines.addAll(HOUND_MATERIALS);
            return new Rule(List.copyOf(lines),1,new int[]{10},true);
        }
        return null; // F033 remains blocked (no eligible paid local mastery source; reserved Guardian)
    }

    static class_1799 definition(int id,class_7225.class_7874 registry)throws Exception {
        if(id<5)return NativeSignatureDebitEvidence.definition(id,registry);
        if(id>10)throw new IllegalArgumentException("unknown pilot material");
        var model=switch(id){case 5->641114;case 6->641300;case 7->641302;case 8,10->423244;case 9->423243;
            default->throw new IllegalArgumentException("unknown definition");};
        var key=switch(id){case 5->"origins:drop_f028_scentstone_nodule";case 6->"origins:drop_f075_dusk_soot";
            case 7->"origins:drop_f075_hollow_hornstone";case 8,10->"cistern_fitting";default->"blackglass_rivet";};
        var label=switch(id){case 5->"Scentstone Nodule";case 6->"Dusk Soot";case 7->"Hollow Hornstone";
            case 8->"Cistern Fitting Q3";case 9->"Blackglass Rivet Q3";default->"Cistern Fitting Q1";};
        boolean drop=id<8;
        int grade=id==10?1:3;
        var marker=drop?"{origins_drop:{schema:1,id:\""+key+"\"}}":
            "{origins_craft:{key:\""+key+"\",quality:"+grade+"}}";
        var tag=class_2522.method_10718("{id:\"minecraft:"+(drop?"prismarine_crystals":"copper_ingot")
            +"\",count:1,components:{\"minecraft:custom_model_data\":"+model+",\"minecraft:custom_data\":"
            +marker+",\"minecraft:"+(drop?"item_name":"custom_name")+"\":'{\"text\":\""+label+"\"}'}}");
        return class_1799.field_24671.parse(registry.method_57093(class_2509.field_11560),tag).getOrThrow();
    }

    private static boolean practice(Practice witness,NativeSignatureDebitEvidence.PaidScope order){
        return witness!=null&&order.owner().equals(witness.owner())&&order.world().equals(witness.world())
            &&order.session().equals(witness.session())&&"Moltres".equals(witness.realm())
            &&"Artisan".equals(witness.profession())&&witness.paid()>=3
            &&witness.generation()==order.beforeGeneration()&&order.beforeDigest().equals(witness.saveDigest());
    }

    static NativeSignatureDebitEvidence.Evidence inspect(Reader host,UUID world,UUID serial,class_7225.class_7874 registry){
        if(host==null||!NativeSignatureDebitEvidence.uuid(world)||!NativeSignatureDebitEvidence.uuid(serial)||registry==null)return null;
        try {
            var i=host.sealedOrder(world,serial);
            if(i==null)return null;
            if(NativeSignatureDebitEvidence.SCOPE.equals(i.recipe())){
                var legacy=NativeSignatureDebitEvidence.inspect(host,world,serial,registry);
                return legacy!=null&&i.equals(legacy.primary().scope())?legacy:null;
            }
            var r=rule(i.recipe());
            if(r==null||!world.equals(i.world())||!serial.equals(i.serial())||!NativeSignatureDebitEvidence.uuid(i.owner())
               ||!NativeSignatureDebitEvidence.uuid(i.session())||!NativeSignatureDebitEvidence.uuid(i.payment())||!NativeSignatureDebitEvidence.uuid(i.order())||i.outputSlot()<0||i.outputSlot()>=36
               ||i.beforeGeneration()<0||i.beforeGeneration()==Long.MAX_VALUE||!NativeSignatureDebitEvidence.hash(i.beforeDigest()))return null;
            var mastery=r.requireMoltresPractice()?host.paidPractice(i):null;
            if(r.requireMoltresPractice()&&!practice(mastery,i))return null;
            var p=host.durablePrimary(world,serial);
            if(p==null||!i.equals(p.scope())||p.generation()!=i.beforeGeneration()+1
                ||!NativeSignatureDebitEvidence.hash(p.primaryDigest())||p.primaryDigest().equals(i.beforeDigest()))return null;
            var a=NativeSignatureDebitEvidence.inventory(host.copySealedBefore(i),registry);var b=NativeSignatureDebitEvidence.inventory(host.copyPrimaryAfter(p),registry);
            if(a==null||b==null||!a[i.outputSlot()].method_7960()||!b[i.outputSlot()].method_7960())return null;
            var defs=new class_1799[r.charges().size()];
            for(int n=0;n<defs.length;n++)defs[n]=definition(r.charges().get(n).definition(),registry);
            var reserve=new class_1799[r.reserve().length];
            for(int n=0;n<reserve.length;n++)reserve[n]=definition(r.reserve()[n],registry);
            int[] sums=new int[defs.length];int keep=0;
            var rows=new ArrayList<NativeSignatureDebitEvidence.Line>();
            for(int n=0;n<41;n++){
                var prior=a[n];var next=b[n];
                if(n<36&&!next.method_7960())for(var proto:reserve)
                    if(class_1799.method_31577(next,proto)){keep+=next.method_7947();break;}
                if(class_1799.method_7973(prior,next))continue;
                if(n>=36||prior.method_7960()||n==i.outputSlot())return null;
                int k=0;while(k<defs.length&&!class_1799.method_31577(prior,defs[k]))k++;
                if(k==defs.length||!next.method_7960()&&!class_1799.method_31577(prior,next))return null;
                int current=next.method_7960()?0:next.method_7947();
                int delta=prior.method_7947()-current;
                if(delta<1)return null;
                sums[k]+=delta;
                var charge=r.charges().get(k);
                rows.add(new NativeSignatureDebitEvidence.Line(n,charge.key(),charge.grade(),prior.method_7947(),current));
            }
            for(int n=0;n<sums.length;n++)if(sums[n]!=r.charges().get(n).units())return null;
            if(keep<r.reserveUnits()||!i.equals(host.sealedOrder(world,serial))||!p.equals(host.durablePrimary(world,serial))
               ||r.requireMoltresPractice()&&!mastery.equals(host.paidPractice(i))
               ||!NativeSignatureDebitEvidence.equal(a,NativeSignatureDebitEvidence.inventory(host.copySealedBefore(i),registry))||!NativeSignatureDebitEvidence.equal(b,NativeSignatureDebitEvidence.inventory(host.copyPrimaryAfter(p),registry)))return null;
            return new NativeSignatureDebitEvidence.Evidence(p,List.copyOf(rows));
        }catch(Exception|LinkageError refused){return null;}
    }
}
