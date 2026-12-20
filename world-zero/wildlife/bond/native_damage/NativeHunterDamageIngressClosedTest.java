package origins.partybond.root;

/** No native world or admitted account is manufactured by this compile-reference test. */
final class NativeHunterDamageIngressClosedTest {
    public static void main(String[] args)throws Exception{
        if(NativeHunterDamageIngress.candidateOnly(false,null,null,null,null,null,null)!=null)
            throw new AssertionError("disabled unexpectedly created a listener");
        try{
            NativeHunterDamageIngress.candidateOnly(true,null,null,null,null,null,null);
            throw new AssertionError("missing trusted host accepted");
        }catch(IllegalArgumentException expected){
            System.out.println("closed factory refused activation without exact native scope; no listeners registered");
        }
    }
}
