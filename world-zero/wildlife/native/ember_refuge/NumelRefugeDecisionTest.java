package origins.ember.refuge;

import static origins.ember.refuge.NumelRefugeDecision.*;

final class NumelRefugeDecisionTest {
    private static int n;
    private static final Object HIT=new Object(),FOREIGN=new Object();
    private static void need(boolean yes){if(!yes)throw new AssertionError("case "+(n+1));n++;}
    private static NumelRefugeDecision primed(){
        var s=new NumelRefugeDecision();s.before(10,HIT,16,3,true);return s;
    }
    private static NumelRefugeDecision hit(){
        var s=primed();s.after(10,HIT,14,3,2,false,true);need(s.engaged());return s;
    }
    private static void deny(int t,Object src,float hp,float b,float d,boolean blocked,boolean seen){
        var s=primed();s.after(t,src,hp,b,d,blocked,seen);need(!s.engaged());
    }
    private static Point center(Cell p){return new Point(p.x()+.5,Y,p.z()+.5);}
    public static void main(String[] unused){
        deny(9,HIT,14,3,2,false,true);
        deny(11,HIT,14,3,2,false,true);
        deny(10,FOREIGN,14,3,2,false,true);
        deny(10,HIT,14,3,2,true,true);
        deny(10,HIT,14,3,2,false,false);
        deny(10,HIT,16,3,2,false,true);
        deny(10,HIT,0,30,30,false,true);
        deny(10,HIT,17,3,2,false,true);
        deny(10,HIT,13,3,2,false,true);
        deny(10,HIT,14,3,Float.NaN,false,true);
        deny(10,HIT,14,Float.NaN,2,false,true);
        deny(10,HIT,Float.NaN,3,2,false,true);
        var interference=primed();interference.before(10,FOREIGN,16,3,false);
        interference.after(10,HIT,14,3,2,false,true);need(!interference.engaged());
        var hostReentry=primed();hostReentry.interfere(10);
        hostReentry.after(10,HIT,14,3,2,false,true);need(!hostReentry.engaged());
        var noHit=new NumelRefugeDecision();
        for(int t=0;t<=12;t++)need(noHit.tick(t,true)==Action.WAIT);
        var s=hit();need(s.tick(10,true)==Action.WAIT);
        need(s.tick(11,true)==Action.BRACE_AWAY&&s.tick(11,true)==Action.WAIT);
        for(int t=12;t<=14;t++)need(s.tick(t,true)==Action.WAIT);
        for(int t=15;t<54;t++){
            s.before(t,HIT,16,3,true);s.after(t,HIT,14,3,2,false,true);
            need(s.tick(t,true)==Action.RETREAT); // repeated physical hits do not renew deadline
        }
        need(s.tick(54,true)==Action.RELEASE&&!s.engaged());
        s.before(55,HIT,16,3,true);s.after(55,HIT,14,3,2,false,true);
        need(s.tick(56,true)==Action.WAIT&&!s.engaged());
        s.before(104,HIT,16,3,true);s.after(104,HIT,14,3,2,false,true);
        need(s.tick(105,true)==Action.BRACE_AWAY);
        var gap=hit();gap.before(12,HIT,16,3,true);
        need(gap.tick(12,true)==Action.RELEASE&&!gap.engaged());
        var stepBehindCover=hit();need(stepBehindCover.tick(11,false)==Action.RELEASE);
        for(int t=12;t<25;t++)need(stepBehindCover.tick(t,true)==Action.WAIT);
        var home=center(ROUTE.getFirst());
        var openApproach=new Point(-1010.5,88,629.5);
        for(int i=0;i<ROUTE.size();i++){
            need(index(center(ROUTE.get(i)))==i);
            need(contact(openApproach,center(ROUTE.get(i))));
            if(i>0){
                need(goesAway(openApproach,center(ROUTE.get(i-1)),ROUTE.get(i)));
                need(continuesAway(openApproach,center(ROUTE.get(i)),ROUTE.get(i)));
                need(!goesAway(openApproach,center(ROUTE.get(i)),ROUTE.get(i)));
            }
        }
        need(!goesAway(new Point(-1008.5,87,632.5),home,ROUTE.get(1)));
        need(!goesAway(new Point(-1008.5,87,629.5),home,ROUTE.get(1)));
        need(!goesAway(new Point(Double.NaN,87,629),home,ROUTE.get(1)));
        need(!contact(new Point(-1012,86,623),home));
        need(index(new Point(-1009,88,630))<0);
        need(index(new Point(-1008,87,634))<0);
        System.out.println(n+" Ember Numel native wound/brace/away/contact decisions passed");
    }
}
