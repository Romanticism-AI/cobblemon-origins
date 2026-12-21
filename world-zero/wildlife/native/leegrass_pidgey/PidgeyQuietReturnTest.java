package origins.leegrass.pidgey;
import static origins.leegrass.pidgey.PidgeyQuietReturn.Decision.*;
public final class PidgeyQuietReturnTest{
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    public static void main(String[]args){
        var w=new PidgeyQuietReturn();
        need(!w.pending()&&w.tick(0,true,true,true)==ABORT);
        need(w.begin(10)&&w.pending()&&!w.begin(10));
        for(int i=11;i<30;i++)need(w.tick(i,true,true,true)==WAIT);
        need(w.tick(30,true,true,true)==RETURN&&!w.pending());
        need(w.tick(31,true,true,true)==ABORT&&!w.begin(31));
        w=new PidgeyQuietReturn();need(w.begin(100));
        for(int i=101;i<119;i++)need(w.tick(i,true,true,true)==WAIT);
        need(w.tick(119,true,true,false)==WAIT);
        for(int i=120;i<139;i++)need(w.tick(i,true,true,true)==WAIT);
        need(w.tick(139,true,true,true)==RETURN);
        for(int i=0;i<3;i++){
            w=new PidgeyQuietReturn();need(w.begin(10));
            need(w.tick(i==0?12:11,i!=1,i!=2,true)==ABORT&&!w.pending());
            need(w.tick(12,true,true,true)==ABORT);
        }
        w=new PidgeyQuietReturn();need(w.begin(10));
        for(int i=11;i<=90;i++)need(w.tick(i,true,true,false)==WAIT);
        need(w.tick(91,true,true,true)==ABORT&&!w.pending());
        w=new PidgeyQuietReturn();need(!w.begin(-1)&&!w.begin(Integer.MAX_VALUE-80));
        System.out.println(n+" bounded Pidgey refuge quiet-return, interference, expiry and replay cases passed");
    }
}
