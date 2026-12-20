package origins.slatejaw.gible;

/** No native state writes. One warning, at most one outbound step and one quiet den return. */
final class SlatejawLungeWindow {
    record Cell(int x,int z){}
    static final int Y=133;
    static final Cell DEN=new Cell(-775,2289),SILL=new Cell(-774,2289);
    enum Decision { NONE, WARNING, LUNGE, RETURN }
    private enum Phase { WAIT, WARNED, OUTBOUND, OUT, RETURNING, DONE }
    private Phase phase=Phase.WAIT;
    private int seen=-1,first=-1,warn=-1,quiet=-1;
    static boolean approach(double x,double y,double z){
        return x>=-771.8&&x<=-771.2&&Math.abs(y-134)<=.10&&z>=2291.2&&z<=2291.8;
    }
    static boolean centered(double x,double y,double z,Cell c){
        return c!=null&&Math.abs(y-Y)<=.10&&Math.abs(x-(c.x+.5))<=.15&&Math.abs(z-(c.z+.5))<=.15;
    }
    Decision tick(int t,boolean contact,boolean den,boolean sill){
        if(t<0||t<=seen||t>Integer.MAX_VALUE-60)return Decision.NONE;
        boolean gap=seen>=0&&t!=seen+1;
        seen=t;
        if(gap){first=-1;quiet=-1;}
        return switch(phase){
            case WAIT -> {
                if(!den||!contact){first=-1;yield Decision.NONE;}
                if(first<0)first=t;
                if(t-first<5)yield Decision.NONE;
                warn=t;phase=Phase.WARNED;yield Decision.WARNING;
            }
            case WARNED -> {
                if(gap||!den||!contact){phase=Phase.DONE;yield Decision.NONE;}
                if(t-warn<8)yield Decision.NONE;
                phase=Phase.OUTBOUND;yield Decision.LUNGE;
            }
            case OUT -> {
                if(!sill){phase=Phase.DONE;yield Decision.NONE;}
                if(contact){quiet=-1;yield Decision.NONE;}
                if(quiet<0)quiet=t;
                if(t-quiet<19)yield Decision.NONE;
                phase=Phase.RETURNING;yield Decision.RETURN;
            }
            default -> Decision.NONE;
        };
    }
    void completed(boolean outbound,boolean reached){
        if(outbound&&phase==Phase.OUTBOUND&&reached){phase=Phase.OUT;quiet=-1;}
        else phase=Phase.DONE;
    }
    void abort(){phase=Phase.DONE;}
}
