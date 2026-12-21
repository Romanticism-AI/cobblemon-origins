package origins.partybond.root;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.DreepyDriftline.Lane;
final class DreepyLaneContactTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    static V v(double x,double y,double z){return new V(x,y,z);}
    public static void main(String[] a){
        var lane=new Lane(v(0,1,0),v(12,1,0),.5);
        ok(DreepyLaneContact.contact(lane,v(3,0,.45),v(4,2,1.45))!=null); // body's edge, centre doesn't qualify
        ok(DreepyLaneContact.contact(lane,v(3,0,.51),v(4,2,1.45))==null);
        ok(DreepyLaneContact.contact(lane,v(12.01,0,0),v(13,2,.2))==null); // no rounded cap
        ok(DreepyLaneContact.contact(lane,v(-1,0,0),v(-.01,2,.2))==null);
        ok(DreepyLaneContact.contact(lane,v(11.9,0,0),v(13,2,.2))!=null);
        ok(DreepyLaneContact.contact(lane,v(3,1.4,.4),v(4,2,1))==null); // radial, not square
        ok(DreepyLaneContact.contact(lane,v(3,1.3,.4),v(4,2,1))!=null);
        var reverse=new Lane(v(12,3,0),v(0,0,0),.625);
        ok(DreepyLaneContact.contact(reverse,v(5.8,1.4,.6),v(6.2,1.7,1))!=null);
        ok(DreepyLaneContact.contact(reverse,v(5.8,1.4,.64),v(6.2,1.7,1))==null);
        var diagonal=new Lane(v(0,0,0),v(3,0,3),.5);
        ok(DreepyLaneContact.contact(diagonal,v(3,-.1,2.8),v(3.3,.1,3.2))!=null);
        ok(DreepyLaneContact.contact(diagonal,v(3.01,-.1,3.01),v(3.3,.1,3.2))==null);
        var direct=new Lane(v(0,1,0),v(8,1,0),0);
        ok(DreepyLaneContact.contact(direct,v(3,0,-.1),v(4,2,.2))!=null);
        ok(DreepyLaneContact.contact(direct,v(3,0,.01),v(4,2,.2))==null);
        var flux=new Lane(v(0,1,0),v(8,1,0),1.3);
        ok(DreepyLaneContact.fluxBridgeContact(flux,v(3,0,1.28),v(4,2,2))!=null&&DreepyLaneContact.fluxBridgeContact(flux,v(3,0,1.31),v(4,2,2))==null);
        ok(DreepyLaneContact.contact(flux,v(3,0,1.28),v(4,2,2))==null&&DreepyLaneContact.fluxBridgeContact(lane,v(3,0,.45),v(4,2,1.45))==null);
        System.out.println("PASS F040 finite-cylinder body contacts, flat caps, radial widths, diagonal sloping return and zero-width first-target ray");
    }
}
