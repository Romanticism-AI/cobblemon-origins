package origins.nativeproof;
import net.minecraft.*;
/** Exact selected faction attribute primitive. No membership or gameplay admission. */
final class FactionHealthModifierPrimitive {
    enum Result{APPLIED,REMOVED,UNCHANGED,REFUSED,FOREIGN,HELD}
    record Modifier(class_1324 attribute,class_1322 exact){}
    record Applied(Result result,Modifier modifier){}
    static class_2960 id(){return class_2960.method_60654("origins_private:stage33_faction_health");}
    static boolean valid(class_1324 a){return a!=null&&a.method_6198()==class_5134.field_23716;}
    static boolean owns(Modifier m){return m!=null&&valid(m.attribute())&&m.exact()!=null&&m.attribute().method_6199(id())==m.exact()&&m.exact().comp_2447().equals(id())&&m.exact().comp_2449()==0.02&&m.exact().comp_2450()==class_1322.class_1323.field_6331;}
    static boolean ratio(double a,double b){return Double.isFinite(a)&&Double.isFinite(b)&&a>0&&b>=a&&Math.abs(b-a*1.02)<=Math.max(1e-12,Math.ulp(a)*16);}
    static Applied add(class_1324 a){
        if(!valid(a))return new Applied(Result.REFUSED,null);
        if(a.method_6199(id())!=null)return new Applied(Result.FOREIGN,null);
        var nbt=a.method_26839();double before=a.method_6194();if(!Double.isFinite(before)||before<=0||before*1.02>1024)return new Applied(Result.REFUSED,null);
        var mark=new class_1322(id(),0.02,class_1322.class_1323.field_6331);var lease=new Modifier(a,mark);
        try{a.method_26835(mark);if(owns(lease)&&ratio(before,a.method_6194())&&nbt.equals(a.method_26839()))return new Applied(Result.APPLIED,lease);}
        catch(RuntimeException|LinkageError uncertain){/* uncertain callback */}
        try{if(owns(lease))a.method_6200(id());}catch(RuntimeException|LinkageError uncertain){}
        return new Applied(Result.HELD,owns(lease)?lease:null);
    }
    static Result remove(Modifier m){
        if(!owns(m))return Result.FOREIGN;
        var a=m.attribute();var nbt=a.method_26839();double before=a.method_6194();
        try{return a.method_6200(id())&&a.method_6199(id())==null&&nbt.equals(a.method_26839())&&ratio(a.method_6194(),before)?Result.REMOVED:Result.HELD;}
        catch(RuntimeException|LinkageError uncertain){return Result.HELD;}
    }
}
