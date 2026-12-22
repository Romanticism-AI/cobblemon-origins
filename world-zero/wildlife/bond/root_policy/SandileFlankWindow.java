package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF conservative 5 consecutive native yaw observations; circular mean, no 359/0 discontinuity. */
final class SandileFlankWindow{
    private record Sample(int tick,float yaw){}
    private final Deque<Sample> values=new ArrayDeque<>();
    boolean observe(int t,float yaw){
        if(t<0||!Float.isFinite(yaw)){values.clear();return false;}
        if(!values.isEmpty()){var last=values.getLast();if(last.tick==t)return last.yaw==yaw;if(t!=last.tick+1)values.clear();}
        values.add(new Sample(t,yaw));while(values.size()>5)values.removeFirst();return true;}
    boolean recent(int t){return !values.isEmpty()&&t-values.getLast().tick<5;}
    V direction(int t){if(values.size()!=5||values.getLast().tick!=t)return null;
        double x=0,z=0;for(var q:values){double rad=Math.toRadians(q.yaw);x-=Math.sin(rad);z+=Math.cos(rad);}
        double n=Math.hypot(x,z);return n>1e-6?new V(x/n,0,z/n):null;}
    static int side(V heading,V target,V actor){
        if(heading==null||target==null||actor==null||!heading.valid()||!target.valid()||!actor.valid()||Math.abs(Math.hypot(heading.x(),heading.z())-1)>1e-6)return 0;
        double x=actor.x()-target.x(),z=actor.z()-target.z(),n=Math.hypot(x,z);if(n<1e-6)return 0;
        double dot=(heading.x()*x+heading.z()*z)/n;double angle=Math.toDegrees(Math.acos(Math.max(-1,Math.min(1,dot))));
        if(angle<70-1e-9||angle>135+1e-9)return 0;double side=heading.x()*z-heading.z()*x;return side>0?1:side<0?-1:0;}
}
