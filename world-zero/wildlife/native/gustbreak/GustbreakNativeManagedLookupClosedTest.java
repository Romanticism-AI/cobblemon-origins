package origins.gustbreak;

final class GustbreakNativeManagedLookupClosedTest {
    public static void main(String[] args){
        if(GustbreakNativeManagedLookup.candidateOnly(false,null,null,null,null)!=null
            ||GustbreakNativeManagedLookup.candidateOnly(true,null,null,null,null)!=null)
            throw new AssertionError("No real retained private native scope");
        System.out.println("Typed Gustbreak managed population join OFF/refuses missing retained native world");
    }
}
