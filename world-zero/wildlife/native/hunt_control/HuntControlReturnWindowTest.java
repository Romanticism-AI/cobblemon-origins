package origins.hunt.control;
import java.util.UUID;
public final class HuntControlReturnWindowTest {
    static int n;
    static UUID id(int a){return new UUID(8,a);}
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    public static void main(String[] args){
        var w=new HuntControlReturnWindow();
        need(w.available(id(1),id(2),id(3),50));
        need(w.reserve(id(1),id(2),id(3),50,120));
        need(!w.available(id(1),id(2),id(3),169));
        need(!w.available(id(1),id(3),id(2),169));
        need(!w.available(id(1),id(6),id(2),169));
        need(!w.reserve(id(1),id(6),id(2),169,120));
        need(w.available(id(1),id(4),id(5),169));
        need(w.available(id(7),id(2),id(3),10_000));
        need(!w.available(id(1),id(2),id(3),169));
        need(w.reserve(id(1),id(2),id(3),100,120));
        need(!w.available(id(1),id(2),id(3),219));
        need(w.available(id(1),id(2),id(3),220));
        need(!w.available(null,id(2),id(3),220));
        need(!w.reserve(id(1),id(2),id(3),220,601));
        need(!w.reserve(id(1),id(2),id(3),Long.MAX_VALUE,5));
        need(w.reserve(id(1),id(2),id(3),220,120));
        need(!w.available(id(1),id(2),id(3),221));
        need(w.available(id(1),id(2),id(3),340));
        for(int i=0;i<256;i++)need(w.reserve(id(9),id(1000+i),id(2000+i),5,120));
        need(!w.available(id(9),id(600),id(601),124));
        need(w.available(id(9),id(600),id(601),125));
        System.out.println(n+" finite return window, no alias bypass, world-clock and bounded storage assertions passed");
    }
}
