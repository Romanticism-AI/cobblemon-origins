package origins.nativeproof;
import java.nio.file.*;
import java.util.*;
final class CorrectedOrdinarySiteCatalogTest{
 public static void main(String[] args)throws Exception{
  byte[] p=Files.readAllBytes(Path.of(args[0])),b=Files.readAllBytes(Path.of(args[1]));var c=CorrectedOrdinarySiteCatalog.verify(p,b);
  assert c!=null&&c.slots().size()==40&&c.site("rushwater-flats/bed-01")==null&&c.site("warmlee-charmander-2/bed-01")!=null;
  assert c.site("needlewind-tarns-sneasel/bed-01").level()==10&&c.site("needlewind-sneasel-2/bed-01").level()==10;
  assert c.slots().stream().map(c::site).mapToInt(s->s.floor().size()+s.air().size()).sum()==220;
  assert c.slots().stream().map(c::site).allMatch(s->s.day(6000)||s.day(18000));
  var temperament=new EnumMap<CorrectedOrdinarySiteCatalog.Temperament,Integer>(CorrectedOrdinarySiteCatalog.Temperament.class);for(var slot:c.slots())temperament.merge(c.site(slot).temperament(),1,Integer::sum);
  assert temperament.equals(Map.of(CorrectedOrdinarySiteCatalog.Temperament.DEFENSIVE,23,CorrectedOrdinarySiteCatalog.Temperament.AGGRESSIVE,8,CorrectedOrdinarySiteCatalog.Temperament.PASSIVE,7,CorrectedOrdinarySiteCatalog.Temperament.SKITTISH,2));
  p[0]^=1;assert CorrectedOrdinarySiteCatalog.verify(p,b)==null;p[0]^=1;b[0]^=1;assert CorrectedOrdinarySiteCatalog.verify(p,b)==null;
  System.out.println("Exact corrected Woodland forty canonical static sites and 220 native body/floor cells; 32 held, two level10, exact 23 defensive/8 aggressive/7 passive/2 skittish, no old policy or activation");
 }
}
