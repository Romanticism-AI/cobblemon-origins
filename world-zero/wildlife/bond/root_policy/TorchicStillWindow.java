package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF complete consecutive observed native positions; accumulated path, not endpoint lie. */
final class TorchicStillWindow{
    private record Step(int tick,V from,V to,double dist){}
    private final Deque<Step> observed=new ArrayDeque<>();
    void clear(){observed.clear();}
    boolean advance(int t,V from,V to){
        if(t<=0||from==null||to==null||!from.valid()||!to.valid()){clear();return false;}
        if(!observed.isEmpty()){var p=observed.getLast();if(t!=p.tick+1||!p.to.equals(from)){clear();return false;}}
        double d=Math.sqrt(from.distance2(to));if(!Double.isFinite(d)||d>2){clear();return false;}
        observed.add(new Step(t,from,to,d));while(observed.size()>16)observed.removeFirst();return true;}
    boolean stable(int t){return observed.size()==16&&observed.getLast().tick==t&&observed.stream().mapToDouble(Step::dist).sum()<1;}
}
