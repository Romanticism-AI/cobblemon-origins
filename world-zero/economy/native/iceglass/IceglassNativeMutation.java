package origins.iceglass;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import net.minecraft.class_1799;
import net.minecraft.class_2522;
import net.minecraft.class_2509;
import net.minecraft.class_7225;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Closed native mutation candidate. No registration, save implementation, or grant authority. */
final class IceglassNativeMutation {
    record Plan(UUID nonce,IceglassNativeRead.Seat beforeSeat,int selected,
                String beforeSha,String afterSha,List<IceglassNativeRead.Cell> before,List<IceglassNativeRead.Cell> after){
        Plan {
            before=Collections.unmodifiableList(new ArrayList<>(before));
            after=Collections.unmodifiableList(new ArrayList<>(after));
        }
    }
    record DurableProof(String fileSha,IceglassNativeRead.Saved record){}
    interface Host extends IceglassNativeRead.Host {
        /** Verify the immutable plan from durable STARTED journal and exclusive frozen native seat.
         * Must prevent all competing inventory/save/disconnect actions until receipt settlement.
         * No command/tag/packet or inventory snapshot alone can grant this.
         */
        boolean sealedStartedFrozen(class_3218 world,class_3222 player,Plan plan);
        /** Call the closed Fabric receipt adapter on the server thread. This only returns a native
         * save ticket, never delivery proof. Independently schedule forced readback off-thread
         * and retain quarantine until durable ledger acknowledgement.
         */
        IceglassFabricReceipt.SaveTicket beginNativeSave(class_3218 world,class_3222 player,Plan plan);
        void quarantine(class_3218 world,class_3222 player,Plan plan);
    }
    private final Host host;
    private IceglassNativeMutation(Host host){this.host=host;}
    static IceglassNativeMutation explicitReview(boolean allowed,Host host){
        return new IceglassNativeMutation(allowed?java.util.Objects.requireNonNull(host):null);
    }
    static boolean sameFrozenSeat(IceglassNativeRead.Seat original,IceglassNativeRead.Seat now){
        return original!=null&&now!=null&&original.owner().equals(now.owner())&&original.session().equals(now.session())
            &&original.world().equals(now.world())&&original.geometry().equals(now.geometry())&&original.revision()==now.revision()&&now.tick()>=original.tick()&&now.tick()-original.tick()<=40;
    }
    static boolean valid(Plan p){
        return p!=null&&IceglassNativeRead.uuid(p.nonce())&&p.beforeSeat()!=null
            &&IceglassNativeRead.uuid(p.beforeSeat().owner())&&IceglassNativeRead.uuid(p.beforeSeat().session())&&IceglassNativeRead.uuid(p.beforeSeat().world())
            &&(IceglassAdmission.GEOMETRY.equals(p.beforeSeat().geometry())||IceglassAdmission.CURRENT_GEOMETRY.equals(p.beforeSeat().geometry()))&&p.beforeSeat().revision()>=0&&p.beforeSeat().revision()<Long.MAX_VALUE&&p.selected()>=0&&p.selected()<9
            &&IceglassNativeRead.hash(p.beforeSha())&&IceglassNativeRead.hash(p.afterSha())&&p.before().size()==41&&p.after().size()==41
            &&!p.before().equals(p.after());
    }
    static class_1799[] prepare(Plan plan,class_1799[] original,class_7225.class_7874 registry){
        if(!valid(plan)||original==null||original.length!=41||registry==null)return null;
        try{
            var read=IceglassNativeRead.read(i->original[i],plan.selected(),registry);
            if(!plan.before().equals(read))return null;
            class_1799[] next=new class_1799[41];
            var ops=registry.method_57093(class_2509.field_11560);
            for(int i=0;i<41;i++){
                var b=plan.before().get(i);var a=plan.after().get(i);
                if(java.util.Objects.equals(a,b)){next[i]=original[i].method_7972();continue;}
                if(a==null){
                    if(i>=36||b==null||b.material()==null)return null;
                    next[i]=class_1799.field_8037;continue;
                }
                if(a.count()<1||a.count()>64)return null;
                if(b!=null&&a.unitDigest().equals(b.unitDigest())){
                    if(i>=36||b.material()==null||!b.material().equals(a.material())||a.count()>=b.count())return null;
                    next[i]=original[i].method_46651(a.count());continue;
                }
                if(i>=36)return null;
                if(b!=null&&(i!=plan.selected()||b.pick()==null||a.pick()==null||
                        !b.pick().owner().equals(a.pick().owner())||!b.pick().serial().equals(a.pick().serial())))return null;
                String text;
                if(a.material()!=null&&a.material()>=0&&a.material()<6&&a.pick()==null)text=IceglassNativeRead.materialText(a.material());
                else if(a.pick()!=null&&a.material()==null&&a.count()==1
                        &&a.pick().owner().equals(plan.beforeSeat().owner()))text=IceglassNativeRead.pickText(a.pick().owner(),a.pick().serial(),a.pick().uses());
                else return null; // no opaque item can be conjured or substituted
                next[i]=class_1799.field_24671.parse(ops,class_2522.method_10718(text)).getOrThrow().method_46651(a.count());
            }
            var projected=IceglassNativeRead.read(i->next[i],plan.selected(),registry);
            return plan.after().equals(projected)?next:null;
        }catch(Exception|LinkageError invalid){return null;}
    }
    IceglassFabricReceipt.SaveTicket commit(class_3218 world,class_3222 player,Plan plan){
        if(host==null||world==null||player==null||!valid(plan))return null;
        boolean started=false;
        try{
            var current=IceglassNativeRead.explicitReview(true,host).capture(world,player);
            if(current==null||!sameFrozenSeat(plan.beforeSeat(),current.seat())||current.selected()!=plan.selected()
                    ||!current.cells().equals(plan.before())||!host.sealedStartedFrozen(world,player,plan))return null;
            var inv=player.method_31548();var original=new class_1799[41];
            for(int i=0;i<41;i++)original[i]=inv.method_5438(i).method_7972();
            var next=prepare(plan,original,world.method_30349());
            if(next==null||!host.sealedStartedFrozen(world,player,plan))return null;
            started=true;
            for(int i=0;i<41;i++)if(!class_1799.method_7973(original[i],next[i]))inv.method_5447(i,next[i]);
            inv.method_5431();
            if(inv.field_7545!=plan.selected()||!plan.after().equals(IceglassNativeRead.read(i->inv.method_5438(i),plan.selected(),world.method_30349())))
                throw new IllegalStateException("native changed slots did not match sealed plan");
            var ticket=host.beginNativeSave(world,player,plan);
            if(ticket==null||!plan.equals(ticket.plan())||Thread.currentThread()!=ticket.serverThread())
                throw new IllegalStateException("native save ticket missing");
            return ticket; // no delivery proof; off-thread forced readback still required
        }catch(RuntimeException|LinkageError uncertain){
            if(started)host.quarantine(world,player,plan);
            // No blind rollback or second native mutation. Ledger STARTED stays held.
            return null;
        }
    }
    static boolean matches(Plan p,DurableProof v){
        if(!valid(p)||v==null||!IceglassNativeRead.hash(v.fileSha())||v.record()==null)return false;
        var r=v.record();var seat=p.beforeSeat();
        return p.nonce().equals(r.nonce())&&seat.owner().equals(r.owner())&&seat.session().equals(r.session())&&seat.world().equals(r.world())
            &&r.revision()==seat.revision()+1&&p.beforeSha().equals(r.beforeSha())&&p.afterSha().equals(r.afterSha())
            &&seat.geometry().equals(r.geometry())&&p.selected()==r.selected()&&p.after().equals(r.cells());
    }
}
