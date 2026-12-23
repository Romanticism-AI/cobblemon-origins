package origins.nativeproof;
import java.nio.file.*;
import java.util.*;
/** Detached exact signed selected geometry. Does not authenticate players,
 * activate a native dungeon, or turn the geometry into room authority. */
public final class CorrectedPartyDungeonRoomGeometryTest{
 private static String id(int n){return String.format(Locale.ROOT,"%032x",n);}
 private static void need(boolean v,String m){if(!v)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  Path p=Path.of(args[0]);var pair=Files.readAllBytes(p.resolve("stage33-nine-guardian-development-selection.json"));var solo=Files.readAllBytes(p.resolve("stage33-six-accessible-solo-development-selection.json"));
  var sc=new TreeMap<String,String>();sc.put("deployment",id(1));sc.put("world",id(2));sc.put("archive",Woodland43NativeRoster.PINS.get("geometry"));sc.put("stage",Woodland43NativeRoster.REVIEW_STAGE);sc.put("packset",GuardianSelectedNativeScope.CORRECTED_PACKSET);sc.put("policy",Stage33NativeEventSpool.POLICY);sc.put("geometryBasis",Stage33NativeEventSpool.ARCHIVE);sc.put("pairSelection",GuardianSelectedNativeScope.PAIR);sc.put("soloSelection",GuardianSelectedNativeScope.SOLO);
  var ids=Collections.newSetFromMap(new IdentityHashMap<Object,Boolean>());int count=0,excludedReturn=0;
  for(var site:List.of("moraine","reedglass","cinderline","iceglass","fulgar","blackglass","whiteout","thunderhead","ashencrown"))for(var mode:GuardianSelectedNativeScope.Mode.values()){
   int seats=mode==GuardianSelectedNativeScope.Mode.pair?2:1;if(!GuardianSelectedNativeScope.site(site,mode,seats))continue;
   var nativeSeats=new ArrayList<GuardianSelectedNativeScope.Seat>();for(int i=0;i<seats;i++)nativeSeats.add(new GuardianSelectedNativeScope.Seat(new UUID(0,5+3L*i),new UUID(0,6+3L*i),new UUID(0,7+3L*i)));
   var permit=new GuardianSelectedNativeScope.Permit(sc,id(3),site,mode,new UUID(0,4),nativeSeats,100,200,"a".repeat(64));
   String geo=mode==GuardianSelectedNativeScope.Mode.solo?site.equals("reedglass")?"reedglass-canonical-solo-31db-stage33.json":"level36-stock-solo-fallback-31db-stage33.json":site.equals("reedglass")?"reedglass-optional-pair-31db-stage33.json":"guardian_multi_arenas-full-v3-physical-commercial-stage33.json";
   String lower=switch(site){case "reedglass"->"reedglass-stage33-reed-current-profile-review.json";case "moraine"->"moraine-stage33-rime-watch-profile-review.json";case "cinderline"->"cinderline-stage33-warm-ash-profile-review.json";default->null;};
   var selected=GuardianSelectedNativeScope.select(permit,pair,solo,lower==null?null:Files.readAllBytes(p.resolve(lower)),Files.readAllBytes(p.resolve(geo)));
   need(selected!=null,"exact selected proof "+site);var g=CorrectedPartyDungeonCompositionUnit.RoomGeometry.create(selected);need(g!=null,"signed room geometry "+site+"/"+mode);
   need(g.stockBattleOnly()&&g.geometrySha().equals(selected.geometryManifest())&&g.collider()==g&&ids.add(g.identity())&&g.identity()==g.identity(),"opaque distinct room identity");
   need(selected.roomAnchors().stream().allMatch(a->g.contains(a.x()+.5,a.y(),a.z()+.5)),"signed anchors inside exact local bounds");
   var again=CorrectedPartyDungeonCompositionUnit.RoomGeometry.create(selected);need(again!=null&&again.identity()!=g.identity(),"fresh independent identity on separate native room object");
   var route=Stage33ReturnPathWitness.ROUTES.get(site);var last=route.pads().getLast();if(!g.contains(last.x()+.5,last.y(),last.z()+.5))excludedReturn++;
   var tainted=new HashMap<>(selected.witnesses());var anchor=selected.roomAnchors().getFirst();tainted.remove(anchor);var wrong=new GuardianSelectedNativeScope.Selected(site,mode,selected.profiles(),tainted,selected.geometryManifest(),selected.selectionManifest(),selected.roomAnchors());
   need(CorrectedPartyDungeonCompositionUnit.RoomGeometry.create(wrong)==null,"changed signed local anchor accepted");count++;
  }
  need(count==15&&excludedReturn>=13,"local arena geometry accidentally includes long return route "+excludedReturn);
  System.out.println("PASS "+count+" exact selected arena envelopes, opaque room identities and changed anchor refusal; "+excludedReturn+" separate return endpoints excluded; no native activation or authenticated membership claim");
 }
}
