package origins.partybond.root;
final class NativeBagonSweepObservationTest{
    public static void main(String[] args)throws Exception{var off=NativeBagonSweepObservation.candidateOnly(false,null,null,null,null,null,null,null);if(off.read(new Object(),1)!=null||off.boundTo(null,null,null))throw new AssertionError();System.out.println("PASS F064 exact native forward sweep observation OFF, no position/damage write");}
}
