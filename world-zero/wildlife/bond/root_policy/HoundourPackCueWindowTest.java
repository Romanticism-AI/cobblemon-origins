package origins.partybond.root;
final class HoundourPackCueWindowTest{
 private static void ok(boolean v){if(!v)throw new AssertionError();}
 public static void main(String[] args){
    var p=new HoundourPackCueWindow();
    ok(p.bonus(0,true,true)==0&&!p.canAlly(0));
    p.called(10);ok(p.bonus(10,true,true)==6&&p.bonus(89,true,true)==6&&p.bonus(90,true,true)==0);
    ok(p.bonus(89,true,false)==0&&p.bonus(89,false,true)==0);
    ok(p.ownIntervening(20)&&p.bonus(21,true,true)==0);
    p.called(100);ok(p.canAlly(179)&&!p.canAlly(180)&&p.earnAlly(179)&&p.bonus(199,false,false)==12&&p.bonus(200,false,true)==0);
    ok(!p.consume(6,199,false)&&p.consume(12,199,false)&&!p.consume(12,199,false)&&p.bonus(199,false,true)==0);
    p.called(200);ok(p.consume(6,201,true)&&p.bonus(202,true,true)==0);
    p.called(210);ok(!p.consume(6,290,true)&&p.bonus(289,true,true)==6);p.clear();ok(p.bonus(289,true,true)==0);
    var off=new NativePackCueObservation(null,null,null);
    ok(!off.begin(new Object(),null,null,null,1,0)&&off.finish(new Object(),null,null,null,1,0,true)==null);
    ok(!NativePackCueObservation.directSource(null,null));
    System.out.println("PASS F075 Pack Cue direct witness OFF, ally 12/solo 6, half-open 80t window and 100t mark, one positive consume");
 }
}
