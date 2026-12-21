package origins.partybond.root;
import static origins.partybond.root.NativeSnoruntSnowHollow.*;
import static origins.partybond.root.SnoruntSnowHollow.*;
final class NativeSnoruntSnowHollowTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=NativeSnoruntSnowHollow.candidateOnly(false,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),0,Step.AIM).state()==Status.OFF&&off.beforeNativeAbsorption(null,7,0)==7);
        for(float h:new float[]{Float.MIN_VALUE,.0001f,.01f,.1f,1,12.345f,2048}){
            int u=units(h)/10;float out=reduction(h,u);
            ok(out>0&&out<=h&&(double)h-out<=(double)u/65536);
        }
        ok(reduction(10,units(10)/10)==9&&CAST==8&&LIFE==140&&COOLDOWN==240&&ICD==80&&REDUCTION==10);
        System.out.println("PASS typed native F024 OFF: exact 10% conservative single operand, 8t/140t/240t/80t, absent authority no effect");
    }
}
