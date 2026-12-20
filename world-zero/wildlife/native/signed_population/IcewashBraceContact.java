package origins.population.signed;

import origins.frostpine.defense.FrostpineDefenseState;

/** Same native damage attribution as Frostpine, but no reengagement after a completed contact. */
final class IcewashBraceContact {
    enum Step { WAIT, BRACE, RETIRE }
    private final FrostpineDefenseState damage=new FrostpineDefenseState();
    private boolean provoked,retired;
    void before(int tick,Object victim,Object source,float health,float amount,boolean exact){
        if(!retired)damage.before(tick,victim,source,health,amount,exact);
    }
    boolean tracks(int tick,Object victim){return !retired&&damage.tracks(tick,victim);}
    void after(int tick,Object victim,Object source,float health,float base,float loss,boolean blocked,boolean exact){
        if(retired)return;
        damage.after(tick,victim,source,health,base,loss,blocked,exact);
        provoked|=damage.hasContact();
    }
    Step sample(int tick,Object victim,boolean contact){
        if(retired)return Step.RETIRE;
        if(!provoked)return Step.WAIT;
        boolean cue=damage.endTick(tick,victim,contact);
        if(!damage.hasContact()){retired=true;return Step.RETIRE;}
        return cue?Step.BRACE:Step.WAIT;
    }
    void cancel(int tick){damage.cancel(tick);}
}
