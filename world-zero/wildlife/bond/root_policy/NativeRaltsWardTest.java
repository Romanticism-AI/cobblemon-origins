package origins.partybond.root;
public final class NativeRaltsWardTest{
    public static void main(String[] ignored)throws Exception{
        var a=NativeRaltsWard.candidateOnly(false,null,null,null,null,null,null,null,null);
        if(a.update(null,0,RaltsEmpathicWard.Step.WARD_FINISH).state()!=RaltsEmpathicWard.State.OFF)throw new AssertionError();
        var d=NativeRaltsWardDebit.candidateOnly(true,null,null,null,null,null);
        if(d.beforeNativeAbsorption(null,8,0)!=8||d.afterNativeDamage(null,0))throw new AssertionError();
        if(!NativeRaltsWardDebit.boundedReadback(20,2,19,0,3)||!NativeRaltsWardDebit.boundedReadback(20,0,20,0,0)
            ||NativeRaltsWardDebit.boundedReadback(20,2,17,0,3)||NativeRaltsWardDebit.boundedReadback(20,0,20,1,1)
            ||NativeRaltsWardDebit.boundedReadback(20,0,Float.NaN,0,1))throw new AssertionError();
        System.out.println("PASS typed native Ralts ward CAST/debit adapters closed without scope, exact reduced HP/absorption readback bound");
    }
}
