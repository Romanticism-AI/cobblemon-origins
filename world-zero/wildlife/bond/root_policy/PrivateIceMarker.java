package origins.partybond.root;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.class_2398;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF visual-only placement cue sent to one admitted owner, never changes combat or world blocks. */
final class PrivateIceMarker {
    static List<V> silk(V a,V b){
        if(a==null||b==null||!a.valid()||!b.valid()||a.y()!=b.y()||a.distance2(b)<=1e-12||a.distance2(b)>25)return List.of();
        int n=(int)Math.ceil(Math.sqrt(a.distance2(b))*2);
        var points=new ArrayList<V>();
        for(int i=0;i<=n;i++){double t=(double)i/n;points.add(new V(a.x()+(b.x()-a.x())*t,a.y()+.15,a.z()+(b.z()-a.z())*t));}
        return List.copyOf(points);
    }
    static List<V> hollow(V center){
        if(center==null||!center.valid())return List.of();
        var points=new ArrayList<V>();
        for(int i=0;i<16;i++){
            double a=i*Math.PI/8;points.add(new V(center.x()+2.5*Math.cos(a),center.y()+.15,center.z()+2.5*Math.sin(a)));
        }
        return List.copyOf(points);
    }
    static boolean emit(class_3218 world,class_3222 owner,NativeLitwickWicklight.Room room,List<V> points,int tick){
        if(world==null||owner==null||room==null||points==null||points.isEmpty()||points.size()>16||!world.method_8503().method_18854()
            ||world.method_8503().method_3780()!=tick||owner.method_37908()!=world||!owner.method_5805()||owner.method_31481()
            ||owner.field_13987==null||owner.field_13987.method_32311()!=owner||world.method_8503().method_3760().method_14602(owner.method_5667())!=owner)return false;
        var border=world.method_8621();
        for(var p:points)if(!room.contains(p)||!border.method_35317(p.x(),p.z())
            ||world.method_14178().method_21730((int)Math.floor(p.x())>>4,(int)Math.floor(p.z())>>4)==null)return false;
        // Exact single-player packet, no world broadcast, synthetic target, persistent emitter, or gameplay grant.
        for(var p:points)world.method_14166(owner,class_2398.field_28013,false,p.x(),p.y(),p.z(),1,0,0,0,0);
        return true;
    }
    private PrivateIceMarker(){}
}
