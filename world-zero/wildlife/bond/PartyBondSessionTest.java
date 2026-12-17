package origins.partybond;

import java.util.UUID;
import static origins.partybond.PidgeyPartyBond.*;

final class PartyBondSessionTest {
    private static final UUID A=new UUID(1,1), B=new UUID(1,2), P=new UUID(1,3), Q=new UUID(1,4);
    private static final Lead PIDGEY=new Lead(A,A,P,"cobblemon:pidgey");
    private static Session session(Object p,Object c) { return new Session(p,c); }
    private static Decision next(Lease old,Session s,boolean reset,boolean request,boolean cast,Lead lead) {
        return advance(A,old,s,reset,request,cast,lead);
    }
    private static void assertState(Decision d,UUID id,boolean cast) {
        if (!java.util.Objects.equals(d.lease()==null ? null:d.lease().pokemon(),id) || d.cast()!=cast)
            throw new AssertionError("unsafe private Bond transition");
    }
    public static void main(String[] args) {
        Object p=new Object(), c=new Object();
        Session real=session(p,c), reconnect=session(p,new Object()), replaced=session(new Object(),c);
        Decision unbound=next(null,real,false,false,true,PIDGEY);
        assertState(unbound,null,false);
        Decision accepted=next(null,real,false,true,true,PIDGEY);
        assertState(accepted,P,false); // Never cast from the first request.
        Lease lease=accepted.lease();
        assertState(next(lease,session(p,c),false,false,true,PIDGEY),P,true);
        assertState(next(lease,real,false,false,false,PIDGEY),P,false);
        assertState(next(lease,reconnect,false,false,true,PIDGEY),null,false);
        assertState(next(lease,reconnect,false,true,true,PIDGEY),P,false);
        assertState(next(lease,replaced,false,false,true,PIDGEY),null,false);
        assertState(next(lease,null,false,true,true,PIDGEY),null,false);
        assertState(next(lease,session(p,null),false,true,true,PIDGEY),null,false);
        assertState(next(lease,real,true,true,true,PIDGEY),null,false);
        assertState(next(lease,real,false,true,true,new Lead(B,A,P,"cobblemon:pidgey")),null,false);
        assertState(next(lease,real,false,true,true,new Lead(A,B,P,"cobblemon:pidgey")),null,false);
        assertState(next(lease,real,false,true,true,new Lead(A,A,Q,"cobblemon:pidgey")),null,false);
        assertState(next(lease,real,false,true,true,new Lead(A,A,P,"cobblemon:pidgeotto")),null,false);
        System.out.println("14 authenticated-session state-contract cases passed (no actual network/player).");
    }
}
