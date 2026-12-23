package origins.nativeproof;
import java.nio.file.*;
import java.util.*;
final class CorrectedBalancedEcologyReviewBookTest {
 public static void main(String[] args)throws Exception{
  if(args.length!=1)throw new IllegalArgumentException("exact evidence path");
  byte[] raw=Files.readAllBytes(Path.of(args[0]));var book=CorrectedBalancedEcologyReviewBook.read(raw).orElseThrow();
  if(book.activated()||book.dryReview().size()!=51||book.conditionalFutureReview().size()!=51)throw new AssertionError("review only 51 dry/conditional selections");
  for(String realm:CorrectedBalancedEcologyReviewBook.REALMS){var roles=new HashSet<String>();var count=new HashMap<Integer,Integer>();for(var c:book.conditionalFutureReview().values())if(c.realm().equals(realm)){if(c.nativeFeetCenter().get(0)-Math.floor(c.nativeFeetCenter().get(0))!=.5||c.nativeFeetCenter().get(2)-Math.floor(c.nativeFeetCenter().get(2))!=.5)throw new AssertionError("not exact native half-block center");roles.add(c.role());count.merge(c.level()<=3?0:c.level()<=6?1:2,1,Integer::sum);}if(!roles.equals(CorrectedBalancedEcologyReviewBook.ROLES)||!count.equals(Map.of(0,6,1,6,2,5)))throw new AssertionError(realm);}
  byte[] altered=raw.clone();altered[0]^=1;if(CorrectedBalancedEcologyReviewBook.read(altered).isPresent()||CorrectedBalancedEcologyReviewBook.read(new byte[0]).isPresent())throw new AssertionError("nonexact source accepted");
  System.out.println("PASS typed exact 51-seat dry + 51-seat conditional review, all six canonical roles in each future realm, no activation");
 }
}
