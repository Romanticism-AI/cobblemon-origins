package origins.partybond.root;
import static origins.partybond.root.GibleFissureLine.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeGibleFissureLineTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=NativeGibleFissureLine.candidateOnly(false,null,null,null,null,null,null,null,null,null);
    for(var k:Step.values())ok(off.invoke(new Object(),0,k).status()==Status.OFF);
    var a=new V(0,1,0);var b=new V(3,1,4);var p=new Pair(a,b);
    var box=NativeGibleFissureLine.lane(p);ok(box!=null&&box.field_1323==-.5&&box.field_1320==3.5&&box.field_1321==-.5&&box.field_1324==4.5);
    ok(NativeGibleFissureLine.lane(new Pair(a,new V(4,1,4)))==null&&NativeGibleFissureLine.lane(new Pair(a,new V(0,2,5)))==null);
    ok(PrivateIceMarker.silk(a,b).size()==11);
    ok(NativeGibleIncoming.positive(20,0,19,0)&&NativeGibleIncoming.positive(20,2,20,1)&&!NativeGibleIncoming.positive(20,0,20,0)&&!NativeGibleIncoming.positive(20,0,0,0)&&!NativeGibleIncoming.positive(20,0,21,0));
    var incoming=new NativeGibleIncoming(null,null,null,null);ok(!incoming.begin(null,null,null,null,0)&&incoming.finish(null,null,null,null,0,true)==null);
    ok(CAST==7&&COOLDOWN==180&&REFLECT_CD==180&&LIFETIME==100&&MAX_ANCHOR==7&&MAX_LENGTH==5&&HALF_WIDTH==.5);
    System.out.println("PASS F072 native fissure OFF: 5x1, 7t/180t/100t, real positive incoming melee witness, private visual and geometry candidate");
 }
}
