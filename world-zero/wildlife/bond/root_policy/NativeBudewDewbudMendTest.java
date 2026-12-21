package origins.partybond.root;
import static origins.partybond.root.BudewDewbudMend.*;
import static origins.partybond.root.NativeBudewDewbudMend.*;
final class NativeBudewDewbudMendTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=NativeBudewDewbudMend.candidateOnly(false,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),0,Step.AIM).state()==State.OFF&&off.due(new Object())==-1);
        ok(amount(1000,true,1000)==580&&amount(1000,false,1000)==820&&amount(1000,false,5)==5);
        ok(!receipt(null,new Object(),null,5,1,2,20,1,new Object(),new Object())&&CAST==5&&CD==160);
        System.out.println("PASS typed native F035 OFF, direct .82/.58H capped 5t/160t, missing auth and no-proc receipt refused");
    }
}
