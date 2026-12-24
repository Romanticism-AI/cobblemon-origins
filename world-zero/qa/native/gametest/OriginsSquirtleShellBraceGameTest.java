package origins.partybond.root;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Isolated test-only tagged stock mock: exact operand, native health and
 * absorption readback; does not mount private runtime or grant Torrent. */
public final class OriginsSquirtleShellBraceGameTest implements FabricGameTest{
 public static final String TAG="origins_fixture_squirtle_shell_brace";
 public static float fixture(class_1657 p,class_1282 src,float stock){
  if(p==null||src==null||!p.method_5752().contains(TAG)||!(src.method_5529() instanceof class_1657 attacker))return stock;
  var a=attacker.method_19538();var b=p.method_19538();boolean front=SquirtleShellBrace.frontal(p.method_36454(),a.field_1352-b.field_1352,a.field_1350-b.field_1350);
  float out=SquirtleShellBrace.operand(stock,0,src.method_5526()==attacker,front,false);
  if(out<stock)p.method_5738(TAG);
  return out;
 }
 private static class_1657 mock(class_4516 c,double x,double z,boolean guard,float abs){
  var p=c.method_36021(class_1934.field_9215);var at=c.method_36052(new class_2338(2,2,2));p.method_5814(at.method_10263()+x+.5,at.method_10264(),at.method_10260()+z+.5);p.method_36456(0);p.method_6033(20);p.method_5996(class_5134.field_45124).method_6192(abs);p.method_6073(abs);c.method_46226(p.method_6067()==abs,"exact initial native absorption");if(guard)p.method_5780(TAG);return p;
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void actualSquirtleMock(class_4516 c){
  var front=mock(c,0,2,false,3);var rear=mock(c,0,-2,false,3);var side=mock(c,-Math.sqrt(3),1,false,3); // exactly 60°, F025 eligible, F026 refused
  var stock=mock(c,0,0,false,3);var armed=mock(c,0,0,true,3);var back=mock(c,0,0,true,3);var sideways=mock(c,0,0,true,3);var absorb=mock(c,0,0,true,20);
  var f=front.method_48923().method_48802(front);var r=rear.method_48923().method_48802(rear);var q=side.method_48923().method_48802(side);
  c.method_46226(CorrectedClassDamageHook.transformed(),"actual production guard seam loaded unmounted");
  c.method_46226(stock.method_5643(f,10)&&stock.method_6032()==13&&stock.method_6067()==0,"stock damage and absorption");
  c.method_46226(armed.method_5643(f,10)&&armed.method_6032()==16.5f&&armed.method_6067()==0&&!armed.method_5752().contains(TAG),"exact first frontal 35% mock reduction before absorption");
  c.method_46226(back.method_5643(r,10)&&back.method_6032()==13&&back.method_5752().contains(TAG),"rear stock attack unconsumed");
  c.method_46226(sideways.method_5643(q,10)&&sideways.method_6032()==13&&sideways.method_5752().contains(TAG),"60 degree stock unchanged for exact +/-55 guard");
  c.method_46226(absorb.method_5643(f,10)&&absorb.method_6032()==20&&absorb.method_6067()==13.5f&&!absorb.method_5752().contains(TAG),"actual first hit wholly absorbed");
  boolean torrent=SquirtleShellBrace.qualifiesTorrent(10,6.5f,absorb.method_6063(),20,20,absorb.method_6032(),absorb.method_6067(),true);
  c.method_46226(torrent,"actual settled blocked operand qualifies detached threshold only");
  c.method_46226(!SquirtleShellBrace.qualifiesTorrent(10,6.5f,absorb.method_6063(),20,20,absorb.method_6032(),14,true),"fabricated absorption change denied");
  c.method_35951(25,()->{
   armed.field_6008=0; // stock mock fixture's world does not tick player immunity
   c.method_46226(armed.method_5643(f,10)&&armed.method_6032()==6.5f,"one use, subsequent stock hit unchanged");
   System.out.println("ORIGINS_SQUIRTLE_MOCK {\"stockHp\":13,\"guardHp\":16.5,\"rearHp\":13,\"sideHp\":13,\"secondHp\":6.5,\"fullyAbsorbedHp\":20,\"fullyAbsorbedRemaining\":13.5,\"torrentBlocked\":true,\"fixtureOnly\":true,\"authenticated\":false}");c.method_36036();
  });
 }
}
