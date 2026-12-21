package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.DewpatchVoluntaryMotionFence.*;
final class DewpatchVoluntaryMotionFenceTest{
    static void ok(boolean b){if(!b)throw new AssertionError();}
    static Motion m(Scope s,int t,V before,V after,Kind k){
        return new Motion(new Object(),new Object(),new Object(),k==Kind.ACCEPTED_VOLUNTARY?new Object():null,s,t,before,after,k,true,true,true,true,true);
    }
    public static void main(String[] args){
        var s=new Scope(new Object(),new Object(),new Object(),UUID.randomUUID(),new Object(),new Object(),new Object(),UUID.randomUUID(),1,20,140);
        var a=new Authority(){public boolean current(Scope scope,V v,int t){return scope.same(s);}
            public boolean admitted(Motion exact){return true;}};
        var f=new DewpatchVoluntaryMotionFence(true,a);var v0=new V(0,1,0);var v1=new V(.4,1,0);var v2=new V(1.1,2,0);
        ok(!f.begin(s,v0,19)&&f.begin(s,v0,20)&&f.observe(m(s,21,v0,v1,Kind.ACCEPTED_VOLUNTARY)));
        ok(f.finish(s,v1,21)==null&&f.observe(m(s,22,v1,v1,Kind.VERIFIED_STATIONARY))&&f.observe(m(s,23,v1,v2,Kind.ACCEPTED_VOLUNTARY)));
        var proof=f.finish(s,v2,23);ok(proof!=null&&Math.abs(proof.voluntaryBlocks()-1.1)<1e-12&&proof.start()==20&&proof.end()==23&&proof.trackedContinuously());
        ok(f.finish(s,v2,23)==null&&!f.begin(s,v0,24));
        for(var kind:new Kind[]{Kind.TELEPORT,Kind.SHOVE,Kind.MOUNT,Kind.UNKNOWN}){
            var x=new DewpatchVoluntaryMotionFence(true,a);ok(x.begin(s,v0,20)&&!x.observe(m(s,21,v0,new V(10,1,0),kind))&&x.finish(s,new V(10,1,0),21)==null);
        }
        var missed=new DewpatchVoluntaryMotionFence(true,a);ok(missed.begin(s,v0,20)&&!missed.observe(m(s,22,v0,v2,Kind.ACCEPTED_VOLUNTARY)));
        var stationary=new DewpatchVoluntaryMotionFence(true,a);ok(stationary.begin(s,v0,20)&&!stationary.observe(m(s,21,v0,v2,Kind.VERIFIED_STATIONARY)));
        var vertical=new DewpatchVoluntaryMotionFence(true,a);var vY=new V(0,3,0);
        ok(vertical.begin(s,v0,20)&&vertical.observe(m(s,21,v0,vY,Kind.ACCEPTED_VOLUNTARY))&&vertical.finish(s,vY,21)==null);
        System.out.println("PASS synthetic F035 voluntary movement provenance: continuous accepted horizontal travel, one patch/recipient, teleport/shove/mount/gap/vertical-only rejected");
    }
}
