package origins.workshop;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_7225;
import net.minecraft.class_7923;
/** Detached stock recipe projection; actual Cobblemon registry required for stock balls.
 * No native crafting receiver or inventory writer. */
final class NativeCaptureSupplyProjection{
 static final List<String> ITEMS=List.of(NativeCaptureBallStock.APR,NativeCaptureBallStock.RAW,NativeCaptureBallStock.METAL,NativeCaptureBallStock.BALL);
 record Cell(String item,String digest,int count,boolean plainStock){}
 record Plan(String action,List<Integer> creditsBefore,List<Integer> creditsAfter,List<Cell> before,List<Cell> after){Plan{creditsBefore=List.copyOf(creditsBefore);creditsAfter=List.copyOf(creditsAfter);before=Collections.unmodifiableList(new ArrayList<>(before));after=Collections.unmodifiableList(new ArrayList<>(after));}}
 static List<Cell> read(class_1799[] inventory,class_7225.class_7874 registry,Map<String,String> stock){if(inventory==null||inventory.length!=41||registry==null||stock==null||!stock.keySet().equals(Set.copyOf(ITEMS)))return null;try{var result=new ArrayList<Cell>();for(var stack:inventory){if(stack==null)return null;if(stack.method_7960()){result.add(null);continue;}var item=class_7923.field_41178.method_10221(stack.method_7909());var c=WorkshopNativeProjection.cell(stack,registry);if(item==null||c==null)return null;String id=item.toString();boolean plain=stock.containsKey(id)&&stock.get(id).equals(c.digest())&&NativeCaptureBallStock.plain(stack,id,registry);result.add(new Cell(id,c.digest(),c.count(),plain));}return Collections.unmodifiableList(result);}catch(RuntimeException|LinkageError refusal){return null;}}
 static boolean credits(List<Integer> c){return c!=null&&c.size()==4&&c.stream().allMatch(n->n!=null&&n>=0);}
 static class_1799[] project(Plan p,class_1799[] original,class_7225.class_7874 reg){var stock=NativeCaptureBallStock.fingerprints(reg);return stock==null?null:projectExact(p,original,reg,stock);}
 /** Test fixture may supply detached synthetic Apricorn/Ball digests only for actual vanilla copper refinement.
  * The public candidate always calls fingerprints() above and refuses absent registry. */
 static class_1799[] detachedRefineFixture(Plan p,class_1799[] original,class_7225.class_7874 reg,Map<String,String> partial){if(p==null||!p.action.equals("blacksmith_refine")||!Objects.equals(partial.get(NativeCaptureBallStock.RAW),NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.RAW,reg))||!Objects.equals(partial.get(NativeCaptureBallStock.METAL),NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.METAL,reg)))return null;return projectExact(p,original,reg,partial);}
 private static class_1799[] projectExact(Plan p,class_1799[] original,class_7225.class_7874 reg,Map<String,String> stock){if(p==null||!credits(p.creditsBefore)||!credits(p.creditsAfter)||p.before.size()!=41||p.after.size()!=41||!p.before.equals(read(original,reg,stock)))return null;int[] consume;String output;int n;if(p.action.equals("blacksmith_refine")){consume=new int[]{0,1,0,0};output=NativeCaptureBallStock.METAL;n=1;}else if(p.action.equals("artisan_assemble")){consume=new int[]{4,0,1,0};output=NativeCaptureBallStock.BALL;n=4;}else return null;
  var expected=new ArrayList<>(p.creditsBefore);var cells=new ArrayList<>(p.before);var next=original.clone();
  for(int k=0;k<4;k++){int need=consume[k];if(expected.get(k)<need)return null;String item=ITEMS.get(k);for(int i=0;i<36&&need>0;i++){var c=cells.get(i);if(c!=null&&c.plainStock&&c.item.equals(item)&&c.digest.equals(stock.get(item))){int take=Math.min(need,c.count);int rem=c.count-take;next[i]=rem==0?class_1799.field_8037:next[i].method_46651(rem);cells.set(i,rem==0?null:new Cell(item,c.digest,rem,true));need-=take;}}if(need!=0)return null;expected.set(k,expected.get(k)-consume[k]);}
  int index=ITEMS.indexOf(output);long credit=(long)expected.get(index)+n;if(credit>Integer.MAX_VALUE)return null;expected.set(index,(int)credit);int remaining=n;String digest=stock.get(output);
  for(int i=0;i<36&&remaining>0;i++){var c=cells.get(i);if(c!=null&&c.plainStock&&c.item.equals(output)&&c.digest.equals(digest)&&c.count<64){int add=Math.min(64-c.count,remaining);if(next[i].method_7914()<c.count+add)return null;next[i]=next[i].method_46651(c.count+add);cells.set(i,new Cell(output,digest,c.count+add,true));remaining-=add;}}
  for(int i=0;i<36&&remaining>0;i++)if(cells.get(i)==null){int add=Math.min(64,remaining);var stack=NativeCaptureBallStock.stock(output,add);if(stack==null)return null;next[i]=stack;cells.set(i,new Cell(output,digest,add,true));remaining-=add;}
  if(remaining!=0||!expected.equals(p.creditsAfter)||!cells.equals(p.after)||!p.after.equals(read(next,reg,stock)))return null;return next;
 }
}
