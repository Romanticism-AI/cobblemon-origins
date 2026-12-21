package origins.ashford.ekans;

public final class EkansCoilWindowTest {
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    static EkansCoilWindow ready(int tick){
        var w=new EkansCoilWindow();
        need(w.worldTick(100,true)==EkansCoilWindow.Intent.WARN);
        for(int t=101;t<tick;t++)need(w.worldTick(t,true)==EkansCoilWindow.Intent.NONE);
        return w;
    }
    public static void main(String[] args){
        var key=new Object();
        for(int t=101;t<=125;t++){
            var w=ready(t);w.before(t,key,10,3,true);
            boolean ok=t>=108&&t<=124;
            need(w.after(t,key,8,3,2,false,true)==ok);
            need(w.worldTick(t,true)==(ok?EkansCoilWindow.Intent.VENOM:EkansCoilWindow.Intent.NONE));
            need(w.finished()&&w.worldTick(t+1,true)==EkansCoilWindow.Intent.NONE);
        }
        for(int t=101;t<=124;t++){
            var w=ready(t);need(w.worldTick(t,false)==EkansCoilWindow.Intent.NONE&&w.finished());
            w.before(t+1,key,10,2,true);need(!w.after(t+1,key,8,2,2,false,true));
        }
        for(int fault=0;fault<8;fault++){
            var w=ready(111);w.before(111,key,10,3,fault!=0);
            need(!w.after(fault==1?112:111,fault==2?new Object():key,
                fault==3?0:fault==4?10:8,fault==5?0:3,fault==6?0:2,fault==7,true));
            need(w.worldTick(111,true)==EkansCoilWindow.Intent.NONE&&w.finished());
        }
        var q=ready(110);q.before(110,key,10,3,true);need(q.after(110,key,8,3,2,false,true));
        need(q.worldTick(110,false)==EkansCoilWindow.Intent.NONE&&q.finished());
        var r=ready(110);r.before(110,key,10,3,true);need(r.worldTick(110,true)==EkansCoilWindow.Intent.NONE&&r.finished());
        var v=ready(110);need(v.worldTick(111,true)==EkansCoilWindow.Intent.NONE&&v.finished());
        need(EkansCoilWindow.bed(-1551.5,89,745.5));
        need(!EkansCoilWindow.contact(-1551.5,89,745.5));
        need(EkansCoilWindow.contact(-1550.5,89,745.5));
        need(EkansCoilWindow.contact(-1549.5,90,745.5));
        need(!EkansCoilWindow.contact(-1549.5,91,746.5));
        need(!EkansCoilWindow.contact(Double.NaN,90,745.5));
        need(EkansCoilWindow.near(-1549,92,743));
        need(!EkansCoilWindow.near(-1540,101,752));
        System.out.println(n+" Ashford F070 coil response timing, native-wound shape and retreat assertions passed");
    }
}
