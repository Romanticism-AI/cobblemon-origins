package origins.commercial.habitats;
/** Each habitat has a distinct natural observable input; no game mutator or authority. */
final class HabitatCueWindow {
    enum Zone { EXIT,TRANSIT,CUE,ELSEWHERE }
    enum Decision { WAIT,CUE,END }
    private final CommercialHabitat habitat;
    private int last=-1,count,repetitions,phase,transit;
    private boolean active,closed,pending;
    HabitatCueWindow(CommercialHabitat habitat){this.habitat=java.util.Objects.requireNonNull(habitat);}
    Decision sample(int tick,Zone zone,boolean crouch,boolean sprint,boolean still,boolean safe){
        if(closed||pending)return Decision.END;
        if(tick<0||zone==null||!safe||(last>=0&&tick!=last+1)){closed=true;return Decision.END;}
        last=tick;
        if(habitat==CommercialHabitat.BAGON){
            if(!active){
                if(zone==Zone.EXIT&&!crouch){phase=1;transit=0;return Decision.WAIT;}
                if(zone==Zone.TRANSIT&&phase==1&&!crouch&&++transit<=2)return Decision.WAIT;
                if(zone==Zone.CUE&&phase==1&&sprint&&!crouch){active=true;count=1;return Decision.WAIT;}
                phase=0;return Decision.WAIT;
            }
            if(zone!=Zone.CUE||crouch){closed=true;return Decision.END;}
            if(++count>=8){pending=true;return Decision.CUE;}
        }else if(habitat==CommercialHabitat.VANILLITE){
            if(zone!=Zone.CUE||!crouch||sprint||!still){if(active){closed=true;return Decision.END;}return Decision.WAIT;}
            active=true;if(++count>=16){pending=true;return Decision.CUE;}
        }else{
            if(zone!=Zone.CUE||sprint||!still){if(active){closed=true;return Decision.END;}return Decision.WAIT;}
            if(!active){if(!crouch)return Decision.WAIT;active=true;phase=0;count=1;return Decision.WAIT;}
            if(phase==0){
                if(crouch)count=Math.min(3,count+1);
                else{if(count<3){closed=true;return Decision.END;}phase=1;count=1;}
            }else if(phase==2){
                if(crouch){phase=0;count=1;}
            }else{
                if(!crouch){
                    if(++count>=3){
                        repetitions++;if(repetitions==2){pending=true;return Decision.CUE;}
                        phase=2;count=0;
                    }
                }else{closed=true;return Decision.END;}
            }
        }
        return Decision.WAIT;
    }
    boolean consume(int tick){if(!pending||closed||tick!=last){closed=true;return false;}pending=false;closed=true;return true;}
}
