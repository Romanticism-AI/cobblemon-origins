package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
public final class CorrectedCombatBaseCurveTest{
 private static int checks;private static void ok(boolean x){checks++;if(!x)throw new AssertionError("check "+checks);}
 public static void main(String[] args)throws Exception{
  var path=Path.of(args[0]);var curve=CorrectedCombatBaseCurve.readExact(path);ok(CorrectedCombatBaseCurve.PIN.equals(RootBondPolicy.digest(path)));
  ok(curve.at(0)==null&&curve.at(11)==null);for(int i=1;i<=10;i++){var v=curve.at(i);ok(v.valid()&&v.level()==i&&v.milliB()==3000+250*(i-1)&&v.milliH()==2000+250*(i-1));if(i>1)ok(v.milliB()-curve.at(i-1).milliB()==250&&v.milliH()-curve.at(i-1).milliH()==250);}
  int early=(int)Math.ceil(20_000d/curve.at(1).milliB());int late=(int)Math.ceil(20_000d/curve.at(10).milliB());ok(early==7&&late==4);
  var tmp=Files.createTempFile("origins-combat-curve-", ".tsv");try{Files.write(tmp,Files.readAllBytes(path));ok(CorrectedCombatBaseCurve.readExact(tmp).at(4).equals(curve.at(4)));Files.writeString(tmp,"changed");try{CorrectedCombatBaseCurve.readExact(tmp);throw new AssertionError();}catch(IOException expected){checks++;}}finally{Files.delete(tmp);}
  try{new CorrectedNativeCombatValueAuthority(null,curve);throw new AssertionError();}catch(NullPointerException expected){checks++;}
  System.out.println("PASS unmounted gear-neutral B/H curve pin and candidate model checks="+checks+"; 20HP nominal reference only (7/4 hits); no native balance claim");
 }
}
