package origins.partybond.root;
import net.minecraft.class_1293;
import net.minecraft.class_1294;
/** Exact Yarn 1.21.1 native status readback; 5584 is duration, 5578 amplifier. */
final class NativeResistanceReceipt{
    private NativeResistanceReceipt(){}
    static boolean matchesValues(int actualDuration,int actualAmplifier,int expectedDuration,int expectedAmplifier){
        return expectedDuration>0&&expectedAmplifier>=0&&actualDuration==expectedDuration&&actualAmplifier==expectedAmplifier;
    }
    static boolean confirmed(boolean accepted,class_1293 effect,int ticks,int amplifier){
        if(!accepted&&effect==null)return false;
        if(accepted&&effect!=null&&effect.method_5579()==class_1294.field_5907&&matchesValues(effect.method_5584(),effect.method_5578(),ticks,amplifier))return true;
        throw new IllegalStateException("ambiguous native Resistance write/readback");
    }
}
