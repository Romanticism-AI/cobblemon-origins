package origins.whiteout.snorunt;

public final class SnoruntFrostWindowTest {
    private static int checks;
    static void need(boolean x){checks++;if(!x)throw new AssertionError("at "+checks);}
    public static void main(String[] args){
        var w=new SnoruntFrostWindow();
        for(int t=0;t<8;t++)need(w.worldTick(t,false)==SnoruntFrostWindow.Intent.NONE);
        need(w.worldTick(8,true)==SnoruntFrostWindow.Intent.WARN);
        for(int t=9;t<26;t++)need(w.worldTick(t,true)==SnoruntFrostWindow.Intent.NONE);
        need(w.worldTick(26,true)==SnoruntFrostWindow.Intent.CHILL&&w.finished());
        for(int t=27;t<45;t++)need(w.worldTick(t,true)==SnoruntFrostWindow.Intent.NONE);
        for(int cut=1;cut<=18;cut++){
            var a=new SnoruntFrostWindow();
            need(a.worldTick(100,true)==SnoruntFrostWindow.Intent.WARN);
            for(int t=1;t<cut;t++)need(a.worldTick(100+t,true)==SnoruntFrostWindow.Intent.NONE);
            need(a.worldTick(100+cut,false)==SnoruntFrostWindow.Intent.NONE&&a.finished());
            need(a.worldTick(101+cut,true)==SnoruntFrostWindow.Intent.NONE);
            var b=new SnoruntFrostWindow();
            need(b.worldTick(100,true)==SnoruntFrostWindow.Intent.WARN);
            for(int t=1;t<cut;t++)need(b.worldTick(100+t,true)==SnoruntFrostWindow.Intent.NONE);
            need(b.worldTick(101+cut,true)==SnoruntFrostWindow.Intent.NONE&&b.finished());
        }
        for(int t:new int[]{-1,Integer.MAX_VALUE,Integer.MAX_VALUE-17}){
            var a=new SnoruntFrostWindow();need(a.worldTick(t,true)==SnoruntFrostWindow.Intent.NONE&&a.finished());
        }
        var c=new SnoruntFrostWindow();need(c.worldTick(100,true)==SnoruntFrostWindow.Intent.WARN);
        need(c.worldTick(100,true)==SnoruntFrostWindow.Intent.NONE&&c.finished());
        var d=new SnoruntFrostWindow();d.worldTick(100,true);d.abort();
        need(d.worldTick(118,true)==SnoruntFrostWindow.Intent.NONE&&d.finished());
        need(SnoruntFrostWindow.bed(-1046.5,147,-2459.5));
        need(!SnoruntFrostWindow.bed(-1047.5,147,-2459.5));
        need(SnoruntFrostWindow.contact(-1047.5,147,-2460.5));
        need(SnoruntFrostWindow.contact(-1046.5,147,-2460.5));
        need(!SnoruntFrostWindow.contact(-1048.5,148,-2460.5));
        need(!SnoruntFrostWindow.contact(-1046.5,147,-2459.5));
        need(!SnoruntFrostWindow.contact(-1047.5,147.5,-2460.5));
        need(!SnoruntFrostWindow.contact(Double.NaN,147,-2460.5));
        need(SnoruntFrostWindow.near(-1049,149,-2461));
        need(!SnoruntFrostWindow.near(-1052,150,-2461));
        System.out.println(checks+" Whiteout F024 continuous warning/withdrawal/geometry assertions passed");
    }
}
