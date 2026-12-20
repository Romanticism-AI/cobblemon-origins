package origins.frostpine.defense;

/** One first-hit contact, never damage/target authority or a free-running hostility loop. */
public final class FrostpineDefenseState {
    private static final int WARNING_DELAY=8, CONTACT_LIMIT=60;
    private record Pre(int tick,Object victim,Object source,float hp){}
    private record Contact(int start,int last,Object victim,boolean warned){}
    private int seen=-1;
    private boolean used;
    private Pre pending;
    private Contact contact;
    private boolean time(int tick){
        if(tick<0||tick<seen)return false;
        if(tick>seen){pending=null;used=false;seen=tick;}
        return true;
    }
    public void before(int tick,Object victim,Object source,float hp,float amount,boolean exact){
        if(!time(tick)||victim==null||source==null)return;
        if(pending!=null){
            if(pending.victim==victim||pending.source==source)pending=null;
            return;
        }
        if(!exact||used||contact!=null||!positive(hp)||!positive(amount)||tick>Integer.MAX_VALUE-CONTACT_LIMIT)return;
        used=true;
        pending=new Pre(tick,victim,source,hp);
    }
    public boolean tracks(int tick,Object victim){return time(tick)&&pending!=null&&pending.victim==victim;}
    public void after(int tick,Object victim,Object source,float hp,float base,float taken,boolean blocked,boolean exact){
        if(!tracks(tick,victim))return;
        var start=pending;
        pending=null;
        if(start.source!=source||blocked||!exact||!positive(hp)||!positive(base)||!positive(taken))return;
        double delta=(double)start.hp-hp, slack=(double)Math.ulp(start.hp)+Math.ulp(hp)+Math.ulp(taken);
        if(delta>0&&delta<=taken+slack)contact=new Contact(tick,tick,victim,false);
    }
    /** No seam continuation after leaving sight/range/territory, a skipped tick or the fixed deadline. */
    public boolean endTick(int tick,Object victim,boolean continuouslyEligible){
        if(!time(tick))return false;
        var previous=contact;
        if(previous==null)return false;
        if(!continuouslyEligible||victim!=previous.victim||tick>=previous.start+CONTACT_LIMIT
            ||tick>previous.last+1){
            clear();
            return false;
        }
        int duration=tick-previous.start;
        boolean cue=duration>=WARNING_DELAY&&!previous.warned;
        contact=new Contact(previous.start,tick,victim,previous.warned||cue);
        return cue;
    }
    public boolean hasContact(){return contact!=null;}
    public void cancel(int tick){if(time(tick))clear();}
    private void clear(){pending=null;contact=null;used=true;}
    private static boolean positive(float f){return Float.isFinite(f)&&f>0;}
}
