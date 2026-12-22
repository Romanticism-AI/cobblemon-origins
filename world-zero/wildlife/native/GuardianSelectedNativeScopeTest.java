package origins.nativeproof;
import java.nio.file.*;
import java.util.*;
final class GuardianSelectedNativeScopeTest{
 static String id(int n){return String.format("%032x",n);}
 public static void main(String[] args)throws Exception{
    // Stock insertion may precede the real delegate's first active association.
    assert GuardianSelectedNativeScope.stockAssociation(false,true,false,false,100,100);
    assert GuardianSelectedNativeScope.stockAssociation(true,false,false,false,100,100);
    assert !GuardianSelectedNativeScope.stockAssociation(false,false,false,false,100,100);
    assert !GuardianSelectedNativeScope.stockAssociation(true,true,false,false,100,100);
    assert !GuardianSelectedNativeScope.stockAssociation(false,true,true,true,100,101);
    assert !GuardianSelectedNativeScope.stockAssociation(true,false,true,true,100,100);
    assert !GuardianSelectedNativeScope.stockAssociation(true,false,true,false,100,101);
    assert !GuardianSelectedNativeScope.stockAssociation(true,false,true,true,100,99);
    assert GuardianSelectedNativeScope.stockAssociation(true,false,true,true,100,101);
    Path p=Path.of(args[0]);byte[] pair=Files.readAllBytes(p.resolve("stage33-nine-guardian-development-selection.json")),solo=Files.readAllBytes(p.resolve("stage33-six-accessible-solo-development-selection.json"));
    var scope=new TreeMap<String,String>();scope.put("deployment",id(1));scope.put("world",id(2));scope.put("archive","a".repeat(64));scope.put("stage","b".repeat(64));scope.put("packset",GuardianSelectedNativeScope.CORRECTED_PACKSET);scope.put("policy",Stage33NativeEventSpool.POLICY);scope.put("geometryBasis",Stage33NativeEventSpool.ARCHIVE);scope.put("pairSelection",GuardianSelectedNativeScope.PAIR);scope.put("soloSelection",GuardianSelectedNativeScope.SOLO);
    assert SelectedFactionHealthLease.CORRECTED_PACKSET.equals(GuardianSelectedNativeScope.CORRECTED_PACKSET)&&SelectedFactionHealthLease.PAIR.equals(GuardianSelectedNativeScope.PAIR)&&SelectedFactionHealthLease.SOLO.equals(GuardianSelectedNativeScope.SOLO)&&SelectedFactionHealthLease.POLICY.equals(Stage33NativeEventSpool.POLICY)&&SelectedFactionHealthLease.GEOMETRY_BASIS.equals(Stage33NativeEventSpool.ARCHIVE);
    byte[] key=new byte[32];Arrays.fill(key,(byte)19);int n=0;
    for(var site:List.of("moraine","reedglass","cinderline","iceglass","fulgar","blackglass","whiteout","thunderhead","ashencrown"))for(var mode:GuardianSelectedNativeScope.Mode.values()){
      var v=new TreeMap<String,Object>();v.put("scope",scope);v.put("run",id(3));v.put("site",site);v.put("mode",mode.name());v.put("nonce",id(4));v.put("seats",mode==GuardianSelectedNativeScope.Mode.pair?List.of(List.of(id(5),id(6),id(7)),List.of(id(8),id(9),id(10))):List.of(List.of(id(5),id(6),id(7))));v.put("issued",100);v.put("expires",200);
      var raw=Stage33PairGuardianEventExporter.canonical(List.of(GuardianSelectedNativeScope.DOMAIN,v));var tag=GuardianMultiReviewReceipt.mac(key,raw);
      var permit=GuardianSelectedNativeScope.verify(scope,raw,tag,key,101);
      boolean expected=mode==GuardianSelectedNativeScope.Mode.pair||!Set.of("whiteout","thunderhead","ashencrown").contains(site);
      assert (permit!=null)==expected;if(!expected)continue;
      String geo=mode==GuardianSelectedNativeScope.Mode.solo?site.equals("reedglass")?"reedglass-canonical-solo-31db-stage33.json":"level36-stock-solo-fallback-31db-stage33.json":site.equals("reedglass")?"reedglass-optional-pair-31db-stage33.json":"guardian_multi_arenas-full-v3-physical-commercial-stage33.json";
      String lower=switch(site){case "reedglass"->"reedglass-stage33-reed-current-profile-review.json";case "moraine"->"moraine-stage33-rime-watch-profile-review.json";case "cinderline"->"cinderline-stage33-warm-ash-profile-review.json";default->null;};
      byte[] lowerRaw=lower==null?null:Files.readAllBytes(p.resolve(lower));byte[] g=Files.readAllBytes(p.resolve(geo));
      var selected=GuardianSelectedNativeScope.select(permit,pair,solo,lowerRaw,g);
      assert selected!=null&&selected.profiles().size()==permit.seats().size()&&selected.profiles().getFirst().alpha()&&!selected.witnesses().isEmpty();
      assert GuardianSelectedNativeScope.select(permit,pair,solo,lowerRaw,new byte[]{1})==null;
      var old=new TreeMap<>(scope);old.put("packset",Stage33NativeEventSpool.PACKSET);assert GuardianSelectedNativeScope.verify(old,raw,tag,key,101)==null;
      assert GuardianSelectedNativeScope.verify(scope,raw,tag,key,200)==null;n+=4;
    }
    System.out.println("Selected 15 native solo/pair profile scopes, "+n+" exact permit and witness checks; historical packset denied; 9 stock first-tick association cases; spawn OFF");
 }
}
