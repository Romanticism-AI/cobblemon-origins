package origins.partybond.root;

/** OFF exact two-actor review operation, independent from the native world and external consent. */
final class PriestAidPermit{
    static final int MAX_HEAL=4, AFTERCARE_TICKS=40, RECOVERY_TICKS=200, STEADY_RECOVERY_TICKS=150;
    static int recovery(int branch){return branch==1?RECOVERY_TICKS:branch==2?STEADY_RECOVERY_TICKS:0;}
    record Aid(Object world,Object caster,Object target,Object casterConnection,Object targetConnection,Object nativeConsent,
               Object casterSession,Object targetSession,Object authority,Object cast,long ordinal,int tick,int level,int choice,
               float health,float maxHealth,boolean unique,boolean priorWithdrawalChecked,boolean legacyAidOff) {
        boolean valid(){
            return world!=null&&caster!=null&&target!=null&&caster!=target&&casterConnection!=null&&targetConnection!=null
                &&casterConnection!=targetConnection&&nativeConsent!=null&&casterSession!=null&&targetSession!=null
                &&casterSession!=targetSession&&authority!=null&&cast!=null&&ordinal>0&&tick>=0&&level>=4&&level<=10&&recovery(choice)>0
                &&Float.isFinite(health)&&Float.isFinite(maxHealth)&&health>0&&health<maxHealth&&unique&&priorWithdrawalChecked&&legacyAidOff;
        }
        boolean same(Aid a){
            return a!=null&&world==a.world&&caster==a.caster&&target==a.target&&casterConnection==a.casterConnection
                &&targetConnection==a.targetConnection&&nativeConsent==a.nativeConsent&&casterSession==a.casterSession
                &&targetSession==a.targetSession&&authority==a.authority&&cast==a.cast&&ordinal==a.ordinal&&tick==a.tick&&level==a.level&&choice==a.choice
                &&Float.floatToIntBits(health)==Float.floatToIntBits(a.health)&&Float.floatToIntBits(maxHealth)==Float.floatToIntBits(a.maxHealth)
                &&unique==a.unique&&priorWithdrawalChecked==a.priorWithdrawalChecked&&legacyAidOff==a.legacyAidOff;
        }
    }
    enum Status { OFF,INVALID,REPLAY,NATIVE_REFUSED,HEALED,SHELTERED,AMBIGUOUS_RETIRED }
    record Outcome(Status state,float healed){}
    interface Native {
        float healInstantIAndMeasure();
        boolean installRecovery(int ticks);
        boolean shouldAttemptAftercareNow();
        boolean grantResistanceI40Ticks();
    }
    private final Thread thread=Thread.currentThread();
    private long consumed;private int last=-1;
    private boolean busy,retired;
    private static Outcome r(Status s){return new Outcome(s,0);}
    Outcome attempt(Aid first,Aid check,Native host){
        if(Thread.currentThread()!=thread||busy||retired)return r(Status.OFF);
        if(first==null||!first.valid()||!first.same(check)||host==null)return r(Status.INVALID);
        if(first.tick<=last||first.ordinal<=consumed)return r(Status.REPLAY);
        consumed=first.ordinal;last=first.tick;busy=true;
        try{
            float hp=host.healInstantIAndMeasure();
            if(!Float.isFinite(hp)||hp<first.health||hp>first.maxHealth
                ||(double)hp-first.health>(double)MAX_HEAL+Math.ulp(first.health)+Math.ulp(hp)){
                retired=true;return r(Status.AMBIGUOUS_RETIRED);
            }
            if(hp==first.health)return r(Status.NATIVE_REFUSED);
            float gain=hp-first.health;
            if(!host.installRecovery(recovery(first.choice))){retired=true;return new Outcome(Status.AMBIGUOUS_RETIRED,gain);}
            if(first.choice!=1||!host.shouldAttemptAftercareNow()||!host.grantResistanceI40Ticks())return new Outcome(Status.HEALED,gain);
            return new Outcome(Status.SHELTERED,gain);
        }catch(RuntimeException|LinkageError ambiguous){retired=true;return r(Status.AMBIGUOUS_RETIRED);}
        finally{busy=false;}
    }
    void close(){if(Thread.currentThread()==thread)retired=true;}
}
