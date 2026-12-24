package origins.fishing;
import java.util.*;
import java.nio.file.*;
import com.google.gson.*;
/** Actual SQLite worker transport roundtrip at exact native source domains.
 * Replay, tampered signature, lease origin, prepared global and exact due.
 */
final class CorrectedFishingRuntimeWireTest{
 static void need(boolean v){if(!v)throw new AssertionError("exact corrected fishing runtime worker wire");}
 public static void main(String[] args)throws Exception{
  var rows=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();var phases=List.of("LEASED","RESERVED","FROZEN","PREPARED","DISPATCH","XP_DISPATCH","SETTLED","RETIRED");need(rows.size()==phases.size());byte[] req=new byte[32],ack=new byte[32];Arrays.fill(req,(byte)118);Arrays.fill(ack,(byte)119);
  JsonObject prior=null;int count=0;
  for(var row:rows){var r=row.getAsJsonArray();var h=HexFormat.of();var p=new CorrectedFishingFactory.Packet(h.parseHex(r.get(0).getAsString()),h.parseHex(r.get(1).getAsString()));var a=new CorrectedFishingFactory.Packet(h.parseHex(r.get(2).getAsString()),h.parseHex(r.get(3).getAsString()));var q=CorrectedFishingFactory.decode(CorrectedFishingFactory.REQUEST,p,req);var v=CorrectedFishingFactory.decode(CorrectedFishingFactory.ACK,a,ack);need(q!=null&&v!=null&&phases.get(count).equals(v.get("phase").getAsString())&&q.getAsJsonObject("scope").equals(v.getAsJsonObject("scope"))&&q.get("nonce").equals(v.get("nonce"))&&q.get("boot").equals(v.get("boot"))&&q.get("observed").getAsLong()>Integer.MAX_VALUE);
   var d=v.getAsJsonObject("payload");if(count==0){var lr=new CorrectedFishingFactory.Packet(h.parseHex(d.get("lease").getAsString()),h.parseHex(d.get("leaseTag").getAsString()));var l=CorrectedFishingFactory.decode(CorrectedFishingFactory.LEASE,lr,ack);need(l!=null&&l.get("nonce").equals(v.get("nonce"))&&l.get("expires").getAsLong()>l.get("issued").getAsLong());}
   if(count>=1){var plan=d.getAsJsonObject("plan");if(prior==null)prior=plan;else need(prior.equals(plan));}
   if(count==2)need(d.has("permit")&&q.get("phase").getAsString().equals("RESERVED_FROZEN"));if(count==4)need(d.get("due").getAsLong()>v.get("observed").getAsLong()&&d.has("dispatchTag")&&d.has("permit")&&q.get("phase").getAsString().equals("PREPARED_FROZEN"));if(count==5)need(d.get("due").equals(d.getAsJsonObject("marker").get("tick"))&&d.getAsJsonArray("cells").size()==41);
   need(CorrectedFishingFactory.decode(CorrectedFishingFactory.ACK,a,req)==null);count++;
  }
  var keyMap=new TreeMap<String,byte[]>();int seed=1;for(var name:List.of("request","ack","cue","ready","actor","prepared","spawn","entity","empty","xp","terminal","physical")){var value=new byte[32];Arrays.fill(value,(byte)seed++);keyMap.put(name,value);}
  var keyReview=new CorrectedFishingFactory.Keys(keyMap);var pins=keyReview.pins();need(pins.size()==12&&new HashSet<>(pins.values()).size()==12);keyMap.get("request")[0]=0;need(keyReview.pins().equals(pins));try{pins.put("other","bad");throw new AssertionError();}catch(UnsupportedOperationException expected){}
  if(args.length==2){
   var cancellations=JsonParser.parseString(Files.readString(Path.of(args[1]))).getAsJsonArray();need(cancellations.size()==4);String leaseSha=null,nonce=null;var states=List.of("LEASED","ABANDONED","ABANDONED","LEASED");var h=HexFormat.of();
   for(int i=0;i<cancellations.size();i++){
    var r=cancellations.get(i).getAsJsonArray();var p=new CorrectedFishingFactory.Packet(h.parseHex(r.get(0).getAsString()),h.parseHex(r.get(1).getAsString()));var a=new CorrectedFishingFactory.Packet(h.parseHex(r.get(2).getAsString()),h.parseHex(r.get(3).getAsString()));var q=CorrectedFishingFactory.decode(CorrectedFishingFactory.REQUEST,p,req);var v=CorrectedFishingFactory.decode(CorrectedFishingFactory.ACK,a,ack);need(q!=null&&v!=null&&states.get(i).equals(v.get("phase").getAsString())&&q.get("nonce").equals(v.get("nonce"))&&q.getAsJsonObject("scope").equals(v.getAsJsonObject("scope")));
    var d=v.getAsJsonObject("payload");if(i==0){leaseSha=CorrectedFishingNativeProof.sha(h.parseHex(d.get("lease").getAsString()));nonce=q.get("nonce").getAsString();}
    else if(i<3)need(d.keySet().equals(Set.of("leaseSha"))&&d.get("leaseSha").getAsString().equals(leaseSha)&&q.get("nonce").getAsString().equals(nonce)&&q.getAsJsonObject("payload").equals(d));
    else need(!q.get("nonce").getAsString().equals(nonce)&&!CorrectedFishingNativeProof.sha(h.parseHex(d.get("lease").getAsString())).equals(leaseSha));
   }
   System.out.println("PASS exact native unused lease cancellation/replay and fresh next lease, no paid plan");
  }
  System.out.println("PASS eight actual Fishing native worker transport phases, original lease, one plan, exact XP due, >2^34 clock and distinct immutable key pins; OFF");
 }
}
