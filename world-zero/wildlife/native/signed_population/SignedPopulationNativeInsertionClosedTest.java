package origins.population.signed;

final class SignedPopulationNativeInsertionClosedTest {
    public static void main(String[] args){
        if(SignedPopulationNativeInsertion.arm(false,null,null,null,null)!=null
            ||SignedPopulationNativeInsertion.arm(true,null,null,null,null)!=null)
            throw new AssertionError("missing approved signed population issuer must fail closed");
        System.out.println("Signed Rushwater typed insert OFF/refuses missing real world/issuer/one-shot");
    }
}
