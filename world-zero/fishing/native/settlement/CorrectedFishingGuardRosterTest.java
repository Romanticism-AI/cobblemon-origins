package origins.fishing;
import com.google.gson.*;
import java.nio.file.*;
import java.util.*;
/** Exact generated typed native guard table matched against independent raw
 * source reconstruction. No game-state call or activation. */
final class CorrectedFishingGuardRosterTest{
 public static void main(String[] args)throws Exception{
  var b=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();
  if(!CorrectedMeltwaterPhysicalReview.SOURCE.equals(b.get("source").getAsString())||!CorrectedMeltwaterPhysicalReview.REGION.equals(b.get("region").getAsString()))throw new AssertionError("foreign native fishing source");
  var match=new HashMap<String,String>();for(var e:b.getAsJsonArray("guards")){var row=e.getAsJsonArray();var p=row.get(0).getAsJsonArray();String xyz=p.get(0)+","+p.get(1)+","+p.get(2),mat=row.get(1).getAsString();if(match.put(xyz,mat)!=null)throw new AssertionError("duplicate source guard");}
  for(var g:CorrectedMeltwaterPhysicalReview.GUARDS){String key=g.x()+","+g.y()+","+g.z();if(!g.block().equals(match.remove(key))||g.source()!=g.block().equals("minecraft:water"))throw new AssertionError("native source guard mismatch "+key);}
  if(!match.isEmpty()||CorrectedMeltwaterPhysicalReview.GUARDS.size()!=49)throw new AssertionError("incomplete native source guard roster");
  System.out.println("PASS exact 49 native corrected guard coordinates/material/source-water flags; no native gameplay.");
 }
}
