package origins.partybond.root;
public final class NativeEarnedTalentLedgerTest{
    public static void main(String[] ignored){
        var off=NativeEarnedTalentLedger.candidateOnly(false,null,null,null,null);
        if(off.current(0)!=null||off.stillCurrent(null,0)||NativeEarnedTalentLedger.readExisting(null,null)!=null)throw new AssertionError();
        try{NativeEarnedTalentLedger.candidateOnly(true,null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(NativeEarnedTalentLedger.eligibleTalentGate(0,true)||!NativeEarnedTalentLedger.eligibleTalentGate(1,true)
            ||!NativeEarnedTalentLedger.eligibleTalentGate(0,false)||!NativeEarnedTalentLedger.eligibleTalentGate(1,false)
            ||NativeEarnedTalentLedger.eligibleTalentGate(Integer.MIN_VALUE,false)||NativeEarnedTalentLedger.eligibleTalentGate(2,false)
            ||NativeEarnedTalentLedger.candidateProfileOnly(false,null,null,null,null).current(0)!=null)throw new AssertionError();
        System.out.println("PASS typed read-only earned profile revision OFF, absent native admission/score denied");
    }
}
