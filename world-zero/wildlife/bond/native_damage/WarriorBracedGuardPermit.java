package origins.partybond.root;

/** OFF pure, identity-exact one-cast gate for the reviewed Braced Guard native side effect. */
final class WarriorBracedGuardPermit {
    static final int DURATION_TICKS=60, READY_DURATION=40, READY_RECOVERY=160, AMPLIFIER=0, ORIGINAL_RECOVERY_TICKS=180;
    static int duration(int choice){return choice==1?DURATION_TICKS:choice==2?READY_DURATION:0;}
    static int after(Cast cast,Result outcome){
        return cast!=null&&cast.valid()&&cast.choice==2&&outcome==Result.APPLIED?READY_RECOVERY:ORIGINAL_RECOVERY_TICKS;
    }
    record Cast(Object world,Object actor,Object connection,Object session,Object authority,Object operation,long serial,int tick,
                int classId,int level,int choice,int recovery,boolean acceptedPracticeCast,boolean originalEffectSuppressed) {
        boolean valid(){
            return world!=null&&actor!=null&&connection!=null&&session!=null&&authority!=null&&operation!=null&&serial>0&&tick>=0
                &&classId==1&&level>=2&&level<=10&&duration(choice)>0&&recovery==ORIGINAL_RECOVERY_TICKS
                &&acceptedPracticeCast&&originalEffectSuppressed;
        }
        boolean same(Cast c){
            return c!=null&&world==c.world&&actor==c.actor&&connection==c.connection&&session==c.session&&authority==c.authority
                &&operation==c.operation&&serial==c.serial&&tick==c.tick&&classId==c.classId&&level==c.level&&choice==c.choice
                &&recovery==c.recovery&&acceptedPracticeCast==c.acceptedPracticeCast&&originalEffectSuppressed==c.originalEffectSuppressed;
        }
    }
    enum Result { CLOSED,INVALID,REPLAY,RESISTANCE_PRESENT,NATIVE_REFUSED,APPLIED,AMBIGUOUS_RETIRED }
    @FunctionalInterface interface ExactWriter { boolean applyReviewedStockEffect(); }
    private final Thread worker=Thread.currentThread();
    private int tick=-1;
    private long sequence;
    private boolean busy,retired;

    Result settle(Cast first,Cast verified,boolean resistancePresent,ExactWriter writer){
        if(retired||busy||Thread.currentThread()!=worker)return Result.CLOSED;
        if(first==null||!first.valid()||!first.same(verified)||writer==null)return Result.INVALID;
        if(first.tick<=tick||first.serial<=sequence)return Result.REPLAY;
        tick=first.tick;
        sequence=first.serial; // burn any accepted operation before status admission or effect write
        if(resistancePresent)return Result.RESISTANCE_PRESENT;
        busy=true;
        try{return writer.applyReviewedStockEffect()?Result.APPLIED:Result.NATIVE_REFUSED;}
        catch(RuntimeException|LinkageError ambiguous){retired=true;return Result.AMBIGUOUS_RETIRED;}
        finally{busy=false;}
    }
    void close(){if(Thread.currentThread()==worker)retired=true;}
}
