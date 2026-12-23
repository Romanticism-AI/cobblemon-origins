package origins.partybond.root;
import java.nio.file.Path;
import java.io.IOException;
public final class CorrectedCombatBaseCurveV2Test{
 private static int checks;private static void ok(boolean v){checks++;if(!v)throw new AssertionError("check "+checks);}
 public static void main(String[] args)throws Exception{
  var v1=CorrectedCombatBaseCurve.readExact(Path.of(args[0]));var v2=CorrectedCombatBaseCurve.readExactV2(Path.of(args[1]));
  ok(v1.policySha().equals(CorrectedCombatBaseCurve.PIN)&&v2.policySha().equals(CorrectedCombatBaseCurve.STOCK_REVIEW_V2_PIN)&&!v1.policySha().equals(v2.policySha()));
  for(int l=1;l<=10;l++)ok(v2.at(l).milliB()==1000+(l-1)*125&&v2.at(l).milliH()==v1.at(l).milliH()&&v2.at(l).milliB()<v1.at(l).milliB());
  try{CorrectedCombatBaseCurve.readExact(Path.of(args[1]));throw new AssertionError();}catch(IOException expected){checks++;}
  try{CorrectedCombatBaseCurve.readExactV2(Path.of(args[0]));throw new AssertionError();}catch(IOException expected){checks++;}
  System.out.println("PASS V2 candidate exact B curve separate explicit pin checks="+checks+"; V1 unchanged, no default promotion");
 }
}
