package origins.partybond.root;

import java.util.IdentityHashMap;
/** Pure ordered native input window: same-tick recipient withdrawal wins over any queued cast. */
final class PriestAidInputWindow {
    record Seat(Object player,Object connection,Object session,boolean caster){
        boolean valid(){return player!=null&&connection!=null&&session!=null;}
        boolean same(Seat s){return s!=null&&player==s.player&&connection==s.connection&&session==s.session&&caster==s.caster;}
    }
    record Opt(Seat seat,Object token,int expires){}
    record Cast(Seat seat,Object operation,long serial,int tick){}
    record Input(Object board,Object objective,Seat seat,Object source,int value,int returned,boolean locked,
                 boolean ordinaryCommandSource,boolean exactNativeHook,int tick){}
    private final Thread worker=Thread.currentThread();
    private final Object board,objective;
    private final Seat caster;
    private final IdentityHashMap<Object,Opt> consent=new IdentityHashMap<>();
    private final IdentityHashMap<Object,Integer> withdrawn=new IdentityHashMap<>();
    private int last=-1,acceptedCastTick=-1;private long seq;private Cast pending;private boolean retired;
    PriestAidInputWindow(Object board,Object objective,Seat caster){this.board=board;this.objective=objective;this.caster=caster;}
    private boolean advance(int t){
        if(retired||Thread.currentThread()!=worker||t<0||t<last||t>Integer.MAX_VALUE-600)return false;
        if(t>last){last=t;pending=null;withdrawn.clear();consent.values().removeIf(x->t>=x.expires);}
        return true;
    }
    boolean accept(Input x,boolean authenticatedEnrolled,int cd) {
        if(x==null||!advance(x.tick)||!authenticatedEnrolled||x.board!=board||x.objective!=objective||x.seat==null
            ||!x.seat.valid()||x.seat.player!=x.source||!x.locked||!x.ordinaryCommandSource||!x.exactNativeHook
            ||x.returned!=x.value||x.value<1||x.value>3)return false;
        var p=x.seat;
        if(x.value==3){
            if(!caster.same(p)||cd!=0||acceptedCastTick==x.tick||pending!=null||seq==Long.MAX_VALUE)return false;
            acceptedCastTick=x.tick;pending=new Cast(p,new Object(),++seq,x.tick);return true;
        }
        if(p.caster||p.player==caster.player)return false;
        if(x.value==2){
            if(withdrawn.size()>=8&&!withdrawn.containsKey(p.player))return false;
            withdrawn.put(p.player,x.tick);consent.remove(p.player);return true;
        }
        if(withdrawn.containsKey(p.player)||consent.size()>=8&&!consent.containsKey(p.player))return false;
        consent.put(p.player,new Opt(p,new Object(),x.tick+600));return true;
    }
    Opt opted(Seat p,int t){
        if(!advance(t)||p==null||withdrawn.containsKey(p.player))return null;
        var a=consent.get(p.player);
        return a!=null&&a.seat.same(p)?a:null;
    }
    Cast pending(int t){return advance(t)?pending:null;}
    void acknowledged(Object operation){
        if(Thread.currentThread()==worker&&!retired&&pending!=null&&pending.operation==operation)pending=null;
    }
    void retireSeat(Object p){if(Thread.currentThread()==worker){consent.remove(p);withdrawn.remove(p);}}
    void close(){if(Thread.currentThread()==worker){retired=true;pending=null;consent.clear();withdrawn.clear();}}
}
