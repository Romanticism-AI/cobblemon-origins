package origins.partybond.root;
import static origins.partybond.root.PidgeyKeenEye.V;
final class PrivateIceMarkerTest{
    static void ok(boolean v){if(!v)throw new AssertionError();}
    public static void main(String[] args){
        var a=new V(0,1,0);var b=new V(3,1,4);
        var line=PrivateIceMarker.silk(a,b);ok(line.size()==11&&line.getFirst().equals(new V(0,1.15,0))&&line.getLast().equals(new V(3,1.15,4)));
        ok(PrivateIceMarker.silk(a,new V(3,1,4.1)).isEmpty());
        var ring=PrivateIceMarker.hollow(a);ok(ring.size()==16);
        for(var p:ring)ok(Math.abs(Math.hypot(p.x(),p.z())-2.5)<1e-12&&p.y()==1.15);
        ok(!PrivateIceMarker.emit(null,null,null,ring,0));
        System.out.println("PASS stock snowflake private marker geometry: eleven max silk points, sixteen radius-2.5 shelter points; absent owner denied");
    }
}
