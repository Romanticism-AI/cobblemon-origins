package origins.equipment;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
final class CorrectedPresentationCompositionUnitTest{
 static int n;static void need(boolean x){n++;if(!x)throw new AssertionError("presentation "+n);}
 public static void main(String[] args)throws Exception{
  var offered=CorrectedPresentationCompositionUnit.PackState.OFFERED;var accepted=CorrectedPresentationCompositionUnit.PackState.ACCEPTED;var downloaded=CorrectedPresentationCompositionUnit.PackState.DOWNLOADED;var loaded=CorrectedPresentationCompositionUnit.PackState.CLIENT_REPORTED_LOADED;
  need(CorrectedPresentationCompositionUnit.advance(offered,class_2856.class_2857.field_13017)==null);
  need(CorrectedPresentationCompositionUnit.advance(offered,class_2856.class_2857.field_13016)==accepted);
  need(CorrectedPresentationCompositionUnit.advance(accepted,class_2856.class_2857.field_47704)==downloaded);
  need(CorrectedPresentationCompositionUnit.advance(downloaded,class_2856.class_2857.field_13017)==loaded);
  need(CorrectedPresentationCompositionUnit.advance(accepted,class_2856.class_2857.field_13017)==loaded); // cached client may not report download
  need(CorrectedPresentationCompositionUnit.advance(loaded,class_2856.class_2857.field_47669)==CorrectedPresentationCompositionUnit.PackState.FAILED);
  need(CorrectedPresentationCompositionUnit.advance(CorrectedPresentationCompositionUnit.PackState.FAILED,class_2856.class_2857.field_13017)==null);
  need(CorrectedPresentationCompositionUnit.exactOffer(null,null));need(!CorrectedPresentationCompositionUnit.exactOffer(new CorrectedPresentationCompositionUnit.Offer("https://example.invalid/review.zip","a".repeat(64),"b".repeat(40)),new byte[]{1}));
  var h=new CorrectedPresentationCompositionUnit.Hud(new UUID(0,1),new UUID(0,2),CorrectedGearScope.STAGE,CorrectedGearScope.GEOMETRY,CorrectedGearScope.PACKSET,(1L<<33)+1,5,"c".repeat(64),6,4,7,"Articuno","Stillwing Sanctuary",20,40,7,10);need(CorrectedPresentationCompositionUnit.validHud(h));var key=new SecretKeySpec("u".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update((CorrectedPresentationCompositionUnit.HUD_DOMAIN+"\0").getBytes(java.nio.charset.StandardCharsets.US_ASCII));var tag=mac.doFinal(new com.google.gson.Gson().toJson(h.fields()).getBytes(java.nio.charset.StandardCharsets.US_ASCII));need(CorrectedPresentationCompositionUnit.verifyHud(new CorrectedPresentationCompositionUnit.SignedHud(h,tag),h,key));tag[0]^=1;need(!CorrectedPresentationCompositionUnit.verifyHud(new CorrectedPresentationCompositionUnit.SignedHud(h,tag),h,key));
  need(!CorrectedPresentationCompositionUnit.range(-1,10)&&!CorrectedPresentationCompositionUnit.range(11,10)&&CorrectedPresentationCompositionUnit.range(10,10)&&CorrectedPresentationCompositionUnit.range(-1,-1)&&!CorrectedPresentationCompositionUnit.range(0,0));need(CorrectedPresentationCompositionUnit.role(6).equals("Guardian"));
  System.out.println("PASS "+n+" native pack status sequence/optional archive/HUD exact HMAC checks, no native client loading or server");
 }
}
