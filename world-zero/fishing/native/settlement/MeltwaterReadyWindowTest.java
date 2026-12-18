package origins.fishing;

import java.util.UUID;
import static origins.fishing.ReelSettlementTest.need;

final class MeltwaterReadyWindowTest {
    private static final UUID DEPLOY=new UUID(1,1),JOIN=new UUID(2,1),PLAYER=new UUID(3,1),FLOAT=new UUID(4,1);
    public static void main(String[] args) {
        var gate=new MeltwaterReadyWindow();
        var world=new Object(); var player=new Object(); var old=new Object(); var fresh=new Object();
        need(gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,100,0)==null,"no READY");
        var first=gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,100,30);
        need(first!=null&&first.lastTick()==129&&gate.requestOnce()&&!gate.requestOnce(),"first READY request only");
        need(gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,100,30)==first,"exact same frame instance before click");
        var second=gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,101,30);
        need(second!=first&&second.lastTick()==129&&!gate.requestOnce(),"tick ordering cannot extend native deadline");
        need(gate.sample(DEPLOY,world,player,fresh,JOIN,PLAYER,new UUID(4,2),101,25)==null,"same tick hook replacement revoked");
        var newer=gate.sample(DEPLOY,world,player,fresh,JOIN,PLAYER,new UUID(4,2),102,24);
        need(newer!=null&&gate.requestOnce(),"new exact observed hook next tick");
        need(gate.sample(DEPLOY,world,player,fresh,JOIN,PLAYER,new UUID(4,2),126,1)==null,"expired original deadline");
        gate.revoke();
        need(!gate.requestOnce(),"logout or disarm revoked current authority");
        need(gate.sample(DEPLOY,world,player,old,JOIN,PLAYER,FLOAT,130,41)==null,"invalid native window");
        System.out.println("PASS native countdown bound, same-tick identity, no deadline inflation, one request, replacement/logout and expiration");
    }
}
