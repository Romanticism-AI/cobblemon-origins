package origins.moraine.starly;
public final class StarlyStartleWindowTest {
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("check "+n);}
    public static void main(String[] args){
        var w=new StarlyStartleWindow();
        for(int t=0;t<100;t++)need(w.tick(t,true,true,true)==StarlyStartleWindow.Decision.NONE);
        for(int t=100;t<105;t++)need(w.tick(t,true,false,true)==StarlyStartleWindow.Decision.NONE);
        need(w.tick(105,true,false,true)==StarlyStartleWindow.Decision.WARNING);
        for(int t=106;t<111;t++)need(w.tick(t,true,false,true)==StarlyStartleWindow.Decision.NONE);
        need(w.tick(111,true,false,true)==StarlyStartleWindow.Decision.RETREAT);
        need(w.finished()&&w.tick(112,true,false,true)==StarlyStartleWindow.Decision.NONE);
        for(int cancel=6;cancel<=11;cancel++)for(int cause=0;cause<3;cause++){
            var a=new StarlyStartleWindow();
            for(int t=0;t<cancel;t++)need(a.tick(t,true,false,true)==(t==5?StarlyStartleWindow.Decision.WARNING:StarlyStartleWindow.Decision.NONE));
            need(a.tick(cancel,cause!=0,cause==1,cause!=2)==StarlyStartleWindow.Decision.NONE&&a.finished());
            need(a.tick(12,true,false,true)==StarlyStartleWindow.Decision.NONE);
        }
        var b=new StarlyStartleWindow();b.tick(0,true,false,true);need(b.tick(2,true,false,true)==StarlyStartleWindow.Decision.NONE&&b.finished());
        need(StarlyStartleWindow.approach(-1641.5,93,-575.5));
        need(StarlyStartleWindow.approach(-1641.5,92,-576.5));
        need(!StarlyStartleWindow.approach(-1641.5,93,-574.5));
        need(!StarlyStartleWindow.approach(-1641.5,93,-572.5));
        need(!StarlyStartleWindow.approach(Double.NaN,93,-575.5));
        need(StarlyStartleWindow.centered(-1641.5,93,-572.5,StarlyStartleWindow.BED));
        need(StarlyStartleWindow.centered(-1641.5,93,-570.5,StarlyStartleWindow.REFUGE));
        System.out.println(n+" F027 quiet approach, warning, retreat and cancellation assertions passed");
    }
}
