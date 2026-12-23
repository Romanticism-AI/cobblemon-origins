package origins.lockbank;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.*;
import net.minecraft.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Separate OFF Lockbank entity companion, no merge, no active world, no pick. */
public final class CorrectedLockbankOfflineMarkerCandidate{
 static final String DOMAIN="origins/corrected-lockbank-offline-marker-candidate/1";
 static void need(boolean v){if(!v)throw new IllegalArgumentException("exact separate reviewed Lockbank offline candidate");}
 static String s(JsonObject a,String k){return a.get(k).getAsString();}
 static long l(JsonObject a,String k){return a.get(k).getAsLong();}
 static UUID u(JsonObject a,String k){String s=s(a,k);UUID id=UUID.fromString(s);need(s.equals(id.toString()));return id;}
 static String sha(Path p)throws Exception{var m=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)m.update(b,0,n);}return HexFormat.of().formatHex(m.digest());}
 public static void main(String[] args)throws Exception{
  need(args.length==4);Path terrain=Path.of(args[0]).toAbsolutePath(),input=Path.of(args[1]).toAbsolutePath(),key=Path.of(args[2]).toAbsolutePath(),out=Path.of(args[3]).toAbsolutePath();need(Files.isRegularFile(terrain,LinkOption.NOFOLLOW_LINKS)&&Files.isRegularFile(input,LinkOption.NOFOLLOW_LINKS)&&Files.isRegularFile(key,LinkOption.NOFOLLOW_LINKS)&&Files.getPosixFilePermissions(key).equals(PosixFilePermissions.fromString("rw-------"))&&Files.notExists(out,LinkOption.NOFOLLOW_LINKS));
  class_155.method_36208();class_2966.method_12851();var env=JsonParser.parseString(Files.readString(input,StandardCharsets.US_ASCII)).getAsJsonObject();need(env.keySet().equals(Set.of("seat","tag")));var x=env.getAsJsonObject("seat");var sc=new CorrectedNativeOwnerFence.Scope(u(x,"world"),u(x,"deployment"),s(x,"stage"),s(x,"geometry"),s(x,"packset"),s(x,"runtime"));var seat=new CorrectedLockbankMarkerHost.Seat(sc,s(x,"source"),u(x,"marker"),u(x,"nonce"),l(x,"generation"),l(x,"issued"),l(x,"expires"));var tag=HexFormat.of().parseHex(s(env,"tag"));need(sc.stage().equals("cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65")&&sc.geometry().equals(sha(terrain))&&x.equals(JsonParser.parseString(new String(seat.canonical(),StandardCharsets.US_ASCII)))&&CorrectedLockbankMarkerHost.seal(seat,tag,Files.readAllBytes(key)));
  Path scratch=Files.createTempDirectory("origins-lockbank-off-terrain-");Path region=scratch.resolve("r.2.0.mca");try(var z=new ZipFile(terrain.toFile())){need(z.stream().noneMatch(e->e.getName().startsWith("entities/")));var e=z.getEntry("region/r.2.0.mca");need(e!=null&&e.getSize()>=8192&&e.getSize()<=64L*1024*1024);try(var in=z.getInputStream(e)){Files.copy(in,region);}try(var r=new class_2861(new class_9240("lockbank-off-terrain",class_1937.field_25179,"region"),region,scratch,false)){var p=new class_1923(87,19);need(r.method_21879(p));try(var in=r.method_21873(p)){var root=class_2507.method_10625(in,class_2505.method_53899(16*1024*1024));need(root!=null&&root.method_10550("DataVersion")==3955&&root.method_10550("xPos")==87&&root.method_10550("zPos")==19&&"minecraft:full".equals(root.method_10558("Status")));}}}finally{Files.deleteIfExists(region);Files.delete(scratch);}
  Files.createDirectory(out,PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));Path dir=Files.createDirectory(out.resolve("entities"));var root=new class_2487();root.method_10569("DataVersion",3955);root.method_10539("Position",new int[]{87,19});var e=new class_2487();e.method_10582("id","minecraft:interaction");e.method_25927("UUID",seat.marker());e.method_10548("width",.65f);e.method_10548("height",1.2f);e.method_10556("response",true);var pos=new class_2499();for(double v:new double[]{1398.13,67,318.5})pos.add(class_2489.method_23241(v));e.method_10566("Pos",pos);var tags=new class_2499();tags.add(class_2519.method_23256(CorrectedLockbankMarkerHost.TAG));e.method_10566("Tags",tags);var list=new class_2499();list.add(e);root.method_10566("Entities",list);Path f=dir.resolve("r.2.0.mca");try(var r=new class_2861(new class_9240("lockbank-off-entity",class_1937.field_25179,"entities"),f,dir,false)){try(var stream=r.method_21881(new class_1923(87,19))){class_2507.method_10628(root,stream);}r.method_26981();}
  byte[] bytes=Files.readAllBytes(f);var actual=CorrectedLockbankMarkerSave.readImmutable(bytes,seat.marker());need(e.equals(actual));var result=new TreeMap<String,Object>();result.put("schema",DOMAIN);result.put("geometry",sc.geometry());result.put("state","OFF_REVIEW_REQUIRED");result.put("seat",x);result.put("tag",s(env,"tag"));result.put("region","r.2.0.mca");result.put("regionSha",CorrectedLockbankMarkerSave.sha(bytes));result.put("entitySha",CorrectedLockbankMarkerSave.sha(actual.toString().getBytes(StandardCharsets.UTF_8)));Files.writeString(out.resolve("candidate.json"),new Gson().toJson(result),StandardCharsets.US_ASCII,StandardOpenOption.CREATE_NEW);System.out.println("PASS separate OFF exact existing FULL Lockbank marker native RegionFile, one authored chunk");
 }
 private CorrectedLockbankOfflineMarkerCandidate(){}
}
