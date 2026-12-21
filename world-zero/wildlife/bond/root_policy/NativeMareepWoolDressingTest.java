package origins.partybond.root;
import static origins.partybond.root.NativeMareepWoolDressing.*;
final class NativeMareepWoolDressingTest{
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
        if(off.cast(new Object(),1,Step.AIM).state()!=State.OFF||off.charges(1)!=0||CAST!=4||CD!=100||nominal(1000)!=830||nominal(0)!=0)throw new AssertionError();
        System.out.println("PASS F048 closed 4t/100t Wool Dressing 83% H, no OFF Fleece grant");
    }
}
