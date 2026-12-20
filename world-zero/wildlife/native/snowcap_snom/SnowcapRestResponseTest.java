package origins.snowcap.snom;

import static origins.snowcap.snom.SnowcapRestResponse.Sample;

final class SnowcapRestResponseTest {
    private static int n;
    private static final Object REST=new Object(),SECOND=new Object();
    private static void need(boolean x){if(!x)throw new AssertionError("case "+(n+1));n++;}
    private static Sample f(long t,Object rest,double x){
        return new Sample(t,rest,true,true,true,true,false,x,0,0,0);
    }
    private static SnowcapRestResponse beforeWake(){
        var s=new SnowcapRestResponse();
        need(!s.observe(f(1,REST,3.4)));
        need(!s.observe(f(2,REST,3)));
        need(!s.observe(f(3,REST,2.8)));
        need(!s.observe(f(3,REST,2.6))); // replay does not buy a new approach sample
        need(!s.observe(f(4,REST,2.6)));
        return s;
    }
    public static void main(String[] a){
        var state=beforeWake();
        need(state.observe(f(5,REST,2.4)));
        for(long t=6;t<15;t++)need(!state.observe(f(t,REST,2.4)));
        need(!state.observe(f(15,REST,3.4)));
        need(!state.observe(f(16,REST,3)));
        need(!state.observe(f(17,REST,2.8)));
        need(!state.observe(f(18,REST,2.6)));
        need(!state.observe(f(19,REST,2.4)));
        // A new naturally active rest still cannot be disturbed during the quiet period.
        for(int i=0;i<8;i++)need(!state.observe(f(20+i,SECOND,3.2-.2*i)));
        need(!state.observe(f(124,SECOND,3.4)));
        need(!state.observe(f(125,SECOND,3)));
        need(!state.observe(f(126,SECOND,2.8)));
        need(!state.observe(f(127,SECOND,2.6)));
        need(state.observe(f(128,SECOND,2.4)));
        for(int cause=0;cause<9;cause++){
            var s=beforeWake();
            switch(cause){
                case 0 -> need(!s.observe(new Sample(5,REST,false,true,true,true,false,2.4,0,0,0)));
                case 1 -> need(!s.observe(new Sample(5,REST,true,false,true,true,false,2.4,0,0,0)));
                case 2 -> need(!s.observe(new Sample(5,REST,true,true,false,true,false,2.4,0,0,0)));
                case 3 -> need(!s.observe(new Sample(5,REST,true,true,true,false,false,2.4,0,0,0)));
                case 4 -> need(!s.observe(new Sample(5,REST,true,true,true,true,true,2.4,0,0,0)));
                case 5 -> need(!s.observe(f(5,null,2.4)));
                case 6 -> need(!s.observe(f(5,SECOND,2.4)));
                case 7 -> need(!s.observe(f(6,REST,2.4)));
                case 8 -> need(!s.observe(new Sample(5,REST,true,true,true,true,false,2.4,0,.01,0)));
                default -> throw new AssertionError();
            }
            need(!s.observe(f(7,REST,2.2)));
        }
        for(double position:new double[]{2.7,2.6,2.55,1.2,4,Double.NaN,Double.POSITIVE_INFINITY,-2}){
            need(!beforeWake().observe(f(5,REST,position))); // retreat, still, walk-speed, teleport, out of radius
        }
        need(!beforeWake().observe(f(Long.MAX_VALUE,REST,2.4)));
        System.out.println(n+" Snowcap passive rest, disruptive approach and exact-once decisions passed");
    }
}
