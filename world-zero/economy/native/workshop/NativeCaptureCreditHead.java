package origins.workshop;

import java.nio.charset.StandardCharsets;
import java.util.*;
/** Explicit future common credit-head digest; historical v1 stock marker
 * remains read-only and is never migrated, rewritten or accepted as a new marker. */
final class NativeCaptureCreditHead{
 record Head(String owner,String world,String realm,long revision,String lastNonce,List<Integer> credits,List<String> stockDigests){
  Head{credits=List.copyOf(credits);stockDigests=List.copyOf(stockDigests);}
 }
 static boolean valid(Head h){
  return h!=null&&NativeCaptureStockReceipt.uuid(h.owner)&&NativeCaptureStockReceipt.uuid(h.world)&&NativeCaptureStockReceipt.uuid(h.lastNonce)&&
    new HashSet<>(List.of(h.owner,h.world,h.lastNonce)).size()==3&&Set.of("Articuno","Zapdos","Moltres").contains(h.realm)&&h.revision>=1&&
    NativeCaptureSupplyProjection.credits(h.credits)&&h.stockDigests.size()==4&&h.stockDigests.stream().distinct().count()==4&&h.stockDigests.stream().allMatch(NativeCaptureStockReceipt::hash);
 }
 static String digest(Head h){
  if(!valid(h))return null;
  String vector=String.join(",",h.credits.stream().map(String::valueOf).toList());
  return FinalPhysicalStageScope.digest(String.join("\n","origins/capture-credit-head/2",h.owner,h.world,h.realm,Long.toString(h.revision),h.lastNonce,vector,String.join(",",h.stockDigests),"").getBytes(StandardCharsets.US_ASCII));
 }
 static Head historical(NativeCaptureStockReceipt.Mark m){
  if(!NativeCaptureStockReceipt.valid(m))return null;
  var i=m.identity();return new Head(i.owner(),i.world(),i.realm(),i.revision(),i.nonce(),m.creditsAfter(),m.stockDigests());
 }
 static Head barter(NativeCaptureBarterReceipt.Mark m){
  if(!NativeCaptureBarterReceipt.valid(m))return null;
  var i=m.identity();return new Head(i.owner(),i.world(),i.realm(),i.revision(),i.nonce(),m.creditsAfter(),m.stockDigests());
 }
 /** Independently supplied durable credit head must match exactly ONE real
  * native marker; an older marker can remain as historical evidence only.
  * No highest-revision heuristic or silent v1-to-v2 marker alias. */
 static Head ordinaryV2(NativeCaptureStockV2Receipt.Mark m){
  return NativeCaptureStockV2Receipt.valid(m)?NativeCaptureStockV2Receipt.after(m):null;
 }
 static Head exact(String durableDigest,NativeCaptureStockReceipt.Mark stock,NativeCaptureBarterReceipt.Mark barter){
  return exactAll(durableDigest,stock,barter,null);
 }
 static Head exactAll(String durableDigest,NativeCaptureStockReceipt.Mark stock,NativeCaptureBarterReceipt.Mark barter,NativeCaptureStockV2Receipt.Mark v2){
  return exactAll(durableDigest,stock,barter,v2,null);
 }
 static Head exactAll(String durableDigest,NativeCaptureStockReceipt.Mark stock,NativeCaptureBarterReceipt.Mark barter,NativeCaptureStockV2Receipt.Mark v2,NativeCaptureStockReturnReceipt.Mark returned){
  if(!NativeCaptureStockReceipt.hash(durableDigest))return null;
  var a=historical(stock);var b=barter(barter);var c=ordinaryV2(v2);var d=NativeCaptureStockReturnReceipt.valid(returned)?NativeCaptureStockReturnReceipt.after(returned):null;
  if(stock!=null&&a==null||barter!=null&&b==null||v2!=null&&c==null||returned!=null&&d==null)return null;
  var list=java.util.stream.Stream.of(a,b,c,d).filter(Objects::nonNull).toList();if(list.isEmpty())return null;
  var first=list.getFirst();
  if(list.stream().anyMatch(h->!h.owner.equals(first.owner)||!h.world.equals(first.world)||!h.realm.equals(first.realm)||!h.stockDigests.equals(first.stockDigests))||
     list.stream().map(Head::revision).distinct().count()!=list.size())return null;
  var matches=list.stream().filter(h->durableDigest.equals(digest(h))).toList();
  if(matches.size()!=1)return null;
  var match=matches.getFirst();return list.stream().anyMatch(h->h.revision>match.revision)?null:match;
 }
 private NativeCaptureCreditHead(){}
}
