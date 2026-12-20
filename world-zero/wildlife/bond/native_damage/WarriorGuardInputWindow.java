package origins.partybond.root;

/** Pure native-trigger intake fence and one retained countdown step. */
final class WarriorGuardInputWindow{
    record Request(Object board,Object objective,Object sourceActor,Object actualActor,Object world,Object session,
                   int value,int vanillaReturned,boolean locked,boolean ordinaryCommandSource,boolean mixinReceipt,int tick){
       boolean valid(){
        return board!=null&&objective!=null&&sourceActor!=null&&sourceActor==actualActor&&world!=null&&session!=null
            &&value==1&&vanillaReturned==1&&locked&&ordinaryCommandSource&&mixinReceipt&&tick>=0;
       }
    }
    private final Thread thread=Thread.currentThread();
    private final Object board,objective,player,world,session;
    private int processed,accepted=-1;
    private long serial;
    private boolean closed;
    WarriorGuardInputWindow(Object board,Object objective,Object player,Object world,Object session,int initialTick){
        this.board=board;this.objective=objective;this.player=player;this.world=world;this.session=session;this.processed=initialTick;
    }
    long accept(Request r,int savedCooldown,boolean exactCourtAndLedger){
        if(closed||thread!=Thread.currentThread()||r==null||!r.valid()||!exactCourtAndLedger||r.board!=board||r.objective!=objective
            ||r.actualActor!=player||r.world!=world||r.session!=session||r.tick<processed||r.tick<=accepted
            ||savedCooldown!=0||serial==Long.MAX_VALUE)return -1;
        accepted=r.tick;return ++serial;
    }
    int decrement(int tick,int current){
        if(closed||thread!=Thread.currentThread()||tick<=processed||current<0||current>180)return current;
        processed=tick;
        return tick==accepted||current==0?current:current-1;
    }
    void close(){if(thread==Thread.currentThread())closed=true;}
}
