package origins.nativeproof;
import java.util.*;
final class CorrectedOrdinaryCompositionUnitTest{
 public static void main(String[] args){
  var pins=List.of("a".repeat(64),"b".repeat(64),"c".repeat(64),"d".repeat(64),"e".repeat(64),"f".repeat(64));int n=0;
  if(!CorrectedOrdinaryCompositionUnit.independent(pins.toArray(String[]::new)))throw new AssertionError();n++;
  for(int i=0;i<6;i++){for(int j=0;j<6;j++)if(i!=j){var p=new ArrayList<>(pins);p.set(i,p.get(j));if(CorrectedOrdinaryCompositionUnit.independent(p.toArray(String[]::new)))throw new AssertionError();n++;}for(var bad:List.of("", "0".repeat(64),"A".repeat(64),"1".repeat(63))){var p=new ArrayList<>(pins);p.set(i,bad);if(CorrectedOrdinaryCompositionUnit.independent(p.toArray(String[]::new)))throw new AssertionError();n++;}}
  if(CorrectedOrdinaryCompositionUnit.independent()||CorrectedOrdinaryCompositionUnit.independent((String[])null))throw new AssertionError();n+=2;
  System.out.println("PASS "+n+" independent ordinary POPULATION native receipt key pin cases; no activation");
 }
}
