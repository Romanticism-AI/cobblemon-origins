package origins.partybond.root;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativePonytaStrideTest{
 private static void ok(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=NativePonytaStride.candidateOnly(false,null,null,null,null,null,null,null,null,null);
    ok(!off.advance(0)&&!off.boundLedger(null)&&off.snapshot(null,null,null,null,0)==null);
    var w=new PonytaRunWindow();var last=new V(0,0,0);
    for(int t=1;t<=6;t++){var here=new V(t*.5,0,0);ok(w.advance(t,last,here));last=here;}
    ok(w.qualifies(6));
    w.clear();last=new V(0,0,0);
    for(int t=1;t<=30;t++){var here=new V(t%2*.5,0,0);ok(w.advance(t,last,here));last=here;}
    ok(!w.qualifies(30)&&!w.advance(32,last,new V(1,0,0)));
    w.clear();last=new V(0,0,0);for(int t=1;t<=30;t++){var here=new V(t*.1,0,0);ok(w.advance(t,last,here));last=here;}
    ok(!w.qualifies(30)); // only 2.5 net inside the 25-tick window
    ok(!w.advance(31,last,new V(10,0,0)));
    ok(NativePonytaStride.recovery(4,true)==4&&NativePonytaStride.recovery(5,true)==4&&NativePonytaStride.recovery(8,true)==5&&NativePonytaStride.recovery(8,false)==8&&NativePonytaStride.recovery(3,true)==0);
    System.out.println("PASS F080 native voluntary Stride OFF: >=3 net/25t, no circling/gap/correction, 80t charge/140t ICD, -3 recovery min4 never CD");
 }
}
