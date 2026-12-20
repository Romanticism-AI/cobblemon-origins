package origins.partybond.root;

import java.util.Objects;
import java.util.UUID;

/** Pure finite server-side opt-in; the native adapter owns all observations. */
final class HunterSessionScope {
    static final int MAX_TICKS=1200;
    record Facts(boolean privateServer,boolean registryPlayer,boolean rostered,boolean nativeWhitelist,
                 boolean notOperator,boolean adventure,boolean loopback,boolean open,boolean encrypted,
                 boolean localTransport,boolean signedCurrent,boolean wildTarget) {
        boolean eligible(){return privateServer&&registryPlayer&&rostered&&nativeWhitelist&&notOperator&&adventure
            &&loopback&&open&&encrypted&&!localTransport&&signedCurrent&&wildTarget;}
    }
    record Seat(Object server,Object world,Object actor,Object connection,Object channel,Object signedSession,
                Object target,Object specimen,UUID actorId,UUID deployment,Object deploymentWitness,Facts facts,int tick) {
        boolean good(){return server!=null&&world!=null&&actor!=null&&connection!=null&&channel!=null&&signedSession!=null
            &&target!=null&&actor!=target&&specimen!=null&&valid(actorId)&&valid(deployment)
            &&deploymentWitness!=null&&facts!=null&&facts.eligible()&&tick>=0;}
        boolean same(Seat v){return v!=null&&server==v.server&&world==v.world&&actor==v.actor&&connection==v.connection
            &&channel==v.channel&&signedSession==v.signedSession&&target==v.target&&specimen==v.specimen
            &&Objects.equals(actorId,v.actorId)&&Objects.equals(deployment,v.deployment)&&deploymentWitness==v.deploymentWitness;}
    }
    record Grant(Seat seat,Object authorization,long generation,int until){}
    private Grant grant;
    private int lastTick=-1;
    // Generations must increase across observer rebuilds to fence the shared append-only host.
    private static long lastGeneration;
    private static synchronized long next(){return lastGeneration==Long.MAX_VALUE?0:++lastGeneration;}
    static boolean valid(UUID v){return v!=null&&!v.equals(new UUID(0,0));}
    synchronized Grant optIn(Seat first,Seat second,int duration){
        if(grant!=null||first==null||second==null||!first.good()||!second.good()||!first.same(second)
            ||first.tick!=second.tick||first.tick<lastTick||duration<1||duration>MAX_TICKS||first.tick>Integer.MAX_VALUE-duration)
            return null;
        long generation=next();
        if(generation==0)return null;
        lastTick=first.tick;
        return grant=new Grant(second,new Object(),generation,first.tick+duration);
    }
    synchronized Grant current(Seat sample){return current(sample,grant);}
    synchronized Grant current(Seat sample,Grant expected){
        if(grant==null||grant!=expected)return null;
        if(sample==null||!sample.good()||!grant.seat.same(sample)||sample.tick<lastTick||sample.tick>=grant.until){
            invalidate();
            return null;
        }
        lastTick=sample.tick;
        return grant;
    }
    synchronized Grant active(){return grant;}
    synchronized boolean revoke(Object tag){
        if(grant==null||tag!=grant.authorization)return false;
        invalidate();
        return true;
    }
    /** Fabric terminal callbacks can fire off tick. Compare exact void capability and
     * immutable identity witnesses without reading any native object on that thread. */
    synchronized boolean retireNative(Object server,Object world,Object actor,Object connection,Object target,
                                       Object specimen,Object session,UUID deployment,long generation,Object tag){
        if(grant==null||grant.generation!=generation||grant.authorization!=tag)return false;
        var seat=grant.seat;
        if(seat.server!=server||seat.world!=world||seat.actor!=actor||seat.connection!=connection||seat.target!=target
            ||seat.specimen!=specimen||seat.signedSession!=session||!Objects.equals(seat.deployment,deployment))return false;
        invalidate();
        return true;
    }
    synchronized void invalidate(){grant=null;}
}
