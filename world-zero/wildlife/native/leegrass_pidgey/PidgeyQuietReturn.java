package origins.leegrass.pidgey;

/** One bounded quiet return only; no native writes or authority. */
final class PidgeyQuietReturn {
    enum Decision { WAIT,RETURN,ABORT }
    private int arrived=-1,last=-1,quiet=0;
    private boolean done;
    boolean begin(int t){
        if(done||arrived>=0||t<0||t>Integer.MAX_VALUE-100)return false;
        arrived=last=t;return true;
    }
    boolean pending(){return arrived>=0&&!done;}
    Decision tick(int t,boolean refuge,boolean eligible,boolean far){
        if(done||arrived<0)return Decision.ABORT;
        if(t!=last+1||t-arrived>80||!refuge||!eligible){done=true;return Decision.ABORT;}
        last=t;
        if(!far){quiet=0;return Decision.WAIT;}
        if(++quiet<20)return Decision.WAIT;
        done=true;return Decision.RETURN;
    }
}
