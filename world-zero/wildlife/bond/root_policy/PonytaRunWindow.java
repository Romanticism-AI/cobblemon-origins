package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF exact 25-tick net horizontal displacement, never cumulative circling. */
final class PonytaRunWindow{
    private record Sample(int t,V point){}
    private final Deque<Sample> history=new ArrayDeque<>();
    void clear(){history.clear();}
    boolean advance(int t,V from,V to){
        if(t<=0||from==null||to==null||!from.valid()||!to.valid()||Math.abs(from.y()-to.y())>1||Math.hypot(from.x()-to.x(),from.z()-to.z())>1){clear();return false;}
        if(history.isEmpty())history.add(new Sample(t-1,from));else{var last=history.getLast();if(t!=last.t+1||!from.equals(last.point)){clear();return false;}}
        history.add(new Sample(t,to));while(!history.isEmpty()&&t-history.getFirst().t>25)history.removeFirst();return true;}
    boolean qualifies(int t){
        if(history.size()<2||history.getLast().t!=t)return false;var end=history.getLast().point;
        for(var start:history)if(start.t<t&&t-start.t<=25&&Math.hypot(end.x()-start.point.x(),end.z()-start.point.z())>=3)return true;
        return false;}
}
