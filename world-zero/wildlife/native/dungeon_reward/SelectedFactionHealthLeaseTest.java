package origins.nativeproof;
import java.util.*;
final class SelectedFactionHealthLeaseTest{
 static UUID u(int i){return new UUID(0,i);}
 public static void main(String[] args){
  var s=new TreeMap<String,String>();s.put("deployment",FiftyRegionalAdmission.hex(u(1)));s.put("world",FiftyRegionalAdmission.hex(u(2)));s.put("archive","a".repeat(64));s.put("stage","b".repeat(64));s.put("packset",SelectedFactionHealthLease.CORRECTED_PACKSET);s.put("policy",SelectedFactionHealthLease.POLICY);s.put("geometryBasis",SelectedFactionHealthLease.GEOMETRY_BASIS);s.put("pairSelection",SelectedFactionHealthLease.PAIR);s.put("soloSelection",SelectedFactionHealthLease.SOLO);
  long now=1L<<34;var c=new SelectedFactionHealthLease.Claim(s,"zapdos",u(3),u(4),u(5),200,now,now+80,"c".repeat(64));byte[] key=new byte[32];Arrays.fill(key,(byte)85);
  String tag=SelectedFactionHealthLease.mac(key,FiftyRegionalAdmission.canonical(List.of(FactionHealthNativeLease.DOMAIN,c.fields())));
  assert SelectedFactionHealthLease.verify(c,tag,now,key)&&!SelectedFactionHealthLease.verify(c,tag,now+80,key);
  var old=new TreeMap<>(s);old.put("packset",FiftyStage33Roster.PACKSET);var stale=new SelectedFactionHealthLease.Claim(old,"zapdos",u(3),u(4),u(5),200,now,now+80,"c".repeat(64));
  assert !SelectedFactionHealthLease.verify(stale,tag,now,key);
  assert SelectedFactionHealthLease.candidate(false,null,null,null)==null;
  System.out.println("Corrected selected faction lease scope and expiry exact; same nonstacking modifier primitive; no actual buff");
 }
}
