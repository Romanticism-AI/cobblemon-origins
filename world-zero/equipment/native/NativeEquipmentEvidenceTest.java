package origins.equipment;

import java.util.UUID;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2509;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
import net.minecraft.class_9279;
import net.minecraft.class_9280;
import net.minecraft.class_9334;

final class NativeEquipmentEvidenceTest {
    private NativeEquipmentEvidenceTest(){}
    private static void check(boolean b){if(!b)throw new AssertionError("exact native equipment boundary");}
    private static void set(class_1799 item,String key,class_2487 n){
        var root=new class_2487();root.method_10566(key,n);
        item.method_57379(class_9334.field_49628,class_9279.method_57456(root));
    }
    private static class_1799 pilot(UUID owner,UUID serial,int grade,boolean reverse){
        var nativeStack=new class_1799(class_1802.field_8370,1);
        var c=new class_2487();
        if(reverse)c.method_10582("species","cobblemon:swinub");
        c.method_10569("schema",1);
        c.method_25927("owner",owner);c.method_25927("instance",serial);
        c.method_10582("item","origins_signature:f028/trackplate_greaves");
        c.method_10582("slot","feet");c.method_10582("family","F028");
        if(!reverse)c.method_10582("species","cobblemon:swinub");
        c.method_10569("grade",grade);
        set(nativeStack,"origins_equipment",c);
        return nativeStack;
    }
    private static class_1799 title(UUID owner,UUID serial,long epoch){
        var nativeStack=pilot(owner,serial,1,false);
        var data=nativeStack.method_57824(class_9334.field_49628).method_57461();
        var c=data.method_10562("origins_equipment");
        c.method_10569("schema",2);c.method_10544("custody_epoch",epoch);
        set(nativeStack,"origins_equipment",c);
        return nativeStack;
    }
    public static void main(String[] args)throws Exception{
        class_155.method_36208();class_2966.method_12851();
        var reg=class_7887.method_46817();
        var owner=UUID.randomUUID();var serial=UUID.randomUUID();
        // Explicit fixture, not a real issued Trackplate Greaves model or custody.
        var expected=pilot(owner,serial,1,false);
        var held=pilot(owner,serial,1,true);
        var result=NativeEquipmentEvidence.observe(i->i==9?held:class_1799.field_8037,owner,serial,expected,reg);
        check(result!=null&&result.identityEvidence().length()==64&&result.inventoryIndex()==9&&result.grade()==1);
        var equivalent=NativeEquipmentEvidence.observe(i->i==7?expected:class_1799.field_8037,owner,serial,held,reg);
        check(equivalent!=null&&result.identityEvidence().equals(equivalent.identityEvidence()));
        var clone=pilot(UUID.randomUUID(),serial,2,false);
        check(NativeEquipmentEvidence.observe(i->i==9?held:i==40?clone:class_1799.field_8037,owner,serial,expected,reg)==null);
        check(NativeEquipmentEvidence.observe(i->i==9?held:i==40?null:class_1799.field_8037,owner,serial,expected,reg)==null);
        var changed=held.method_7972();
        changed.method_57379(class_9334.field_49637,new class_9280(111));
        check(NativeEquipmentEvidence.observe(i->i==9?changed:class_1799.field_8037,owner,serial,expected,reg)==null);
        var newIssued=NativeEquipmentEvidence.observe(i->i==9?changed:class_1799.field_8037,owner,serial,changed,reg);
        check(newIssued!=null&&!result.identityEvidence().equals(newIssued.identityEvidence()));
        check(NativeEquipmentEvidence.observe(i->i==9?held:class_1799.field_8037,UUID.randomUUID(),serial,expected,reg)==null);
        var legacy=new class_1799(class_1802.field_27063,1);
        legacy.method_57379(class_9334.field_49637,new class_9280(427007));
        legacy.method_57379(class_9334.field_50071,1);
        var c=new class_2487();c.method_10582("family","F007");c.method_10582("id","rift_ring");c.method_10567("rev",(byte)1);
        set(legacy,"origins_gear",c);
        check(NativeEquipmentEvidence.observe(i->i==9?legacy:class_1799.field_8037,owner,serial,legacy,reg)==null);
        var b=UUID.randomUUID();
        var a1=title(owner,serial,1);var b2=title(b,serial,2);var a3=title(owner,serial,3);
        var p1=NativeEquipmentEvidence.observeCustody(i->i==9?a1:class_1799.field_8037,owner,serial,1,a1,reg);
        var p2=NativeEquipmentEvidence.observeCustody(i->i==9?b2:class_1799.field_8037,b,serial,2,b2,reg);
        var p3=NativeEquipmentEvidence.observeCustody(i->i==9?a3:class_1799.field_8037,owner,serial,3,a3,reg);
        check(p1!=null&&p2!=null&&p3!=null&&p3.epoch()==3);
        check(!p1.evidence().identityEvidence().equals(p3.evidence().identityEvidence()));
        check(!p1.evidence().identityEvidence().equals(p2.evidence().identityEvidence()));
        check(NativeEquipmentEvidence.observeCustody(i->i==9?a1:class_1799.field_8037,owner,serial,3,a3,reg)==null);
        check(NativeEquipmentEvidence.observeCustody(i->i==9?expected:class_1799.field_8037,owner,serial,3,a3,reg)==null);
        check(NativeEquipmentEvidence.observeCustody(i->i==9?a3:i==40?b2:class_1799.field_8037,owner,serial,3,a3,reg)==null);
        check(NativeEquipmentEvidence.observe(i->i==9?a3:class_1799.field_8037,owner,serial,a3,reg)==null);
        check(NativeEquipmentEvidence.observeCustody(i->i==9?a3:class_1799.field_8037,owner,serial,0,a3,reg)==null);
        var ugly=a3.method_7972();
        var wrongWidth=ugly.method_57824(class_9334.field_49628).method_57461().method_10562("origins_equipment");
        wrongWidth.method_10569("custody_epoch",3);set(ugly,"origins_equipment",wrongWidth);
        check(NativeEquipmentEvidence.observeCustody(i->i==9?ugly:class_1799.field_8037,owner,serial,3,ugly,reg)==null);
        var world=UUID.randomUUID();
        var fingerprint=p1.evidence().identityEvidence();
        var intent=new NativeGearGenesisEvidence.Intent(world,owner,serial,UUID.randomUUID(),UUID.randomUUID(),
            18,"1".repeat(64),fingerprint,9);
        var commit=new NativeGearGenesisEvidence.Commit(intent,19,"2".repeat(64),fingerprint,9,1);
        class Host implements NativeGearGenesisEvidence.UnregisteredHost {
            NativeGearGenesisEvidence.Intent paid=intent;
            NativeGearGenesisEvidence.Commit primary=commit;
            java.util.function.IntFunction<class_1799> saved=i->i==9?a1:class_1799.field_8037;
            class_1799 issued=a1;
            boolean changed=false;
            int reads=0;
            public NativeGearGenesisEvidence.Intent durablePaidIntent(UUID w,UUID serialId){return paid;}
            public NativeGearGenesisEvidence.Commit durablePrimaryCommit(UUID w,UUID serialId){return changed&&++reads>1?null:primary;}
            public java.util.function.IntFunction<class_1799> copyPrimarySlots(NativeGearGenesisEvidence.Commit c){return saved;}
            public class_1799 copyTrustedIssuanceReference(NativeGearGenesisEvidence.Intent i){return issued;}
        }
        var h=new Host();
        check(NativeGearGenesisEvidence.inspect(h,world,serial,reg)!=null);
        check(NativeGearGenesisEvidence.inspect(h,UUID.randomUUID(),serial,reg)==null);
        check(NativeGearGenesisEvidence.inspect(h,world,UUID.randomUUID(),reg)==null);
        h.paid=null;
        check(NativeGearGenesisEvidence.inspect(h,world,serial,reg)==null);
        h.paid=intent; h.primary=null; // after dispatch with unknown or failed native save
        check(NativeGearGenesisEvidence.inspect(h,world,serial,reg)==null);
        h.primary=new NativeGearGenesisEvidence.Commit(intent,18,"1".repeat(64),fingerprint,9,1);
        check(NativeGearGenesisEvidence.inspect(h,world,serial,reg)==null);
        h.primary=new NativeGearGenesisEvidence.Commit(intent,19,"2".repeat(64),"3".repeat(64),9,1);
        check(NativeGearGenesisEvidence.inspect(h,world,serial,reg)==null);
        h.primary=new NativeGearGenesisEvidence.Commit(intent,19,"2".repeat(64),fingerprint,9,2);
        check(NativeGearGenesisEvidence.inspect(h,world,serial,reg)==null);
        h.primary=commit; h.saved=i->i==10?a1:class_1799.field_8037;
        check(NativeGearGenesisEvidence.inspect(h,world,serial,reg)==null);
        h.saved=i->(i==9||i==40)?a1:class_1799.field_8037;
        check(NativeGearGenesisEvidence.inspect(h,world,serial,reg)==null);
        h.saved=i->i==9?a1:class_1799.field_8037;
        h.issued=expected; // legacy schema 1 is not an epoch-1 source
        check(NativeGearGenesisEvidence.inspect(h,world,serial,reg)==null);
        h.issued=a1; h.changed=true;
        check(NativeGearGenesisEvidence.inspect(h,world,serial,reg)==null);
        var ds=new NativeSignatureDebitEvidence.PaidScope(NativeSignatureDebitEvidence.SCOPE,world,owner,
            UUID.randomUUID(),serial,UUID.randomUUID(),UUID.randomUUID(),7,18,"1".repeat(64));
        var dp=new NativeSignatureDebitEvidence.PrimaryDebit(ds,19,"2".repeat(64));
        class DebitHost implements NativeSignatureDebitEvidence.ClosedPrimaryReader {
            class_1799[] before=new class_1799[41],after=new class_1799[41];
            NativeSignatureDebitEvidence.PrimaryDebit primary=dp;
            boolean drift=false,duplicate=false;int reads;
            public NativeSignatureDebitEvidence.PaidScope sealedOrder(UUID w,UUID s){return ds;}
            public NativeSignatureDebitEvidence.PrimaryDebit durablePrimary(UUID w,UUID s){return primary;}
            class_2499 serialize(class_1799[] slots){
                var result=new class_2499();
                var ops=reg.method_57093(class_2509.field_11560);
                for(int j=0;j<slots.length;j++)if(!slots[j].method_7960()){
                    var n=(class_2487)class_1799.field_24671.encodeStart(ops,slots[j]).getOrThrow();
                    n.method_10567("Slot",(byte)(j<36?j:j<40?j+64:150));
                    result.add(n);
                }
                return result;
            }
            public class_2499 copySealedBefore(NativeSignatureDebitEvidence.PaidScope i){return serialize(before);}
            public class_2499 copyPrimaryAfter(NativeSignatureDebitEvidence.PrimaryDebit p){
                if(drift&&++reads>1)return null;
                var result=serialize(after);
                if(duplicate)result.add(result.get(0));
                return result;
            }
        }
        var dh=new DebitHost();
        java.util.Arrays.fill(dh.before,class_1799.field_8037);
        java.util.Arrays.fill(dh.after,class_1799.field_8037);
        var shard=NativeSignatureDebitEvidence.definition(0,reg);
        var timber=NativeSignatureDebitEvidence.definition(1,reg);
        var ingot=NativeSignatureDebitEvidence.definition(2,reg);
        dh.before[0]=shard.method_46651(12);dh.before[2]=timber.method_46651(4);dh.before[3]=ingot;
        dh.after[2]=timber.method_46651(2);
        var debit=NativeSignatureDebitEvidence.inspect(dh,world,serial,reg);
        check(debit!=null&&debit.debits().size()==3);
        dh.before[0]=shard.method_46651(5);dh.before[1]=shard.method_46651(7);
        check(NativeSignatureDebitEvidence.inspect(dh,world,serial,reg).debits().size()==4);
        dh.after[1]=shard.method_46651(1); // restored stock or partial debit
        check(NativeSignatureDebitEvidence.inspect(dh,world,serial,reg)==null);
        dh.after[1]=class_1799.field_8037;
        dh.after[2]=timber.method_46651(1); // reserve overcharge
        check(NativeSignatureDebitEvidence.inspect(dh,world,serial,reg)==null);
        dh.after[2]=timber.method_46651(2);dh.after[7]=a1;
        check(NativeSignatureDebitEvidence.inspect(dh,world,serial,reg)==null);
        dh.after[7]=class_1799.field_8037;dh.after[40]=timber;
        check(NativeSignatureDebitEvidence.inspect(dh,world,serial,reg)==null);
        dh.after[40]=class_1799.field_8037;dh.primary=null;
        check(NativeSignatureDebitEvidence.inspect(dh,world,serial,reg)==null);
        dh.primary=new NativeSignatureDebitEvidence.PrimaryDebit(ds,18,"1".repeat(64));
        check(NativeSignatureDebitEvidence.inspect(dh,world,serial,reg)==null);
        dh.primary=dp;dh.drift=true;
        check(NativeSignatureDebitEvidence.inspect(dh,world,serial,reg)==null);
        dh.drift=false;dh.duplicate=true;
        check(NativeSignatureDebitEvidence.inspect(dh,world,serial,reg)==null);
        dh.duplicate=false;
        var spoof=ingot.method_7972();spoof.method_57379(class_9334.field_49637,new class_9280(123));
        dh.before[3]=spoof;
        check(NativeSignatureDebitEvidence.inspect(dh,world,serial,reg)==null);
        System.out.println("Exact offline F028 native debit-only snapshot evidence passed");
        class PilotReader extends DebitHost implements NativePilotSignatureDebits.Reader {
            NativeSignatureDebitEvidence.PaidScope scope;
            NativePilotSignatureDebits.Practice witnessed;
            int practiceReads,primaryReads;
            void scope(String recipe){
                scope=new NativeSignatureDebitEvidence.PaidScope(recipe,world,owner,ds.session(),serial,ds.order(),
                    ds.payment(),7,18,"1".repeat(64));
                primary=new NativeSignatureDebitEvidence.PrimaryDebit(scope,19,"2".repeat(64));
                witnessed=new NativePilotSignatureDebits.Practice(owner,world,ds.session(),"Moltres","Artisan",18,"1".repeat(64),3);
                java.util.Arrays.fill(before,class_1799.field_8037);
                java.util.Arrays.fill(after,class_1799.field_8037);
            }
            @Override public NativeSignatureDebitEvidence.PaidScope sealedOrder(UUID w,UUID s){return scope;}
            @Override public NativeSignatureDebitEvidence.PrimaryDebit durablePrimary(UUID w,UUID s){primaryReads++;return primary;}
            public NativePilotSignatureDebits.Practice paidPractice(NativeSignatureDebitEvidence.PaidScope i){practiceReads++;return witnessed;}
        }
        var ph=new PilotReader();
        var scentstone=NativePilotSignatureDebits.definition(5,reg);
        var soot=NativePilotSignatureDebits.definition(6,reg);
        var hornstone=NativePilotSignatureDebits.definition(7,reg);
        var fitting=NativePilotSignatureDebits.definition(8,reg);
        var rivet=NativePilotSignatureDebits.definition(9,reg);
        var reserve=NativePilotSignatureDebits.definition(10,reg);
        ph.scope(NativeSignatureDebitEvidence.SCOPE);
        ph.before[0]=shard.method_46651(12);ph.before[2]=timber.method_46651(4);ph.before[3]=ingot;
        ph.after[2]=timber.method_46651(2);
        check(NativePilotSignatureDebits.inspect(ph,world,serial,reg).debits().size()==3);
        ph.scope(NativePilotSignatureDebits.F028_RARE);
        ph.before[0]=shard.method_46651(5);ph.before[1]=scentstone;ph.before[2]=timber.method_46651(4);ph.before[3]=ingot;
        ph.after[2]=timber.method_46651(2);
        check(NativePilotSignatureDebits.inspect(ph,world,serial,reg).debits().size()==4);
        ph.before[1]=hornstone;
        check(NativePilotSignatureDebits.inspect(ph,world,serial,reg)==null);
        for(boolean rarePath:new boolean[]{false,true}){
            ph.scope(rarePath?NativePilotSignatureDebits.F075_RARE:NativePilotSignatureDebits.F075_COMMON);
            ph.before[0]=soot.method_46651(rarePath?4:11);
            if(rarePath)ph.before[1]=hornstone;
            ph.before[2]=fitting;ph.before[3]=rivet;ph.before[4]=reserve;ph.after[4]=reserve;
            var result75=NativePilotSignatureDebits.inspect(ph,world,serial,reg);
            check(result75!=null&&result75.debits().size()==(rarePath?4:3));
            ph.before[4]=fitting;ph.after[4]=fitting; // Q3 reserve cannot stand in for Q1
            check(NativePilotSignatureDebits.inspect(ph,world,serial,reg)==null);
            ph.before[4]=reserve;ph.after[4]=class_1799.field_8037; // never take the actual repair reserve
            check(NativePilotSignatureDebits.inspect(ph,world,serial,reg)==null);
            ph.after[4]=reserve;ph.before[2]=reserve; // repair fitting cannot pay Q3
            check(NativePilotSignatureDebits.inspect(ph,world,serial,reg)==null);
            ph.before[2]=fitting;ph.witnessed=new NativePilotSignatureDebits.Practice(owner,world,ds.session(),
                "Moltres","Artisan",18,"1".repeat(64),2);
            check(NativePilotSignatureDebits.inspect(ph,world,serial,reg)==null);
            ph.witnessed=new NativePilotSignatureDebits.Practice(owner,world,ds.session(),"Moltres","Artisan",18,"3".repeat(64),3);
            check(NativePilotSignatureDebits.inspect(ph,world,serial,reg)==null);
        }
        for(var blocked:new String[]{NativePilotSignatureDebits.F033_COMMON,NativePilotSignatureDebits.F033_RARE}){
            ph.scope(blocked);int practiceBefore=ph.practiceReads,primaryBefore=ph.primaryReads;
            check(NativePilotSignatureDebits.inspect(ph,world,serial,reg)==null);
            check(ph.practiceReads==practiceBefore&&ph.primaryReads==primaryBefore);
        }
        System.out.println("Exact offline signature pilots: F028 both; F075 both with Q1 reserve; F033 blocked");

        check(held.method_7947()==1&&expected.method_7947()==1&&legacy.method_7947()==1);
        System.out.println("Pinned equipment ItemStack exact custody evidence controls passed");
    }
}
