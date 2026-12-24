package origins.partybond.root;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Test-only tagged mock, actual stock postarmor/preabsorption seam. */
public final class OriginsSphealBreakwaterGameTest implements FabricGameTest{
 public static final String TAG="origins_fixture_spheal_breakwater";
 public static float fixture(class_1657 p,class_1282 src,float stock){
  if(p==null||src==null||!p.method_5752().contains(TAG)||!(src.method_5529() instanceof class_1657 attacker))return stock;
  var a=attacker.method_19538();var b=p.method_19538();double x=a.field_1352-b.field_1352,z=a.field_1350-b.field_1350,n=Math.hypot(x,z),yaw=Math.toRadians(p.method_36454());
  boolean front=n>1e-8&&(-Math.sin(yaw)*x+Math.cos(yaw)*z)/n>=.5-1e-9;
  float out=SphealBreakwaterBrace.operand(stock,0,src.method_5526()==attacker,front,false);
  if(out<stock)p.method_5738(TAG);
  return out;
 }
 private static class_1657 mock(class_4516 c,double x,double z,boolean guard){
  var p=c.method_36021(class_1934.field_9215);var at=c.method_36052(new class_2338(2,2,2));p.method_5814(at.method_10263()+x+.5,at.method_10264(),at.method_10260()+z+.5);p.method_36456(0);p.method_6033(20);p.method_5996(class_5134.field_45124).method_6192(3);p.method_6073(3);c.method_46226(p.method_6067()==3,"exact initial native absorption");if(guard)p.method_5780(TAG);return p;
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void actualSphealMock(class_4516 c){
  var front=mock(c,0,2,false);var rear=mock(c,0,-2,false);
  var stock=mock(c,0,0,false);var armed=mock(c,0,0,true);var back=mock(c,0,0,true);
  var f=front.method_48923().method_48802(front);var r=rear.method_48923().method_48802(rear);
  c.method_46226(CorrectedClassDamageHook.transformed(),"actual production guard seam loaded unmounted");
  boolean stockHit=stock.method_5643(f,10);System.out.println("SPHEAL STOCK ACTUAL "+stockHit+" hp="+stock.method_6032()+" abs="+stock.method_6067());c.method_46226(stockHit&&stock.method_6032()==13&&stock.method_6067()==0,"stock damage and absorption");
  armed.field_6008=0; // test-only mock is not ticked by world, clear stock hurt-immunity between attacks
   c.method_46226(armed.method_5643(f,10)&&armed.method_6032()==16&&armed.method_6067()==0&&!armed.method_5752().contains(TAG),"exact first frontal 30% mock reduction before absorption");
  c.method_46226(back.method_5643(r,10)&&back.method_6032()==13&&back.method_5752().contains(TAG),"rear stock attack does not consume brace");
  c.method_35951(25,()->{
   armed.field_6008=0; // test-only mock is not ticked by world, clear stock hurt-immunity between attacks
   c.method_46226(armed.method_5643(f,10)&&armed.method_6032()==6,"one use, subsequent stock hit unchanged");
   System.out.println("ORIGINS_SPHEAL_MOCK {\"stockHp\":13,\"guardHp\":16,\"rearHp\":13,\"secondHp\":6,\"fixtureOnly\":true,\"authenticated\":false}");c.method_36036();
  });
 }
}
