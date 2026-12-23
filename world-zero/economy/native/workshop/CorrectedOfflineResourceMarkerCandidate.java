package origins.workshop;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.*;
import net.minecraft.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** OFF candidate-only entity region authoring. Never opens a live world or
 * installs a chunk ticket. Exact existing immutable Woodland terrain archive,
 * 22 independently sealed seats, no generated identities or paid effects. */
public final class CorrectedOfflineResourceMarkerCandidate{
 public static final String DOMAIN="origins/corrected-offline-resource-marker-candidate/1";
 private static void need(boolean v){if(!v)throw new IllegalArgumentException("exact reviewed offline marker candidate");}
 private static String s(JsonObject a,String k){return a.get(k).getAsString();}
 private static long l(JsonObject a,String k){return CorrectedRecurringToolReceipt.l(a,k);}
 private static UUID u(JsonObject a,String k){String s=s(a,k);var id=UUID.fromString(s);need(id.toString().equals(s));return id;}
 private static String sha(Path p)throws Exception{var m=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)m.update(b,0,n);}return HexFormat.of().formatHex(m.digest());}
 private record Entry(CorrectedResourceMarkerHost.Seat seat,byte[] tag){}
 private static class_2487 marker(CorrectedResourceMarkerHost.Seat s){var g=CorrectedResourceMarkerHost.shape(s.kind(),s.site());var e=new class_2487();e.method_10582("id","minecraft:interaction");e.method_25927("UUID",s.marker());e.method_10548("width",g.width());e.method_10548("height",g.height());e.method_10556("response",true);var pos=new class_2499();for(double x:new double[]{g.x(),g.y(),g.z()})pos.add(class_2489.method_23241(x));e.method_10566("Pos",pos);var tags=new class_2499();tags.add(class_2519.method_23256(g.tag()));e.method_10566("Tags",tags);return e;}
 private static String region(int x,int z){return "r."+Math.floorDiv(x,32)+"."+Math.floorDiv(z,32)+".mca";}
 private static void full(ZipFile archive,Path scratch,int cx,int cz)throws Exception{
  String name=region(cx,cz);Path p=scratch.resolve(name);if(!Files.exists(p)){var e=archive.getEntry("region/"+name);need(e!=null&&e.getSize()>=8192&&e.getSize()<=64L*1024*1024);try(var in=archive.getInputStream(e)){Files.copy(in,p);}}
  try(var r=new class_2861(new class_9240("corrected-offline-marker-terrain",class_1937.field_25179,"region"),p,scratch,false)){var c=new class_1923(cx,cz);need(r.method_21879(c));try(var in=r.method_21873(c)){need(in!=null);var n=class_2507.method_10625(in,class_2505.method_53899(16*1024*1024));need(n!=null&&n.method_10550("DataVersion")==3955&&n.method_10550("xPos")==cx&&n.method_10550("zPos")==cz&&"minecraft:full".equals(n.method_10558("Status")));}}
 }
 public static void main(String[] args)throws Exception{
  need(args.length==4);Path terrain=Path.of(args[0]).toAbsolutePath(),input=Path.of(args[1]).toAbsolutePath(),key=Path.of(args[2]).toAbsolutePath(),out=Path.of(args[3]).toAbsolutePath();need(Files.isRegularFile(terrain,LinkOption.NOFOLLOW_LINKS)&&Files.isRegularFile(input,LinkOption.NOFOLLOW_LINKS)&&Files.isRegularFile(key,LinkOption.NOFOLLOW_LINKS)&&Files.getPosixFilePermissions(key).equals(PosixFilePermissions.fromString("rw-------"))&&Files.notExists(out,LinkOption.NOFOLLOW_LINKS));byte[] k=Files.readAllBytes(key);need(k.length==32);
  class_155.method_36208();class_2966.method_12851();
  var a=JsonParser.parseString(Files.readString(input,StandardCharsets.US_ASCII)).getAsJsonArray();need(a.size()==22);
  var entries=new ArrayList<Entry>();var ids=new HashSet<UUID>();var sites=new HashSet<String>();CorrectedNativeOwnerFence.Scope scope=null;
  for(var row:a){var d=row.getAsJsonObject();need(d.keySet().equals(Set.of("seat","tag")));var x=d.getAsJsonObject("seat");var sc=new CorrectedNativeOwnerFence.Scope(u(x,"world"),u(x,"deployment"),s(x,"stage"),s(x,"geometry"),s(x,"packset"),s(x,"runtime"));if(scope==null)scope=sc;need(sc.equals(scope)&&CorrectedCaptureStockReceipt.STAGE.equals(sc.stage()));var seat=new CorrectedResourceMarkerHost.Seat(sc,s(x,"source"),s(x,"kind"),s(x,"site"),u(x,"marker"),u(x,"nonce"),l(x,"generation"),l(x,"issued"),l(x,"expires"));byte[] tag=HexFormat.of().parseHex(s(d,"tag"));need(Arrays.equals(seat.canonical(),CorrectedFrostironCommercialReceipt.canonical(x))&&CorrectedResourceMarkerHost.seal(seat,tag,k)&&ids.add(seat.marker())&&ids.add(seat.nonce())&&sites.add(seat.kind()+":"+seat.site()));entries.add(new Entry(seat,tag));}
  need(scope!=null&&ids.size()==44&&scope.geometry().equals(sha(terrain)));var expected=new HashSet<String>();for(String site:CorrectedStarterHarvestSites.SITES.keySet())expected.add("STARTER:"+site);for(String site:CorrectedFoodHarvestReceipt.SITES.keySet())expected.add("FOOD:"+site);for(String site:CorrectedFrostironNativeObserver.FACES.keySet())expected.add((site.equals("commercial")?"FROSTIRON_COMMERCIAL:":"FROSTIRON_SAMPLE:")+site);need(sites.equals(expected));
  var scratch=Files.createTempDirectory("origins-marker-terrain-");try(var archive=new ZipFile(terrain.toFile())){need(archive.stream().noneMatch(e->e.getName().startsWith("entities/")));for(var e:entries){var g=CorrectedResourceMarkerHost.shape(e.seat.kind(),e.seat.site());full(archive,scratch,g.cx(),g.cz());}}finally{try(var stream=Files.list(scratch)){for(Path f:stream.toList())Files.deleteIfExists(f);}Files.delete(scratch);}
  Files.createDirectory(out,PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));Path entityDir=Files.createDirectory(out.resolve("entities"));
  var byChunk=new TreeMap<String,List<Entry>>();for(var e:entries){var g=CorrectedResourceMarkerHost.shape(e.seat.kind(),e.seat.site());byChunk.computeIfAbsent(g.cx()+":"+g.cz(),z->new ArrayList<>()).add(e);}
  for(var group:byChunk.values()){var g=CorrectedResourceMarkerHost.shape(group.getFirst().seat.kind(),group.getFirst().seat.site());var root=new class_2487();root.method_10569("DataVersion",3955);root.method_10539("Position",new int[]{g.cx(),g.cz()});var list=new class_2499();group.stream().sorted(Comparator.comparing(e->e.seat.kind()+":"+e.seat.site())).forEach(e->list.add(marker(e.seat)));root.method_10566("Entities",list);Path p=entityDir.resolve(region(g.cx(),g.cz()));try(var r=new class_2861(new class_9240("corrected-offline-marker-candidate",class_1937.field_25179,"entities"),p,entityDir,false)){try(var output=r.method_21881(new class_1923(g.cx(),g.cz()))){class_2507.method_10628(root,output);}r.method_26981();}}
  var body=new JsonObject();body.addProperty("schema",DOMAIN);body.addProperty("geometry",scope.geometry());body.addProperty("state","OFF_REVIEW_REQUIRED");var files=new JsonObject();try(var stream=Files.list(entityDir)){for(Path p:stream.sorted().toList())files.addProperty(p.getFileName().toString(),sha(p));}body.add("entityRegions",files);var rows=new JsonArray();for(var e:entries.stream().sorted(Comparator.comparing(q->q.seat.kind()+":"+q.seat.site())).toList()){var g=CorrectedResourceMarkerHost.shape(e.seat.kind(),e.seat.site());String name=region(g.cx(),g.cz());byte[] data=Files.readAllBytes(entityDir.resolve(name));var existing=CorrectedResourceMarkerSave.readImmutable(data,e.seat);need(existing!=null&&existing.equals(marker(e.seat)));var row=new JsonObject();row.add("seat",JsonParser.parseString(new String(e.seat.canonical(),StandardCharsets.US_ASCII)));row.addProperty("tag",HexFormat.of().formatHex(e.tag));row.addProperty("region",name);row.addProperty("entitySha",CorrectedResourceMarkerSave.sha(existing.toString().getBytes(StandardCharsets.UTF_8)));rows.add(row);}body.add("markers",rows);
  Files.write(out.resolve("candidate.json"),CorrectedFrostironCommercialReceipt.canonical(body),StandardOpenOption.CREATE_NEW);System.out.println("OFF reviewed offline candidate: exact 22 native markers, "+byChunk.size()+" chunks; no world or worker mutated");
 }
 private CorrectedOfflineResourceMarkerCandidate(){}
}
