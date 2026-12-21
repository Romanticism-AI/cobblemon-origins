package origins.partybond.root;
final class NativeFletchlingGroundMotionTest{
    public static void main(String[] args)throws Exception{
        var off=NativeFletchlingGroundMotion.candidateOnly(false,null,null,null,null,null,null,null);
        if(off.begin(null,0)||off.advance(0)||off.read(null,0,0)!=null)throw new AssertionError();
        off.close();System.out.println("PASS F042 native motion custody OFF, no caller route or proc authority");
    }
}
