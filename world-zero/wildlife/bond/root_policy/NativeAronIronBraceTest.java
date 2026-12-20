package origins.partybond.root;
import static origins.partybond.root.NativeAronIronBrace.*;
public final class NativeAronIronBraceTest {
    private static void require(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception {
        var off=NativeAronIronBrace.candidateOnly(false,null,null,null,null,null,null,null,null);
        require(off.cast(new Object(),0,AronIronBrace.Step.START).state()==AronIronBrace.State.OFF);
        require(off.beforeNativeAbsorption(null,8,0)==8&&off.afterNativeDamage(null,0).state()==AronIronBrace.State.OFF);
        require(units(4)==4*SCALE&&units(Float.NaN)==-1&&units(-1)==-1&&units(2049)==-1);
        for(int percent:new int[]{20,32,25})for(float before:new float[]{.02344f,.875f,4,8,20,2048}){
            int reviewed=(int)(((long)units(before)*percent)/100);
            float after=conservative(before,reviewed);
            require(after<before&&after>0&&before-(double)after<=(double)reviewed/SCALE
                &&before-(double)after>=((double)reviewed/SCALE)-Math.ulp(before));
        }
        require(conservative(8,0)==8&&conservative(0,1)==0&&conservative(8,9*SCALE)==8);
        System.out.println("PASS typed Aron closed seam, 20/32/25 conservative amount conversion, no immunity");
    }
}
