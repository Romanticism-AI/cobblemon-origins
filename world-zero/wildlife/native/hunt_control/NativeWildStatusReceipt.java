package origins.hunt.control;
import net.minecraft.class_1291;
import net.minecraft.class_1293;
import net.minecraft.class_6880;

/** Shared exact readback for already-issued closed wildlife status candidates. No effects are written here. */
public final class NativeWildStatusReceipt {
    private NativeWildStatusReceipt(){}
    static boolean values(int duration,int amplifier,int expectedTicks,int expectedAmplifier){
        return expectedTicks>0&&expectedAmplifier>=0&&duration==expectedTicks&&amplifier==expectedAmplifier;
    }
    /** Pinned Yarn 1.21.1: method_5584=getDuration; method_5578=getAmplifier. */
    public static boolean exact(boolean accepted,class_1293 effect,class_6880<class_1291> status,int ticks,int amplifier){
        return accepted&&effect!=null&&status!=null&&effect.method_5579()==status
            &&values(effect.method_5584(),effect.method_5578(),ticks,amplifier);
    }
}
