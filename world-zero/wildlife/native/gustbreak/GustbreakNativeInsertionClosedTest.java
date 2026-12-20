package origins.gustbreak;

final class GustbreakNativeInsertionClosedTest {
    public static void main(String[] unused){
        if(GustbreakNativeInsertion.arm(false,null,null,null,null)!=null
            ||GustbreakNativeInsertion.arm(true,null,null,null,null)!=null)
            throw new AssertionError("unprovisioned native Gustbreak insertion must stay closed");
        System.out.println("Gustbreak exact typed insertion OFF/refuses absent private issuer and retained queue");
    }
}
