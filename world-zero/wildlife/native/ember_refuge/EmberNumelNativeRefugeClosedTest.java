package origins.ember.refuge;

final class EmberNumelNativeRefugeClosedTest {
    public static void main(String[] args){
        if(EmberNumelNativeRefuge.arm(false,null,null,null,null,null)!=null
            ||EmberNumelNativeRefuge.arm(true,null,null,null,null,null)!=null)
            throw new AssertionError("missing exact independently admitted Moltres encounter must stay closed");
        System.out.println("Ember native Numel OFF/missing private managed encounter refused");
    }
}
