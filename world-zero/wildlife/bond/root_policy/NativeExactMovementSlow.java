package origins.partybond.root;

import net.minecraft.class_1322;
import net.minecraft.class_1324;
import net.minecraft.class_2960;
import net.minecraft.class_5134;

/** OFF native attribute primitive for exact graded F023/F037 slow; caller must provide independent expiry and same-entity ownership. */
final class NativeExactMovementSlow {
    enum Result { APPLIED, REMOVED, FOREIGN, REFUSED, UNKNOWN }
    record Lease(class_1324 nativeAttribute,class_1322 exactModifier,int percent){}
    record Applied(Result result,Lease lease){}
    static class_2960 id(){return class_2960.method_60654("origins_private:exclusive_movement_slow");}
    private static boolean valid(class_1324 a){return a!=null&&a.method_6198()==class_5134.field_23719;}
    private static boolean provenRatio(double before,double after,int percent){
        return Double.isFinite(before)&&Double.isFinite(after)&&before>0&&after>=0
            &&Math.abs(after-before*(100-percent)/100.0)<=Math.max(1e-12,Math.ulp(before)*16);
    }
    static boolean owns(Lease lease){
        return lease!=null&&valid(lease.nativeAttribute)&&lease.exactModifier!=null
            &&lease.nativeAttribute.method_6199(id())==lease.exactModifier
            &&lease.exactModifier.comp_2447().equals(id())&&lease.exactModifier.comp_2450()==class_1322.class_1323.field_6331
            &&lease.exactModifier.comp_2449()==-lease.percent/100.0;
    }
    static boolean supportedPercent(int p){return switch(p){case 5,7,8,9,10,12,15,18,20,22,24,25,30,35->true;default->false;};}
    static Applied add(class_1324 a,int percent){
        if(!valid(a)||!supportedPercent(percent))return new Applied(Result.REFUSED,null);
        if(a.method_6199(id())!=null)return new Applied(Result.FOREIGN,null);
        var beforeNbt=a.method_26839();
        double before=a.method_6194();
        if(!Double.isFinite(before)||before<=0)return new Applied(Result.REFUSED,null);
        var marker=new class_1322(id(),-percent/100.0,class_1322.class_1323.field_6331);
        var lease=new Lease(a,marker,percent);
        try{
            a.method_26835(marker); // transient modifier only, not persisted
            if(owns(lease)&&provenRatio(before,a.method_6194(),percent)&&beforeNbt.equals(a.method_26839()))
                return new Applied(Result.APPLIED,lease);
        }catch(RuntimeException|LinkageError uncertain){/* may have inserted before callback failed */}
        // Remove only exact identity authored in this invocation; never clear unknown or foreign status.
        try{if(owns(lease))a.method_6200(id());}catch(RuntimeException|LinkageError uncertain){}
        return new Applied(Result.UNKNOWN,owns(lease)?lease:null);
    }
    static Result remove(Lease lease){
        if(lease==null||!valid(lease.nativeAttribute()))return Result.REFUSED;
        var a=lease.nativeAttribute();
        if(!owns(lease))return Result.FOREIGN;
        var nbt=a.method_26839();double before=a.method_6194();
        boolean removed=a.method_6200(id());
        double after=a.method_6194();
        if(!removed||a.method_6199(id())!=null||!nbt.equals(a.method_26839()))return Result.UNKNOWN;
        // Other systems may change unrelated modifiers over the lease; compare only before/after this removal.
        return provenRatio(after,before,lease.percent)?Result.REMOVED:Result.UNKNOWN;
    }
    private NativeExactMovementSlow(){}
}
