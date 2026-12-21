package origins.partybond.root;
public final class PrivateNativeAuthenticatedAdmissionTest{
    public static void main(String[] ignored){
        var a=PrivateNativeAuthenticatedAdmission.candidateOnly(false,null,null);
        if(a.tickAuth(0)||a.joined(null,new Object(),0)!=null||a.respawned(null,null,null,new Object(),0)!=null
            ||a.changedWorld(null,null,null,new Object(),0)!=null||a.disconnected(null,new Object(),0)
            ||a.current(null,null,null,0)!=null||a.claimGate(null,null,null,new Object(),0)
            ||a.exclusiveGate(null,null,null,new Object(),0))throw new AssertionError();
        try{PrivateNativeAuthenticatedAdmission.candidateOnly(true,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        System.out.println("PASS typed private authenticated admission OFF, absent native lifecycle and gate claims denied");
    }
}
