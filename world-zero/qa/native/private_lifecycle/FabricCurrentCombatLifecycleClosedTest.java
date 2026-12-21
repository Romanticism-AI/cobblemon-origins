package origins.qa.lifecycle;
final class FabricCurrentCombatLifecycleClosedTest {
    public static void main(String[] ignored)throws Exception{
        int[] notices={0};
        var observer=new CombatLifecycleEvidence.Observer(){
            public void joined(CombatLifecycleEvidence e,net.minecraft.server.MinecraftServer s,net.minecraft.class_3244 h,Object w,int t){notices[0]++;}
            public void disconnected(CombatLifecycleEvidence e,net.minecraft.server.MinecraftServer s,net.minecraft.class_3244 h,Object w,int t){notices[0]++;}
        };
        var c=FabricPrivateLifecycle.currentCombatCandidateOnly(false,null,null,null,null,null,null,null,null,observer);
        c.lifecycle().join().onPlayReady(null,null,null);c.lifecycle().disconnect().onPlayDisconnect(null,null);
        if(notices[0]!=0||c.evidence().isCurrentFactory()||c.evidence().boundTo(null)||c.evidence().verifyJoin(null,null,new Object(),0)||c.evidence().verifyDisconnect(null,null,new Object(),0)
            ||c.evidence().current(null,null,null,null,0))throw new AssertionError();
        try{FabricPrivateLifecycle.currentCombatCandidateOnly(true,null,null,null,null,null,null,null,null,observer);throw new AssertionError();}
        catch(java.io.IOException expected){}
        System.out.println("PASS current lifecycle combat callbacks OFF, absent exact host refused; no callbacks registered.");
    }
}
