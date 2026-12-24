package origins.partybond.root;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Actual original native PlayerEntity final-loss seam using explicitly tagged mock only.
 * This fixture is not the authenticated selected F001 controller. */
public final class OriginsSturdyFinalLossGameTest implements FabricGameTest {
 public static final String TAG="origins_fixture_sturdy_final_loss";
 public static float fixture(class_1657 p,float loss){
  if(p==null||!p.method_5752().contains(TAG))return loss;
  boolean totem=p.method_6047().method_31574(class_1802.field_8288)||p.method_6079().method_31574(class_1802.field_8288);
  return NativeSturdyFinalLossPolicy.adjusted(p.method_6032(),p.method_6063(),loss,totem,true);
 }
 private static class_1657 player(class_4516 c,boolean marked,float hp,float abs){
  var p=c.method_36021(class_1934.field_9215);p.method_6033(hp);p.method_5996(class_5134.field_45124).method_6192(abs);p.method_6073(abs);c.method_46226(p.method_6067()==abs,"actual initialized stock absorption");if(marked)p.method_5780(TAG);return p;
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void actualSturdyFinalLoss(class_4516 c){
  var attacker=player(c,false,20,0);var src=attacker.method_48923().method_48802(attacker);
  var stock=player(c,false,6,3);var marked=player(c,true,6,3);var safe=player(c,true,6,0);var absorbedSafe=player(c,true,6,3);
  c.method_46226(stock.method_5643(src,10)&&stock.method_6032()==0&&stock.method_6067()==0,"unmarked native lethal baseline");
  c.method_46226(marked.method_5643(src,10)&&marked.method_6032()==2&&marked.method_6067()==0,"actual final loss leaves one heart and original absorption spent");
  c.method_46226(safe.method_5643(src,3)&&safe.method_6032()==3,"actual nonlethal final loss unchanged");
  c.method_46226(absorbedSafe.method_5643(src,8)&&absorbedSafe.method_6032()==1&&absorbedSafe.method_6067()==0,"actual absorbed nonlethal final loss unchanged");
  var totem=player(c,true,6,3);totem.method_6122(class_1268.field_5808,new class_1799(class_1802.field_8288));
  c.method_46226(totem.method_5643(src,10)&&totem.method_6032()==1&&!totem.method_6047().method_31574(class_1802.field_8288),"actual native totem takes precedence");
  System.out.println("ORIGINS_STURDY_NATIVE_FINAL_LOSS {\"nativeStockHp\":0,\"fixtureSturdyHp\":2,\"nativeAbsorptionBefore\":3,\"nativeAbsorptionAfter\":0,\"nativeAbsorbedNonlethalHp\":1,\"nativeNonlethalHp\":3,\"nativeTotemHp\":1,\"fixtureOnly\":true,\"selectedBondAuthenticated\":false}");
  c.method_36036();
 }
}
