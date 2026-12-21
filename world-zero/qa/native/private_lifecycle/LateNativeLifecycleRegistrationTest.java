package origins.qa.lifecycle;
final class LateNativeLifecycleRegistrationTest{
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    public static void main(String[] args)throws Exception{
        var f=new LateNativeLifecycleRegistration.Fence();int[] calls={0,0};
        need(!f.active());need(f.register(()->{need(!f.active());calls[0]++;},()->{need(!f.active());calls[1]++;}));
        need(f.active()&&calls[0]==1&&calls[1]==1);
        need(!f.register(()->calls[0]++,()->calls[1]++));f.retire();need(!f.active());
        var fail=new LateNativeLifecycleRegistration.Fence();
        need(!fail.register(()->calls[0]++,()->{throw new IllegalStateException();}));
        need(!fail.active()&&!fail.register(()->{},()->{}));
        var off=LateNativeLifecycleRegistration.register(false,null,null,null,null,null,null,null,null,null,null);
        need(!off.active()&&off.evidence()==null&&!off.current(null,null,0)&&!off.allows(null,null,java.util.UUID.randomUUID(),0));
        need(!off.allows(null,null,null,0));
        try{LateNativeLifecycleRegistration.register(true,null,null,null,null,null,null,null,null,null,null);throw new AssertionError("no actual authority");}
        catch(java.io.IOException expected){n++;}
        System.out.println("PASS "+n+" explicit private registration fence/partial failure/retirement; no live callbacks registered");
    }
}
