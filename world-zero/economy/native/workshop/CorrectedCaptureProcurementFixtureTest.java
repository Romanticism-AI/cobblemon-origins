package origins.workshop;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.*;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
import origins.nativeproof.CorrectedOriginScope;
/** Detached real SQLite nursery and actual signed procurement READY frame:
 * no fake native actor, installation, operator mount, or stock writer. */
public final class CorrectedCaptureProcurementFixtureTest{
 private static int n;private static void check(boolean v){if(!v)throw new AssertionError("procurement fixture "+(n+1));n++;}
 private static SecretKey key(int n){byte[] b=new byte[32];Arrays.fill(b,(byte)n);return new SecretKeySpec(b,"HmacSHA256");}
 private static String pin(SecretKey k){return FinalPhysicalStageScope.digest(k.getEncoded());}
 private static UUID id(String s){return UUID.fromString(s.substring(0,8)+"-"+s.substring(8,12)+"-"+s.substring(12,16)+"-"+s.substring(16,20)+"-"+s.substring(20));}
 private static JsonObject body(byte[] file){var e=JsonParser.parseString(new String(file,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();return JsonParser.parseString(new String(HexFormat.of().parseHex(e.get("raw").getAsString()),java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();}
 private static void put(Path p,byte[] raw)throws Exception{Files.write(p,raw);Files.setPosixFilePermissions(p,PosixFilePermissions.fromString("rw-------"));}
 public static void main(String[] args)throws Exception{
  byte[] nursery=Files.readAllBytes(Path.of(args[0])),proc=Files.readAllBytes(Path.of(args[1]));var nb=body(nursery);var pb=body(proc);var sc=nb.getAsJsonObject("scope");var scope=new CorrectedOriginScope(id(sc.get("deployment").getAsString()),id(sc.get("world").getAsString()),sc.get("archive").getAsString(),sc.get("stage").getAsString(),sc.get("packset").getAsString(),sc.get("policy").getAsString(),sc.get("geometryBasis").getAsString(),sc.get("pairSelection").getAsString(),sc.get("soloSelection").getAsString());UUID boot=id(nb.get("boot").getAsString());long nt=nb.get("observed").getAsLong(),pt=pb.get("observed").getAsLong();
  check(nb.getAsJsonArray("rows").size()==15&&nb.getAsJsonArray("rows").asList().stream().allMatch(x->"INSTALLED".equals(x.getAsJsonObject().get("state").getAsString())));
  check(pb.getAsJsonArray("rows").asList().stream().anyMatch(x->"READY".equals(x.getAsJsonObject().get("kind").getAsString())&&"artisan_assemble".equals(x.getAsJsonObject().getAsJsonObject("projection").get("action").getAsString())));
  Path root=Files.createTempDirectory("origins-stock-wire-");Files.setPosixFilePermissions(root,PosixFilePermissions.fromString("rwx------"));
  try{
   var dirs=new ArrayList<Path>();for(String name:List.of("nc","ne","pc","pe"))dirs.add(Files.createDirectory(root.resolve(name),PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------"))));
   put(dirs.get(0).resolve("current.nursery"),nursery);put(dirs.get(2).resolve("current.procurement"),proc);
   try(var p=CorrectedCaptureNurserySource.prepareOffThread(true,dirs.get(0),dirs.get(1),new Thread(),scope,boot,nb.get("runtime").getAsString(),key(201),key(202),pin(key(201)),pin(key(202)))){check(p!=null&&p.refresh(nt));check(!p.refresh(nt+21));}
   try(var p=CorrectedCaptureNurserySource.prepareOffThread(true,dirs.get(0),dirs.get(1),new Thread(),scope,boot,nb.get("runtime").getAsString(),key(200),key(202),pin(key(200)),pin(key(202)))){check(p!=null&&!p.refresh(nt));}
   var pins=Map.of("frame",pin(key(205)),"hit",pin(key(101)),"bench",pin(key(204)),"save",pin(key(102)));
   try(var p=CorrectedCaptureProcurementRuntime.prepareOffThread(true,dirs.get(2),dirs.get(3),new Thread(),scope,boot,key(205),key(101),key(204),key(102),pins)){check(p!=null&&p.refresh(pt));check(!p.refresh(pt+21));}
   var wrong=Map.of("frame",pin(key(206)),"hit",pin(key(101)),"bench",pin(key(204)),"save",pin(key(102)));
   try(var p=CorrectedCaptureProcurementRuntime.prepareOffThread(true,dirs.get(2),dirs.get(3),new Thread(),scope,boot,key(206),key(101),key(204),key(102),wrong)){check(p!=null&&!p.refresh(pt));}
   try(var p=CorrectedCaptureProcurementRuntime.prepareOffThread(true,dirs.get(2),dirs.get(3),new Thread(),scope,UUID.randomUUID(),key(205),key(101),key(204),key(102),pins)){check(p!=null&&!p.refresh(pt));}
   if(args.length>=3){var bootRaw=Files.readAllBytes(Path.of(args[2]));long bt=body(bootRaw).get("observed").getAsLong();check(body(bootRaw).getAsJsonArray("rows").isEmpty());var game=Thread.currentThread();
    try(var pool=java.util.concurrent.Executors.newSingleThreadExecutor()){
     try(var n=pool.submit(()->CorrectedCaptureNurserySource.prepareOffThread(true,dirs.get(0),dirs.get(1),game,scope,boot,nb.get("runtime").getAsString(),key(201),key(202),pin(key(201)),pin(key(202)))).get();
         var p=pool.submit(()->CorrectedCaptureProcurementRuntime.prepareOffThread(true,dirs.get(2),dirs.get(3),game,scope,boot,key(205),key(101),key(204),key(102),pins)).get()){
      check(n!=null&&p!=null&&!n.bootstrapReady(nt)&&!p.bootstrapReady(bt));
      check(pool.submit(()->n.refresh(nt)).get()&&n.bootstrapReady(nt));
      check(pool.submit(()->p.refresh(pt)).get()&&!p.bootstrapReady(pt));
      check(!pool.submit(()->n.bootstrapReady(nt)).get());
     }
     put(dirs.get(2).resolve("current.procurement"),bootRaw);
     try(var p=pool.submit(()->CorrectedCaptureProcurementRuntime.prepareOffThread(true,dirs.get(2),dirs.get(3),game,scope,boot,key(205),key(101),key(204),key(102),pins)).get()){
      p.pumpBootstrap(bt);for(int i=0;i<100&&!p.bootstrapReady(bt);i++)Thread.sleep(10);
      check(p.bootstrapReady(bt)&&!p.bootstrapReady(bt+21));
     }
    }
   }
   if(args.length>=4){var expired=Files.readAllBytes(Path.of(args[3]));var b=body(expired);long et=b.get("observed").getAsLong();check(b.getAsJsonArray("rows").asList().stream().anyMatch(x->"EXPIRED".equals(x.getAsJsonObject().get("kind").getAsString())&&x.getAsJsonObject().get("projection").isJsonNull()));
    put(dirs.get(2).resolve("current.procurement"),expired);
    try(var p=CorrectedCaptureProcurementRuntime.prepareOffThread(true,dirs.get(2),dirs.get(3),new Thread(),scope,boot,key(205),key(101),key(204),key(102),pins)){check(p!=null&&p.refresh(et));check(!p.refresh(et+21));}
   }
   if(args.length==5){var rebind=Files.readAllBytes(Path.of(args[4]));var b=body(rebind);long rt=b.get("observed").getAsLong();UUID epoch=id(b.get("boot").getAsString());check(!epoch.equals(boot)&&b.getAsJsonArray("rows").size()==15&&b.getAsJsonArray("rows").asList().stream().allMatch(x->"REBIND".equals(x.getAsJsonObject().get("state").getAsString())&&!x.getAsJsonObject().get("nativeReadbackSha").isJsonNull()));
    check(b.getAsJsonArray("rows").asList().stream().filter(x->x.getAsJsonObject().has("ticketProofSha")).count()==10);
    put(dirs.get(0).resolve("current.nursery"),rebind);
    try(var p=CorrectedCaptureNurserySource.prepareOffThread(true,dirs.get(0),dirs.get(1),new Thread(),scope,epoch,b.get("runtime").getAsString(),key(150),key(151),pin(key(150)),pin(key(151)))){check(p!=null&&p.refresh(rt));check(!p.refresh(rt+21));}
    try(var p=CorrectedCaptureNurserySource.prepareOffThread(true,dirs.get(0),dirs.get(1),new Thread(),scope,boot,b.get("runtime").getAsString(),key(150),key(151),pin(key(150)),pin(key(151)))){check(p!=null&&!p.refresh(rt));}
    var e=JsonParser.parseString(new String(rebind,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();var doc=JsonParser.parseString(new String(HexFormat.of().parseHex(e.get("raw").getAsString()),java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray();var r=doc.get(1).getAsJsonObject().getAsJsonArray("rows").asList().stream().map(JsonElement::getAsJsonObject).filter(x->x.has("ticketProofSha")).findFirst().orElseThrow();r.addProperty("ticketRadius",10);
    byte[] raw=FinalGatherXpWire.canonical(doc);var h=javax.crypto.Mac.getInstance("HmacSHA256");h.init(key(150));byte[] env=FinalGatherXpWire.canonical(new Gson().toJsonTree(Map.of("raw",HexFormat.of().formatHex(raw),"tag",HexFormat.of().formatHex(h.doFinal(raw)))));put(dirs.get(0).resolve("current.nursery"),env);
    try(var p=CorrectedCaptureNurserySource.prepareOffThread(true,dirs.get(0),dirs.get(1),new Thread(),scope,epoch,b.get("runtime").getAsString(),key(150),key(151),pin(key(150)),pin(key(151)))){check(p!=null&&!p.refresh(rt));}

   }
  }finally{try(var walk=Files.walk(root)){for(var p:walk.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(p);}}
  System.out.println("PASS "+n+" exact nursery/install and paid stock SQLite→native decoder detached checks");
 }
}
