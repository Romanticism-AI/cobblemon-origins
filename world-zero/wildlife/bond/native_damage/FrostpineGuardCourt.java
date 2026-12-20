package origins.partybond.root;
import net.minecraft.class_2338;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_1308;
import net.minecraft.class_1299;
import net.minecraft.class_7923;

/** Pins all 79 original baked geometry witnesses, then narrows intake to the center of the western bed. */
final class FrostpineGuardCourt {
    static final String CANONICAL_WITNESS_SHA="65fab56a6bdfa5afd2819adb526b55f342a24a140b4956f85ac3d31722fd2cc8";
    record Expected(int x,int y,int z,String id){}
    private static final Expected[] EXPECTED={
        new Expected(-1296,104,-448,"minecraft:andesite"),
        new Expected(-1296,104,-447,"minecraft:andesite"),
        new Expected(-1296,104,-446,"minecraft:andesite"),
        new Expected(-1296,105,-448,"minecraft:air"),
        new Expected(-1296,105,-447,"minecraft:air"),
        new Expected(-1296,105,-446,"minecraft:air"),
        new Expected(-1296,106,-448,"minecraft:air"),
        new Expected(-1296,106,-447,"minecraft:air"),
        new Expected(-1296,106,-446,"minecraft:air"),
        new Expected(-1296,107,-448,"minecraft:air"),
        new Expected(-1296,107,-447,"minecraft:air"),
        new Expected(-1296,107,-446,"minecraft:air"),
        new Expected(-1295,104,-456,"minecraft:tuff"),
        new Expected(-1295,104,-455,"minecraft:andesite"),
        new Expected(-1295,104,-454,"minecraft:andesite"),
        new Expected(-1295,104,-448,"minecraft:andesite"),
        new Expected(-1295,104,-447,"minecraft:andesite"),
        new Expected(-1295,104,-446,"minecraft:andesite"),
        new Expected(-1295,105,-456,"minecraft:air"),
        new Expected(-1295,105,-455,"minecraft:air"),
        new Expected(-1295,105,-454,"minecraft:air"),
        new Expected(-1295,105,-451,"minecraft:air"),
        new Expected(-1295,105,-450,"minecraft:air"),
        new Expected(-1295,105,-449,"minecraft:air"),
        new Expected(-1295,105,-448,"minecraft:air"),
        new Expected(-1295,105,-447,"minecraft:air"),
        new Expected(-1295,105,-446,"minecraft:air"),
        new Expected(-1295,106,-456,"minecraft:air"),
        new Expected(-1295,106,-455,"minecraft:air"),
        new Expected(-1295,106,-454,"minecraft:air"),
        new Expected(-1295,106,-448,"minecraft:air"),
        new Expected(-1295,106,-447,"minecraft:air"),
        new Expected(-1295,106,-446,"minecraft:air"),
        new Expected(-1295,107,-456,"minecraft:air"),
        new Expected(-1295,107,-455,"minecraft:air"),
        new Expected(-1295,107,-454,"minecraft:air"),
        new Expected(-1295,107,-448,"minecraft:air"),
        new Expected(-1295,107,-447,"minecraft:air"),
        new Expected(-1295,107,-446,"minecraft:air"),
        new Expected(-1294,104,-456,"minecraft:andesite"),
        new Expected(-1294,104,-455,"minecraft:andesite"),
        new Expected(-1294,104,-454,"minecraft:andesite"),
        new Expected(-1294,104,-448,"minecraft:andesite"),
        new Expected(-1294,104,-447,"minecraft:andesite"),
        new Expected(-1294,104,-446,"minecraft:andesite"),
        new Expected(-1294,105,-456,"minecraft:air"),
        new Expected(-1294,105,-455,"minecraft:air"),
        new Expected(-1294,105,-454,"minecraft:air"),
        new Expected(-1294,105,-452,"minecraft:air"),
        new Expected(-1294,105,-451,"minecraft:air"),
        new Expected(-1294,105,-448,"minecraft:air"),
        new Expected(-1294,105,-447,"minecraft:air"),
        new Expected(-1294,105,-446,"minecraft:air"),
        new Expected(-1294,106,-456,"minecraft:air"),
        new Expected(-1294,106,-455,"minecraft:air"),
        new Expected(-1294,106,-454,"minecraft:air"),
        new Expected(-1294,106,-453,"minecraft:air"),
        new Expected(-1294,106,-452,"minecraft:air"),
        new Expected(-1294,106,-448,"minecraft:air"),
        new Expected(-1294,106,-447,"minecraft:air"),
        new Expected(-1294,106,-446,"minecraft:air"),
        new Expected(-1294,107,-456,"minecraft:air"),
        new Expected(-1294,107,-455,"minecraft:air"),
        new Expected(-1294,107,-454,"minecraft:air"),
        new Expected(-1294,107,-448,"minecraft:air"),
        new Expected(-1294,107,-447,"minecraft:air"),
        new Expected(-1294,107,-446,"minecraft:air"),
        new Expected(-1293,104,-456,"minecraft:andesite"),
        new Expected(-1293,104,-455,"minecraft:andesite"),
        new Expected(-1293,104,-454,"minecraft:andesite"),
        new Expected(-1293,105,-456,"minecraft:air"),
        new Expected(-1293,105,-455,"minecraft:air"),
        new Expected(-1293,105,-454,"minecraft:air"),
        new Expected(-1293,106,-456,"minecraft:air"),
        new Expected(-1293,106,-455,"minecraft:air"),
        new Expected(-1293,106,-454,"minecraft:air"),
        new Expected(-1293,107,-456,"minecraft:air"),
        new Expected(-1293,107,-455,"minecraft:air"),
        new Expected(-1293,107,-454,"minecraft:air")
    };
    static boolean playerPosition(double x,double y,double z){
        return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)&&Math.abs(x+1293.5)<=0.20
            &&Math.abs(y-105)<=0.025&&Math.abs(z+454.5)<=0.20;
    }
    static boolean anchorPosition(double x,double y,double z){
        return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)
            &&Math.hypot(x+1294.5,z+446.5)<=.62&&Math.abs(y-105)<=.025;
    }
    static boolean nativeCourt(class_3218 w,class_3222 p,class_1308 anchor){
        if(w==null||p==null||anchor==null||!p.method_24828()||p.method_37908()!=w||anchor.method_37908()!=w
            ||anchor.method_5864()!=class_1299.field_6074||!anchor.method_5987()
            ||!anchor.method_5752().contains("owad.frostpine_dummy")||!"minecraft:empty".equals(anchor.method_5989().method_29177().toString()))
            return false;
        var here=p.method_19538();var there=anchor.method_19538();
        if(!playerPosition(here.field_1352,here.field_1351,here.field_1350)
            ||!anchorPosition(there.field_1352,there.field_1351,there.field_1350))return false;
        return exactBakedWitnesses(w);
    }
    static boolean exactBakedWitnesses(class_3218 w){
        if(w==null)return false;
        for(var e:EXPECTED)if(!w.method_8398().method_12123(e.x>>4,e.z>>4))return false;
        for(var e:EXPECTED){
            var actual=w.method_8320(new class_2338(e.x,e.y,e.z)).method_26204();
            if(!e.id.equals(class_7923.field_41175.method_10221(actual).toString()))return false;
        }
        return true;
    }
    static int witnessCount(){return EXPECTED.length;}
}