package origins.ember.refuge;

final class EmberNumelNativeRefugeClosedTest {
    public static void main(String[] args){
        if(EmberNumelNativeRefuge.arm(false,null,null,null,null,null)!=null
            ||EmberNumelNativeRefuge.arm(true,null,null,null,null,null)!=null
            ||EmberNumelNativeRefuge.armCurrent(true,null,null,null,null,null,null)!=null
            ||((EmberNumelNativeRefuge.PrivateEncounter)(a,b,c,d,e)->null).approvedCurrentMap(null,null,null,null,null,null,0))
            throw new AssertionError("missing exact independently admitted Moltres encounter must stay closed");
        if(!EmberNumelNativeRefuge.profile(3,1)||!EmberNumelNativeRefuge.profile(3,10)||EmberNumelNativeRefuge.profile(3,0)
            ||EmberNumelNativeRefuge.profile(3,11)||EmberNumelNativeRefuge.profile(1,4))throw new AssertionError("current issued realm/level mismatch");
        if(EmberNumelNativeRefuge.armCommercial(true,null,null,null,null,null,null)!=null
            ||((EmberNumelNativeRefuge.PrivateEncounter)(a,b,c,d,e)->null).approvedCommercialMap(null,null,null,null,null,null,0))
            throw new AssertionError("missing V5 native independent authority");
        System.out.println("Ember native Numel OFF/missing private managed encounter refused");
    }
}
