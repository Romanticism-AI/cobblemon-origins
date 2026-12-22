package origins.partybond.root;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeSouthernChargeTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var torch=NativeTorchicHeat.candidateOnly(false,null,null,null,null,null,null,null,null,null);ok(!torch.advance(0));
    var poli=NativePoliwagEddy.candidateOnly(false,null,null,null,null,null,null,null,null,null);ok(!poli.advance(0));
    var absorb=new NativePoliwagWaterAbsorb(null,null,null,null,null);ok(absorb.beforeNativeAbsorption(null,10,0)==10&&!absorb.afterNativeDamage(null,0)&&NativePoliwagWaterAbsorb.reduce(10)==8);
    ok(NativePoliwagEddy.validBand(NativePoliwagEddy.Band.POUND,2.8*2.8)&&!NativePoliwagEddy.validBand(NativePoliwagEddy.Band.POUND,2.81*2.81)&&NativePoliwagEddy.validBand(NativePoliwagEddy.Band.WATER_GUN,4.5*4.5)&&!NativePoliwagEddy.validBand(NativePoliwagEddy.Band.WATER_GUN,4.49*4.49));
    var heat=new NativeChargeWindow(3,120);ok(heat.gain(0)&&heat.gain(20)&&heat.gain(40)&&!heat.gain(60)&&heat.count(120)==2);long r=heat.revision();ok(!heat.consume(3,r,120)&&heat.consume(2,r,120)&&heat.count(120)==0);
    var eddy=new NativeChargeWindow(2,200);ok(eddy.gain(0)&&eddy.gain(160)&&!eddy.gain(180)&&eddy.count(199)==2&&eddy.count(200)==1&&eddy.count(360)==0);
    var w=new TorchicStillWindow();var p=new V(0,0,0);for(int t=1;t<=16;t++){var q=new V(t*.05,0,0);ok(w.advance(t,p,q));p=q;}ok(w.stable(16)&&!w.stable(17));
    w.clear();p=new V(0,0,0);for(int t=1;t<=16;t++){var q=new V(t%2*.1,0,0);ok(w.advance(t,p,q));p=q;}ok(!w.stable(16)); // cumulative1.6, cannot hide by circling
    ok(NativeSouthernDirect.Skill.PECK.pct==125&&NativeSouthernDirect.Skill.POUND.pct==125&&NativeSouthernDirect.Skill.WATER_GUN.pct==115);
    System.out.println("PASS F084/F088 native charge OFF: exact cumulative16t <1, Heat cap3/120t/20t, Eddy bands cap2/200t/160t, Water20%");
 }
}
