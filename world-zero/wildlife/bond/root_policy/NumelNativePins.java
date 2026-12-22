package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF finite owner pin state; one Heat charge, 3 FIFO anchors, no terrain writes. */
final class NumelNativePins {
    record Pin(UUID cast,V point,int expires){}
    private final List<Pin> pins=new ArrayList<>();private int heatUntil=-1;
    void clear(){pins.clear();heatUntil=-1;}
    boolean heat(int t){advance(t);return heatUntil>t;}
    void advance(int t){pins.removeIf(p->t>=p.expires);if(t>=heatUntil)heatUntil=-1;}
    boolean earn(int t){if(t<0||t>Integer.MAX_VALUE-200||heat(t))return false;heatUntil=t+140;return true;}
    Pin install(UUID id,V p,int t){if(id==null||id.equals(new UUID(0,0))||p==null||!p.valid()||t<0||t>Integer.MAX_VALUE-200)return null;
        advance(t);boolean hot=heat(t);heatUntil=-1;if(pins.size()==3)pins.removeFirst();var pin=new Pin(id,p,t+(hot?200:160));pins.add(pin);return pin;}
    List<Pin> pins(int t){advance(t);return List.copyOf(pins);}
    boolean drop(Pin p){return pins.remove(p);}
    boolean consume(List<Pin> exact,int t){if(exact==null||!pins(t).equals(exact))return false;pins.clear();return true;}
}
