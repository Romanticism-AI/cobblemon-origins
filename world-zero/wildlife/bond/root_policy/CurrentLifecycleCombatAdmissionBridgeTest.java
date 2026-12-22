package origins.partybond.root;
public final class CurrentLifecycleCombatAdmissionBridgeTest{
    public static void main(String[] ignored)throws Exception{
        var c=CurrentLifecycleCombatAdmissionBridge.candidateOnly(false,null,null);
        c.combatEndTickCandidate().onEndTick(null);if(c.retainCombatGate(null,null,null,null,0))throw new AssertionError();
        if(c.bindEvidence(null)||c.joined(null,null,null,0)||c.disconnected(null,null,null,0)||c.stillAdmitted(null,null,null,null,0)
            ||c.admission().current(null,null,null,0)!=null||c.claimGate(null,null,null,new Object(),0)||c.exclusiveGate(null,null,null,new Object(),0)
            ||c.verifiedRespawn(null,null,null,new Object(),0)!=null||c.verifiedWorldChange(null,null,null,new Object(),0)!=null||c.tickAuth(0))
            throw new AssertionError();
        if(c.inputGate(false,null,null,null,null).stage(new Object(),null,0).state()!=PrivateCombatInputScheduler.State.OFF)throw new AssertionError();
        try{c.inputGate(true,null,null,null,null);throw new AssertionError();}catch(java.io.IOException expected){}
        System.out.println("PASS typed current lifecycle combat bridge OFF, absent callback/party gate authority denied");
    }
}
