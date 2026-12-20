package origins.rushwater.pursuit;

import static origins.rushwater.pursuit.RushwaterTerritory.*;

final class RushwaterTerritoryTest {
    private static int passed;
    private static void need(boolean yes){if(!yes)throw new AssertionError("case "+(passed+1));passed++;}
    private static final Point B=new Point(933.5,70,569.5),A=new Point(938.5,70,569.5);
    private static Frame f(long t){return new Frame(t,true,true,A,B);}
    private static RushwaterTerritory engaged(){
        var state=new RushwaterTerritory();
        for(int t=0;t<5;t++)need(state.tick(f(t))==Mode.INTEREST);
        need(state.tick(f(5))==Mode.STALK);
        return state;
    }
    public static void main(String[] args){
        need(contact(f(0)));
        need(!contact(new Frame(0,false,true,A,B)));
        need(!contact(new Frame(0,true,false,A,B)));
        for(Point q:new Point[]{null,new Point(Double.NaN,70,569),new Point(933,70.2,569),
            new Point(927.9,70,569),new Point(940,70,569),new Point(934,70,572),
            new Point(934.5,70,569.5),new Point(939.9,70,569.5)})
            need(!contact(new Frame(0,true,true,q,B)));
        need(next(f(0),(a,b)->true).equals(new Cell(934,569)));
        need(next(f(0),(a,b)->false)==null);
        need(next(f(0),(a,b)->b.x()!=934)==null);
        var d=new Frame(0,true,true,new Point(937.5,70,570.6),B);
        need(next(d,(a,b)->b.x()!=934).equals(new Cell(933,570)));
        need(next(new Frame(0,true,true,new Point(936.5,70,569.5),B),(a,b)->true)==null);
        var edge=new Frame(0,true,true,new Point(935.5,70,570.5),new Point(939.5,70,571.5));
        need(next(edge,(a,b)->a.inside()&&b.inside()).equals(new Cell(938,571)));
        need(!personalSpace(new Point(936.5,70,569.5),B,new Cell(934,569)));
        need(!personalSpace(A,B,new Cell(940,569)));
        need(personalSpace(A,B,new Cell(934,569)));
        var state=engaged();
        need(state.tick(f(5))==Mode.IDLE&&state.tick(f(4))==Mode.IDLE);
        need(state.tick(f(6))==Mode.STALK);
        need(state.tick(new Frame(7,true,false,A,B))==Mode.RELEASE);
        for(int t=8;t<37;t++)need(state.tick(f(t))==Mode.IDLE);
        for(int t=37;t<42;t++)need(state.tick(f(t))==Mode.INTEREST);
        need(state.tick(f(42))==Mode.STALK);
        need(state.tick(new Frame(42,false,true,A,B))==Mode.RELEASE);
        var gap=engaged();
        need(gap.tick(f(7))==Mode.RELEASE);
        need(gap.tick(f(8))==Mode.IDLE);
        var timeout=engaged();
        for(int t=6;t<45;t++)need(timeout.tick(f(t))==Mode.STALK);
        need(timeout.tick(f(45))==Mode.RELEASE);
        need(timeout.tick(f(46))==Mode.IDLE);
        var partial=new RushwaterTerritory();
        need(partial.tick(f(1))==Mode.INTEREST);
        need(partial.tick(f(3))==Mode.IDLE);
        need(partial.tick(f(4))==Mode.INTEREST);
        need(partial.tick(f(Long.MAX_VALUE))==Mode.IDLE);
        var anchored=engaged();
        need(anchored.keepBeforeMovement(f(6),5));
        need(anchored.tick(f(6))==Mode.STALK); // pre-check did not consume the tick
        need(!anchored.keepBeforeMovement(new Frame(7,false,true,A,B),5));
        need(anchored.tick(f(7))==Mode.IDLE); // native target/exit cannot restart it this tick
        need(!engaged().keepBeforeMovement(f(7),5)); // skipped tick
        need(!engaged().keepBeforeMovement(f(5),5)); // same tick replay
        need(!engaged().keepBeforeMovement(f(6),6)); // current or future issue time
        need(!engaged().keepBeforeMovement(null,5));
        need(!engaged().keepBeforeMovement(f(Long.MAX_VALUE),5));
        var replaced=engaged();
        replaced.interruptedBeforeMovement(6);
        need(replaced.tick(f(6))==Mode.IDLE);
        var aged=engaged();
        for(int t=6;t<16;t++)need(aged.tick(f(t))==Mode.STALK);
        need(!aged.keepBeforeMovement(f(16),5));
        System.out.println(passed+" Rushwater exact territorial acquisition/pursuit/disengagement assertions passed");
    }
}
