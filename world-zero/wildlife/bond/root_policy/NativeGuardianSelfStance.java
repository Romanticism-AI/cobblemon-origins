package origins.partybond.root;

import net.minecraft.*;

/** Exact F081/F083 Stage II 0.22 candidate stance operands and transient
 * self-movement penalty. Independent ID from incoming hostile movement slows
 * so a stance cannot erase an existing enemy status. No native actor/cast,
 * authority, cooldown grant or automatic activation here. */
final class NativeGuardianSelfStance {
    enum Kind {
        RHYHORN_HOLD_LINE("F081",6,300,80,23,25,55),
        SANDSHREW_DEFENSE_CURL("F083",6,200,40,32,35,180);
        final String family;final int cast,cooldown,duration,mitigation,penalty,halfAngle;
        Kind(String f,int c,int cd,int d,int mit,int p,int angle){family=f;cast=c;cooldown=cd;duration=d;mitigation=mit;penalty=p;halfAngle=angle;}
        boolean active(long entry,long now){return entry>=0&&entry<=Long.MAX_VALUE-duration&&now>=entry&&now<entry+duration;}
    }
    enum Result{APPLIED,REMOVED,FOREIGN,REFUSED,UNKNOWN}
    static final class Lease{
        private final class_1324 attribute;private final class_1322 modifier;private final Kind kind;
        private Lease(class_1324 a,class_1322 m,Kind k){attribute=a;modifier=m;kind=k;}
        Kind kind(){return kind;}
    }
    record Applied(Result result,Lease lease){}
    static class_2960 id(){return class_2960.method_60654("origins_private:guardian_self_stance_penalty");}
    private static boolean valid(class_1324 a){return a!=null&&a.method_6198()==class_5134.field_23719;}
    static float guardOperand(Kind kind,float stock,int strongestExactOther,boolean directOrdinary,boolean scripted,double relativeDegrees){
        if(kind==null||!Float.isFinite(stock)||stock<=0||strongestExactOther<0||strongestExactOther>100||strongestExactOther>=kind.mitigation||!directOrdinary||scripted||!Double.isFinite(relativeDegrees)||Math.abs(relativeDegrees)>kind.halfAngle)return stock;
        double exact=(double)stock*(100-kind.mitigation)/100.0;float rounded=(float)exact;
        return rounded<exact?Math.nextUp(rounded):rounded;
    }
    private static boolean ratio(double original,double actual,int reduction){return Double.isFinite(original)&&Double.isFinite(actual)&&original>0&&actual>0&&Math.abs(actual-original*(100-reduction)/100.0)<=Math.max(1e-12,16*Math.ulp(original));}
    static boolean owns(Lease l){
        return l!=null&&valid(l.attribute)&&l.modifier!=null&&l.attribute.method_6199(id())==l.modifier&&l.modifier.comp_2447().equals(id())&&l.modifier.comp_2450()==class_1322.class_1323.field_6331&&l.modifier.comp_2449()==-l.kind.penalty/100.0;
    }
    static Applied apply(class_1324 a,Kind kind){
        if(kind==null||!valid(a))return new Applied(Result.REFUSED,null);
        if(a.method_6199(id())!=null)return new Applied(Result.FOREIGN,null);
        var durable=a.method_26839();double base=a.method_6194();
        if(!Double.isFinite(base)||base<=0)return new Applied(Result.REFUSED,null);
        var marker=new class_1322(id(),-kind.penalty/100.0,class_1322.class_1323.field_6331);var l=new Lease(a,marker,kind);
        try{a.method_26835(marker);if(owns(l)&&ratio(base,a.method_6194(),kind.penalty)&&durable.equals(a.method_26839()))return new Applied(Result.APPLIED,l);}catch(RuntimeException|LinkageError denied){/* may mutate before callback fails */}
        try{if(owns(l))a.method_6200(id());}catch(RuntimeException|LinkageError retained){}
        return new Applied(Result.UNKNOWN,owns(l)?l:null);
    }
    static Result remove(Lease l){
        if(l==null||!valid(l.attribute))return Result.REFUSED;
        if(!owns(l))return Result.FOREIGN;
        try{var a=l.attribute;var durable=a.method_26839();double before=a.method_6194();boolean erased=a.method_6200(id());double restored=a.method_6194();
            return erased&&a.method_6199(id())==null&&ratio(restored,before,l.kind.penalty)&&durable.equals(a.method_26839())?Result.REMOVED:Result.UNKNOWN;}
        catch(RuntimeException|LinkageError denied){return Result.UNKNOWN;}
    }
    private NativeGuardianSelfStance(){}
}
