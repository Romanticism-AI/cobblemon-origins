package origins.fishing;

import java.util.UUID;
import static origins.fishing.ReelSettlementTest.need;

final class ClosedMeltwaterSessionTest {
    public static void main(String[] args) {
        var s=new ClosedMeltwaterSession(new UUID(500,88));
        Object p=new Object(),h=new Object(),c=new Object(),other=new Object();
        s.advance(p,h,c,true,42);
        need(s.current(p,h,c,true)==null,"config and manager alone cannot manufacture JOIN");
        s.observeJoin(p,h,c,false,42);
        s.advance(p,h,c,true,42);
        need(s.current(p,h,c,true)==null,"offline/unverified JOIN");
        s.observeJoin(p,h,c,true,42);
        need(s.current(p,h,c,true)==null,"Fabric JOIN precedes manager; no admission yet");
        s.advance(p,other,c,true,42);
        s.advance(p,h,c,false,42);
        need(s.current(p,h,c,true)==null,"wrong handler, absent map registration");
        s.advance(p,h,c,true,43);
        var original=s.current(p,h,c,true);
        need(original!=null&&s.current(p,h,c,false)==null,"recheck actual secure channel");
        s.observeJoin(p,other,c,true,43);
        need(s.current(p,other,c,true)==null&&s.current(p,h,c,true)==original,"no identity replacement");
        need(!s.leave(h,other)&&s.leave(h,c)&&s.current(p,h,c,true)==null,"exact disconnect only");
        s.observeJoin(p,h,other,true,44);
        s.advance(p,h,other,true,47);
        need(s.current(p,h,other,true)==null,"expired pending JOIN");
        s.observeJoin(p,h,other,true,50);
        need(s.leave(h,other),"disconnect invalidates pending JOIN too");
        s.advance(p,h,other,true,51);
        need(s.current(p,h,other,true)==null,"post-logout manager observation cannot promote");
        s.observeJoin(p,h,other,true,52);
        s.advance(p,h,other,true,52);
        need(s.current(p,h,other,true)!=null&&!s.current(p,h,other,true).equals(original),"new incarnation");
        s.retire(); s.observeJoin(p,h,c,true,53); s.advance(p,h,c,true,53);
        need(s.current(p,h,c,true)==null&&s.current(p,h,other,true)==null,"permanent retire");
        System.out.println("PASS staged early secure JOIN, mandatory later exact manager, no config admission, bound identity, expiry, logout, new incarnation and retirement");
    }
}
