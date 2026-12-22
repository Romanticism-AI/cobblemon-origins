package origins.equipment;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_7225;
import net.minecraft.class_9334;

/** Paid-primary debit -> exact combined visual genesis projection -> independently committed native observation.
 * No live mutation, payment re-debit, dispatch writer, receipt mint, or unknown-save retry. */
final class Stage33CompletePilotVisualDelivery {
    private static final String TRACK="origins_signature:f028/trackplate_greaves",HORN="origins_signature:f075/pursuit_horn";
    private Stage33CompletePilotVisualDelivery(){}
    private record Recipe(String item,int grade){}
    private static Recipe recipe(String id){
        if(NativeSignatureDebitEvidence.SCOPE.equals(id)||NativePilotSignatureDebits.F028_RARE.equals(id))return new Recipe(TRACK,1);
        if(NativePilotSignatureDebits.F075_COMMON.equals(id)||NativePilotSignatureDebits.F075_RARE.equals(id))return new Recipe(HORN,3);
        return null; // reserved F033 and unsupported recipes never enter title issuance
    }
    record Plan(NativeSignatureDebitEvidence.PrimaryDebit paid,String debitWireSHA,String item,int grade,NativeGearGenesisEvidence.Intent intent,String beforeInventoryDigest,String afterInventoryDigest){}
    /** Closed durable journal must resolve an exact persisted dispatched plan after its existing one-attempt transition.
     * A caller-provided plan is not a dispatch authority. */
    record Dispatch(Plan plan,String journalScopeSHA){}
    interface Host extends NativePilotSignatureDebits.Reader,NativeGearGenesisEvidence.UnregisteredHost{
        Dispatch durableDispatchedPlan(UUID world,UUID serial);
    }
    static final class Projection{
        private final Plan plan;private final class_1799[] before,after;private final class_1799 output;
        private Projection(Plan p,class_1799[] a,class_1799[] b,class_1799 o){plan=p;before=copy(a);after=copy(b);output=o.method_7972();}
        Plan plan(){return plan;} class_1799[] before(){return copy(before);} class_1799[] after(){return copy(after);}class_1799 output(){return output.method_7972();}
    }
    record Observed(Dispatch dispatch,NativeGearGenesisEvidence.Observation primary,String receiptSHA,byte[] receipt){
        Observed{receipt=receipt.clone();}@Override public byte[] receipt(){return receipt.clone();}
    }
    private static class_1799[] copy(class_1799[] a){return Arrays.stream(a).map(class_1799::method_7972).toArray(class_1799[]::new);}
    private static String sha(byte[] raw)throws Exception{return raw==null?null:HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));}
    // Fixed index 0 and empty virtual map identify a *container projection* only; never a native save-record digest.
    private static String digest(UUID owner,class_1799[] slots,class_7225.class_7874 registry){return Stage33GearOperationReceipt.digest(new Stage33GearSlotProjection.Snapshot(owner,0,slots,Map.of()),registry);}
    private static boolean hasSerialMarker(class_1799 stack,UUID serial){
        if(stack==null||stack.method_7960())return false;var d=stack.method_57824(class_9334.field_49628);if(d==null)return false;var n=d.method_57461();
        for(String k:List.of("origins_equipment","origins_basic_equipment"))if(n.method_10573(k,10)){var m=n.method_10562(k);if(m.method_25928("instance")&&serial.equals(m.method_25926("instance")))return true;}return false;
    }
    private static boolean combinedReference(class_1799 stack,String item,UUID owner,UUID serial,int grade){
        var id=Stage33GearSlotProjection.identity(stack);if(id==null||!item.equals(id.item())||!owner.equals(id.owner())||!serial.equals(id.instance())||id.grade()!=grade||id.epoch()!=1)return false;
        var d=stack.method_57824(class_9334.field_49628);if(d==null)return false;var root=d.method_57461();if(!root.method_10573("origins_visual_review",10))return false;var mark=root.method_10562("origins_visual_review");
        return mark.method_10541().equals(Set.of("profile","resource_sha256","data_sha256","wear_surface"))&&Stage33CompleteSignatureVisualFactory.PROFILE.equals(mark.method_10558("profile"))&&Stage33BasicVisualStackFactory.COMPLETE_RESOURCE.equals(mark.method_10558("resource_sha256"))&&Stage33BasicVisualStackFactory.COMPLETE_DATA.equals(mark.method_10558("data_sha256"))&&
            (TRACK.equals(item)?"pilot_outer_trim".equals(mark.method_10558("wear_surface"))&&stack.method_57824(class_9334.field_49644)!=null&&stack.method_57824(class_9334.field_49607)!=null:"stock_no_new_worn_pattern".equals(mark.method_10558("wear_surface"))&&stack.method_57824(class_9334.field_49644)==null&&stack.method_57824(class_9334.field_49607)==null);
    }
    private static Projection reconstruct(NativePilotSignatureDebits.Reader host,UUID world,UUID serial,class_7225.class_7874 registry,class_1799 output)throws Exception{
        var e=NativePilotSignatureDebits.inspect(host,world,serial,registry);if(e==null)return null;var paid=e.primary();var scope=paid.scope();var rule=recipe(scope.recipe());if(rule==null||paid.generation()>=Long.MAX_VALUE||!combinedReference(output,rule.item,scope.owner(),serial,rule.grade))return null;
        var wire=NativePilotDebitWire.inspect(host,world,serial,registry);if(wire==null||!e.equals(NativePilotSignatureDebits.inspect(host,world,serial,registry)))return null;
        var before=NativeSignatureDebitEvidence.inventory(host.copyPrimaryAfter(paid),registry);if(before==null||!before[scope.outputSlot()].method_7960())return null;
        for(var stack:before)if(hasSerialMarker(stack,serial))return null;
        var after=copy(before);after[scope.outputSlot()]=output.method_7972();String fp=Stage33GearOperationReceipt.itemDigest(output,registry);var projected=NativeEquipmentEvidence.observeCustody(i->after[i],scope.owner(),serial,1,output,registry);
        // This is detached expected-array validation, NOT a real saved-record observation.
        if(projected==null||projected.evidence().inventoryIndex()!=scope.outputSlot()||!NativeSignatureDebitEvidence.hash(fp)||!fp.equals(projected.evidence().identityEvidence()))return null;
        String b=digest(scope.owner(),before,registry),a=digest(scope.owner(),after,registry),w=sha(wire);if(!NativeSignatureDebitEvidence.hash(b)||!NativeSignatureDebitEvidence.hash(a)||b.equals(a)||!NativeSignatureDebitEvidence.hash(w)||!e.equals(NativePilotSignatureDebits.inspect(host,world,serial,registry))||!NativeSignatureDebitEvidence.equal(before,NativeSignatureDebitEvidence.inventory(host.copyPrimaryAfter(paid),registry)))return null;
        var intent=new NativeGearGenesisEvidence.Intent(world,scope.owner(),serial,scope.payment(),scope.session(),paid.generation(),paid.primaryDigest(),fp,scope.outputSlot());
        return new Projection(new Plan(paid,w,rule.item,rule.grade,intent,b,a),before,after,output);
    }
    /** Pure paid-primary projection, not permission to write. Exact live visual signatures and seat scope required. */
    static Projection prepare(NativePilotSignatureDebits.Reader host,UUID world,UUID serial,class_7225.class_7874 registry,Stage33CompleteSignatureVisualFactory factory,Stage33CompleteSignatureVisualFactory.Seat seat){
        if(host==null||factory==null||seat==null||!NativeSignatureDebitEvidence.uuid(world)||!NativeSignatureDebitEvidence.uuid(serial)||registry==null)return null;
        try{var e=NativePilotSignatureDebits.inspect(host,world,serial,registry);if(e==null)return null;var scope=e.primary().scope();var rule=recipe(scope.recipe());if(rule==null||!seat.matches(scope.owner(),scope.session(),registry))return null;
            var output=factory.detached(seat,rule.item,scope.owner(),serial,rule.grade,1);if(output==null)return null;var result=reconstruct(host,world,serial,registry,output);return result!=null&&result.plan.paid.equals(e.primary())?result:null;
        }catch(Exception|LinkageError refused){return null;}
    }
    /** Requires an already durably dispatched journal scope that matches the current exact paid plan. A projection is never a mutation writer. */
    static Projection authorizedProjection(Host host,UUID world,UUID serial,class_7225.class_7874 registry,Stage33CompleteSignatureVisualFactory factory,Stage33CompleteSignatureVisualFactory.Seat seat){
        if(host==null)return null;try{var p=prepare(host,world,serial,registry,factory,seat);if(p==null)return null;var d=host.durableDispatchedPlan(world,serial);var i=host.durablePaidIntent(world,serial);
            return d!=null&&NativeSignatureDebitEvidence.hash(d.journalScopeSHA)&&p.plan.equals(d.plan)&&p.plan.intent.equals(i)&&d.equals(host.durableDispatchedPlan(world,serial))&&i.equals(host.durablePaidIntent(world,serial))?p:null;
        }catch(RuntimeException|LinkageError refused){return null;}
    }
    /** Separate paid plan for authenticated host persistence; not a dispatcher or old debit wire. */
    static byte[] plannedWire(Projection projection){
        if(projection==null)return null;var p=projection.plan;var s=p.paid.scope();var text=new StringBuilder("origins/stage33-complete-pilot-visual-plan/1");
        for(String v:List.of(s.recipe(),p.item,Integer.toString(p.grade),id(s.world()),id(s.owner()),id(s.session()),id(s.serial()),id(s.order()),id(s.payment()),Integer.toString(s.outputSlot()),Long.toString(p.intent.preRecordGeneration()),p.intent.preRecordDigest(),p.intent.expectedFingerprint(),p.debitWireSHA,p.beforeInventoryDigest,p.afterInventoryDigest,Stage33CompleteSignatureVisualFactory.PROFILE,Stage33BasicVisualStackFactory.COMPLETE_RESOURCE,Stage33BasicVisualStackFactory.COMPLETE_DATA))text.append('\t').append(v);
        return text.append('\n').toString().getBytes(StandardCharsets.US_ASCII);
    }
    private static String id(UUID u){return u.toString().replace("-","");}
    private static byte[] wire(Dispatch d,NativeGearGenesisEvidence.Observation obs){
        var p=d.plan;var s=p.paid.scope();var c=obs.commit();var text=new StringBuilder("origins/stage33-complete-pilot-visual-genesis/1");
        for(String v:List.of(s.recipe(),p.item,Integer.toString(p.grade),id(s.world()),id(s.owner()),id(s.session()),id(s.serial()),id(s.order()),id(s.payment()),Integer.toString(s.outputSlot()),Long.toString(p.intent.preRecordGeneration()),p.intent.preRecordDigest(),p.intent.expectedFingerprint(),p.debitWireSHA,d.journalScopeSHA,p.beforeInventoryDigest,p.afterInventoryDigest,Long.toString(c.recordGeneration()),c.primaryDigest(),Stage33CompleteSignatureVisualFactory.PROFILE,Stage33BasicVisualStackFactory.COMPLETE_RESOURCE,Stage33BasicVisualStackFactory.COMPLETE_DATA))text.append('\t').append(v);
        return text.append('\n').toString().getBytes(StandardCharsets.US_ASCII);
    }
    /** Recovery reads persisted already-dispatched plan and actual independently durable primary commit.
     * No renewed live visual witness needed after an already durable commit; this never writes/retries. */
    static Observed inspectCommitted(Host host,UUID world,UUID serial,class_7225.class_7874 registry){
        if(host==null||registry==null||!NativeSignatureDebitEvidence.uuid(world)||!NativeSignatureDebitEvidence.uuid(serial))return null;
        try{var d=host.durableDispatchedPlan(world,serial);var i=host.durablePaidIntent(world,serial);if(d==null||i==null||!NativeSignatureDebitEvidence.hash(d.journalScopeSHA)||!i.equals(d.plan.intent))return null;
            var reference=host.copyTrustedIssuanceReference(i);var p=reconstruct(host,world,serial,registry,reference);if(p==null||!p.plan.equals(d.plan))return null;
            var obs=NativeGearGenesisEvidence.inspect(host,world,serial,registry);if(obs==null||!i.equals(obs.commit().intent()))return null;
            var read=host.copyPrimarySlots(obs.commit());if(read==null)return null;var actual=new class_1799[41];for(int n=0;n<41;n++){var v=read.apply(n);if(v==null)return null;actual[n]=v.method_7972();}
            if(!NativeSignatureDebitEvidence.equal(actual,p.after)||!p.plan.afterInventoryDigest.equals(digest(i.owner(),actual,registry)))return null;
            var second=host.copyPrimarySlots(obs.commit());if(second==null)return null;for(int n=0;n<41;n++){var v=second.apply(n);if(v==null||!class_1799.method_7973(v,actual[n]))return null;}
            if(!d.equals(host.durableDispatchedPlan(world,serial))||!i.equals(host.durablePaidIntent(world,serial))||!obs.equals(NativeGearGenesisEvidence.inspect(host,world,serial,registry)))return null;
            var raw=wire(d,obs);return new Observed(d,obs,sha(raw),raw);
        }catch(Exception|LinkageError refused){return null;}
    }
}
