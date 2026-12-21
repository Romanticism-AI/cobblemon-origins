package origins.partybond.root;
import static origins.partybond.root.NativeSeelDivingRescue.*;
import static origins.partybond.root.SeelDivingRescue.*;
public final class NativeSeelDivingRescueTest{
    private static void ok(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] ignored)throws Exception{
        var off=NativeSeelDivingRescue.candidateOnly(false,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),0,Step.AIM).status()==Status.OFF&&off.cast(new Object(),7,Step.FINISH).status()==Status.OFF);
        ok(healFloat(7800,10,20)>7.79f&&healFloat(7800,10,20)<=7.8d);
        ok(healFloat(5500,10,20)==5.5f&&healFloat(7800,19,20)==1f);
        ok(healFloat(1000,20,20)==0&&healFloat(1000,0,20)==0&&healFloat(1000,Float.NaN,20)==0);
        for(int amount:new int[]{1,101,1000,7800,12345}){
            float x=healFloat(amount,10,20);double expected=Math.min((double)amount/1000,10);
            ok(x<=expected&&expected-x<=Math.ulp(x));
        }
        ok(exactHeal(10,15.5f,20,5.5f)&&exactHeal(19,20,20,1));
        ok(!exactHeal(10,11,20,5.5f)&&!exactHeal(10,16,20,5.5f)&&!exactHeal(10,10,20,5.5f));
        var hidden=NativeSeelDivingRescue.hiddenSlowField();
        ok(hidden.getName().equals("field_21830")&&hidden.getType()==net.minecraft.class_1293.class&&java.lang.reflect.Modifier.isPrivate(hidden.getModifiers()));
        ok(WINDUP==7&&COOLDOWN==300);
        System.out.println("PASS typed F020 OFF, exact conservative native missing-HP cap and private rescue timing");
    }
}
