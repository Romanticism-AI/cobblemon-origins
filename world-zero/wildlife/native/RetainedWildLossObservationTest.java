package origins.nativeproof;
public final class RetainedWildLossObservationTest {
    public static void main(String[] args) throws Exception {
        check(RetainedWildLossObservation.isEligibleDirection("VICTORY",true,true,true,false));
        for(String outcome:new String[]{"FORFEIT","FLED","STOPPED","CAPTURE",null})
            check(!RetainedWildLossObservation.isEligibleDirection(outcome,true,true,true,false));
        check(!RetainedWildLossObservation.isEligibleDirection("VICTORY",false,true,true,false));
        check(!RetainedWildLossObservation.isEligibleDirection("VICTORY",true,false,true,false));
        check(!RetainedWildLossObservation.isEligibleDirection("VICTORY",true,true,false,false));
        check(!RetainedWildLossObservation.isEligibleDirection("VICTORY",true,true,true,true));
        Object exact=new Object(),replace=new Object();
        check(WildDropEndObserver.exactOriginal(exact,exact));
        check(!WildDropEndObserver.exactOriginal(exact,replace));
        check(!WildDropEndObserver.exactOriginal(null,null));
        final RetainedWildLossObservation.Host closed=new RetainedWildLossObservation.Host(){
            public boolean privateOnlineServerThread(){return false;}
            public long nativeTick(){throw new AssertionError("public factory reached tick");}
            public java.util.Optional<RetainedWildLossObservation.Reservation> resolve(
                    Object player,Object entity,java.util.UUID specimen,java.util.UUID participant,java.util.UUID battle) {
                throw new AssertionError("public factory reached native authority");
            }
        };
        try {
            RetainedWildLossObservation.openPrivate(closed,RetainedWildLossObservationTest.class.getClassLoader());
            throw new AssertionError("untrusted host opened");
        } catch(IllegalStateException blocked) {
            check("private online host only".equals(blocked.getMessage()));
        }
        System.out.println("Retained wild loss controls passed; no runtime or native client.");
    }
    private static void check(boolean value) {
        if(!value)throw new AssertionError("unexpected retained-wild decision");
    }
}
