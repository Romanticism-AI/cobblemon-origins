package origins.huntxp;
import java.util.*;
import com.google.gson.*;
import origins.nativeproof.*;
/** Detached cross-language wire fixture. Not a native actor, authenticated
 * session or terminal. Only the real wire encoder is exercised. */
public final class CorrectedProgressionWireTest {
 static UUID u(int n){return new UUID(0,n);}
 public static void main(String[] args)throws Exception{
  var sc=new CorrectedOriginScope(u(90),u(91),SelectedHuntXpCommitWire.ARCHIVE,SelectedHuntXpCommitWire.STAGE,FiftyHuntXpPersistentProfile.SELECTED_PACKSET,FiftyHuntXpPersistentProfile.POLICY,FiftyHuntXpPersistentProfile.GEOMETRY,CorrectedOriginScope.PAIR,CorrectedOriginScope.SOLO);
  if(!sc.exact())throw new AssertionError("actual scope");
  byte[] a=new byte[32],b=new byte[32],c=new byte[32],d=new byte[32];Arrays.fill(a,(byte)1);Arrays.fill(b,(byte)2);Arrays.fill(c,(byte)3);Arrays.fill(d,(byte)4);
  if(!CorrectedProgressionProfileSource.distinct(a,b,c)||CorrectedProgressionProfileSource.distinct(a,a,c)||CorrectedProgressionProfileSource.distinct(a,b,new byte[32]))throw new AssertionError("independent keys");
  long now=1L<<34;var v=new TreeMap<String,Object>();v.put("scope",new TreeMap<>(sc.fields()));v.put("actor",DungeonRewardCommitWire.hex(u(1)));v.put("session",DungeonRewardCommitWire.hex(u(2)));v.put("realm","zapdos");v.put("role",2);v.put("level",3);v.put("xp",4);v.put("points",2);v.put("talents",List.of(0,0,0,0));v.put("milestones",1);v.put("revision",1);v.put("observed",now);v.put("nativeProfileSha","a".repeat(64));v.put("nativeFileSha","b".repeat(64));
  var reward=DungeonRewardCommitWire.signed("ORIGINS-STAGE33-DUNGEON-REWARD-PROFILE-V1",v,b);var xp=DungeonRewardCommitWire.signed(SelectedHuntXpCommitWire.PROFILE,v,c);
  var f=new CorrectedProgressionProfileSource.Frame(u(1),u(2),now,null,new CorrectedProgressionProfileSource.Wire(reward.raw(),reward.mac()),new CorrectedProgressionProfileSource.Wire(xp.raw(),xp.mac()));
  var actual=CorrectedProgressionWire.frame(sc,u(100),f,a);var result=JsonParser.parseString(new String(actual.raw(),java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();
  if(!result.has("freshOrigin")||!result.get("freshOrigin").isJsonNull()||!result.get("observed").getAsString().equals(Long.toString(now)))throw new AssertionError("explicit null/64-bit");
  try{new CorrectedProgressionProfileSource.Frame(u(1),u(2),now,null,f.reward(),null);throw new AssertionError("invalid branch");}catch(IllegalArgumentException expected){}
  if(args.length>0){System.out.println(HexFormat.of().formatHex(actual.raw()));System.out.println(actual.mac());}
  else System.out.println("Progression wire PASS exact selected scope, independent keys, explicit null, 64-bit tick and malformed branch; detached only");
 }
}
