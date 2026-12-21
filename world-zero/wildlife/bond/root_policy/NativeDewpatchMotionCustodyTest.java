package origins.partybond.root;
final class NativeDewpatchMotionCustodyTest{
    public static void main(String[] args)throws Exception{
        var off=NativeDewpatchMotionCustody.candidateOnly(false,null,null,null,null);
        if(off.begin(null,0)||off.observe(0)||off.finish(null,0)!=null)throw new AssertionError();
        try{NativeDewpatchMotionCustody.candidateOnly(true,null,null,null,null);throw new AssertionError();}
        catch(java.io.IOException expected){}
        // Exact native correction fields are present in the pinned handler. No player, packet, movement or correction fabricated.
        if(NativeTeleportReceipt.exact()==null)throw new AssertionError();
        System.out.println("PASS native Dewpatch read-only motion custody ABI, absent actual provider refuses");
    }
}
