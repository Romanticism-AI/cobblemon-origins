package origins.nativeproof;

import com.google.gson.*;
import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3468;
import net.minecraft.class_7923;
import net.minecraft.class_8609;

/** Independent original seat return exporter, OFF. Native game thread
 * only observes; a separate worker publishes the immutable signed pair
 * of files. No host implementation, authority keys, or registration. */
final class Stage33ReturnEventExporter implements AutoCloseable {
    static final String FORMAT="ORIGINS-STAGE33-RETURN-EXPORT-APPROVAL-1";
    static final String EVIDENCE="ORIGINS-STAGE33-NATIVE-RETURN-EVIDENCE-V1";
    static final String HEADER="ORIGINS-STAGE33-RETURN-EVIDENCE-SPOOL-1";
    record Seat(UUID actor,UUID session,UUID lead){List<String> wire(){return List.of(hex(actor),hex(session),hex(lead));}}
    record Permit(Map<String,String> scope,String run,Stage33ReturnPathWitness.Route route,String geometryProofSha,
                  String qualificationEvent,long qualified,int role,List<Seat> roster,long issued,long expires,String approvalSha){
        Permit {scope=Map.copyOf(scope);roster=List.copyOf(roster);}
        Seat actor(){return roster.get(role-1);}
    }
    interface WorldAuthority {
        /** External reviewed installed-world/terminal/scheduler authority must
         * match frozen original seat references, independent original terminal
         * and signed geometry proof. Other already-returned seat need not be
         * online. No actual provider is configured or inferred from UUIDs. */
        boolean current(Permit permit,class_3218 world,class_3222 player,Stage33ReturnPathWitness.Session original);
    }
    private record Pending(byte[] evidence,byte[] raw,String event) {}
    private final Permit permit;private final class_3218 world;private final class_3222 player;
    private final WorldAuthority authority;private final Stage33ReturnPathWitness.Session original;
    private final Field connection;private final Thread nativeThread;private final Stage33ReturnPathWitness observer;
    private final Stage33NativeEventSpool spool;private final Path spoolPath;private final byte[] key;
    private Pending pending;private boolean closed,published;
    private Stage33ReturnEventExporter(Permit p,class_3218 w,class_3222 player,WorldAuthority a,
            Stage33ReturnPathWitness.Session original,Field connection,Stage33NativeEventSpool spool,Path spoolPath,byte[] key){
        permit=p;world=w;this.player=player;authority=a;this.original=original;this.connection=connection;this.spool=spool;this.spoolPath=spoolPath;this.key=key.clone();
        observer=new Stage33ReturnPathWitness(p.route(),original,p.qualified(),p.expires());nativeThread=Thread.currentThread();
    }
    private static UUID uuid(String s){return Stage33SoloGuardianEventExporter.uuid(s);}
    private static String hex(UUID id){return Stage33SoloGuardianEventExporter.hex(id);}
    private static String sha(byte[] raw){return Stage33SoloGuardianEventExporter.sha(raw);}
    private static boolean hash(String s){return s!=null&&s.matches("[a-f0-9]{64}")&&!s.equals("0".repeat(64));}
    private static boolean time(String s){return s!=null&&s.matches("0|[1-9][0-9]{0,18}");}
    static Permit verify(byte[] key,byte[] raw,String mac,Map<String,String> scope,long now){
        try{
            if(!Stage33NativeEventSpool.exactScope(scope)||key==null||key.length<32||raw==null||raw.length>4096||mac==null||!mac.matches("[a-f0-9]{64}")||
                !MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            for(byte b:raw)if(b<0)return null;
            var v=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            if(v.length!=18||!v[0].equals(FORMAT)||!v[1].equals(scope.get("deployment"))||!v[2].equals(scope.get("world"))||
                !v[3].equals(scope.get("archive"))||!v[4].equals(scope.get("stage"))||!v[5].equals(scope.get("packset"))||
                !v[6].equals(scope.get("policy"))||!v[9].equals(Stage33ReturnPathWitness.CATALOG)||!Stage33ReturnPathWitness.GEOMETRY_PROOF.equals(v[10])||
                !time(v[12])||!v[13].matches("[12]")||!time(v[15])||!time(v[16])||!v[17].equals("explicit-native-original-seat-return-no-reward"))return null;
            var route=Stage33ReturnPathWitness.ROUTES.get(v[8]);if(route==null)return null;
            var ids=new HashSet<UUID>();for(int i:new int[]{1,2,7,11})if(!ids.add(uuid(v[i])))return null;
            long qualified=Long.parseLong(v[12]),issued=Long.parseLong(v[15]),expires=Long.parseLong(v[16]);int role=Integer.parseInt(v[13]);
            if(qualified>issued||issued>now||expires<=now||expires-qualified>12000)return null;
            var roster=new ArrayList<Seat>();
            for(var s:v[14].split(";",-1)){
                var a=s.split(",",-1);if(a.length!=3)return null;
                var seat=new Seat(uuid(a[0]),uuid(a[1]),uuid(a[2]));
                if(!ids.add(seat.actor())||!ids.add(seat.session())||!ids.add(seat.lead()))return null;
                roster.add(seat);
            }
            if(roster.isEmpty()||roster.size()>2||role>roster.size()||route.qualification().equals("egg")&&roster.size()!=2)return null;
            return new Permit(scope,v[7],route,v[10],v[11],qualified,role,roster,issued,expires,sha(raw));
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    private static boolean integer(JsonElement v,int expected){return v!=null&&v.toString().equals(Integer.toString(expected));}
    private static boolean string(JsonObject o,String key,String value){var v=o.get(key);return v!=null&&v.isJsonPrimitive()&&v.getAsJsonPrimitive().isString()&&value.equals(v.getAsString());}
    private static boolean bool(JsonObject o,String key,boolean value){var v=o.get(key);return v!=null&&v.toString().equals(Boolean.toString(value));}
    private static JsonElement sorted(JsonElement raw){
        if(raw.isJsonObject()){
            var out=new JsonObject();new TreeMap<>(raw.getAsJsonObject().asMap()).forEach((k,v)->out.add(k,sorted(v)));return out;
        }
        if(raw.isJsonArray()){var out=new JsonArray();for(var v:raw.getAsJsonArray())out.add(sorted(v));return out;}
        return raw;
    }
    /** Checks an independently produced source review without pretending
     * to reconstruct the Anvil archive itself on the native thread. */
    static boolean geometryMatches(byte[] raw,String pin){
        return Stage33ReturnPathWitness.GEOMETRY_PROOF.equals(pin)&&geometryShapeMatches(raw,pin);
    }
    static boolean geometryShapeMatches(byte[] raw,String pin){
        try{
            if(raw==null||raw.length>24576||!hash(pin)||!pin.equals(sha(raw))||!Stage33ReturnPathWitness.CATALOG.equals(sha(Stage33ReturnPathWitness.catalogBytes())))return false;
            for(byte b:raw)if(b<0)return false;
            String source=new String(raw,StandardCharsets.US_ASCII);
            var d=JsonParser.parseString(source).getAsJsonObject();
            if(!source.equals(new GsonBuilder().disableHtmlEscaping().create().toJson(sorted(d))+"\n"))return false;
            if(!d.keySet().equals(Set.of("schema","stageArchiveSha256","mapGeometrySha256","stagePacksetSha256","padCatalogSha256","comparisonSha256","rows","approval","activation","nativeInstalled"))||
                !string(d,"schema","origins/stage33-nine-return-geometry-review/1")||!string(d,"stageArchiveSha256",Stage33NativeEventSpool.STAGE)||
                !string(d,"mapGeometrySha256",Stage33NativeEventSpool.ARCHIVE)||!string(d,"stagePacksetSha256",Stage33NativeEventSpool.PACKSET)||
                !string(d,"padCatalogSha256",Stage33ReturnPathWitness.CATALOG)||!string(d,"comparisonSha256",Stage33ReturnPathWitness.COMPARISON)||
                !bool(d,"approval",false)||!bool(d,"activation",false)||!bool(d,"nativeInstalled",false))return false;
            var seen=new HashSet<String>();
            for(var entry:d.getAsJsonArray("rows")){
                var row=entry.getAsJsonObject();var name=row.get("site").getAsString();var route=Stage33ReturnPathWitness.ROUTES.get(name);
                if(route==null||!seen.add(name)||!row.keySet().equals(Set.of("site","qualification","region","regionSha256","witnessedPads","checkedNativeCells","reciprocalDryEdges","routeSha256","independentPrimaryCut"))||
                    !string(row,"qualification",route.qualification())||!string(row,"region",route.region())||!string(row,"regionSha256",route.regionSha())||
                    !hash(row.get("routeSha256").getAsString())||!integer(row.get("reciprocalDryEdges"),route.edges())||
                    !integer(row.get("checkedNativeCells"),3*route.pads().size())||!bool(row,"independentPrimaryCut",route.qualification().equals("egg")))return false;
                var pads=row.getAsJsonArray("witnessedPads");if(pads.size()!=route.pads().size())return false;
                for(int i=0;i<pads.size();i++){
                    var a=pads.get(i).getAsJsonArray();var p=route.pads().get(i);
                    if(a.size()!=4||!integer(a.get(0),p.x())||!integer(a.get(1),p.y())||!integer(a.get(2),p.z())||
                        !a.get(3).isJsonPrimitive()||!a.get(3).getAsJsonPrimitive().isString()||!p.support().equals(a.get(3).getAsString()))return false;
                }
            }
            return seen.equals(Stage33ReturnPathWitness.ROUTES.keySet());
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    private static boolean context(class_3218 w){
        if(w==null)return false;var s=w.method_8503();
        return s.method_18854()&&s.method_3860()&&s.method_3828()&&s.method_30002()==w&&class_1937.field_25179.equals(w.method_27983());
    }
    private static Stage33ReturnPathWitness.Session session(class_3218 w,class_3222 p,Field f)throws IllegalAccessException{
        if(!context(w)||p==null||p.method_37908()!=w||!p.method_5805()||p.method_7325()||p.method_7337()||p.method_5765()||p.method_6128()||p.method_31549().field_7479||
            p.field_13974.method_14257().method_8379()!=2||p.field_13987==null||p.field_13987.method_32311()!=p||
            w.method_8503().method_3760().method_14602(p.method_5667())!=p)return null;
        var conn=(class_2535)f.get(p.field_13987);if(conn==null||!conn.method_10758()||conn.method_10756())return null;
        int deaths=p.method_14248().method_15024(class_3468.field_15419,class_3468.field_15421);
        return deaths>=0?new Stage33ReturnPathWitness.Session(p,p.field_13987,conn,w,deaths):null;
    }
    static Optional<Stage33ReturnEventExporter> openReviewed(boolean explicit,class_3218 world,class_3222 player,
        Stage33ReturnPathWitness.Session original,WorldAuthority authority,Path spoolPath,Map<String,String> scope,
        byte[] permitKey,byte[] raw,String mac,String permitPin,byte[] eventKey,String eventPin,String deploymentPin,
        byte[] independentlyVerifiedGeometry){
        if(!explicit||world==null||player==null||original==null||authority==null||permitKey==null||eventKey==null||!hash(permitPin)||!hash(eventPin)||!hash(deploymentPin)||
            new HashSet<>(List.of(permitPin,eventPin,deploymentPin)).size()!=3||!permitPin.equals(sha(permitKey))||!eventPin.equals(sha(eventKey)))return Optional.empty();
        try{
            if(!context(world))return Optional.empty();
            var p=verify(permitKey,raw,mac,scope,world.method_8510());if(p==null||!geometryMatches(independentlyVerifiedGeometry,p.geometryProofSha())||!p.actor().actor().equals(player.method_5667()))return Optional.empty();
            var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible()||!original.same(session(world,player,f))||!authority.current(p,world,player,original))return Optional.empty();
            var spool=Stage33NativeEventSpool.openReviewed(true,spoolPath,scope,"return",eventKey,eventPin,deploymentPin).orElse(null);
            return spool==null?Optional.empty():Optional.of(new Stage33ReturnEventExporter(p,world,player,authority,original,f,spool,spoolPath,eventKey));
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    private String at(int x,int y,int z){
        var chunk=world.method_14178().method_21730(x>>4,z>>4);if(chunk==null)return null;
        var state=chunk.method_8320(new class_2338(x,y,z));
        if(!state.method_26227().method_15771())return null;
        return class_7923.field_41175.method_10221(state.method_26204()).toString();
    }
    private boolean exactPad(Stage33ReturnPathWitness.Pad p){
        return ("minecraft:"+p.support()).equals(at(p.x(),p.y()-1,p.z()))&&"minecraft:air".equals(at(p.x(),p.y(),p.z()))&&"minecraft:air".equals(at(p.x(),p.y()+1,p.z()));
    }
    private boolean dry(Stage33ReturnPathWitness.Position p,boolean grounded){
        if(!p.finite()||p.x()<Integer.MIN_VALUE||p.x()>Integer.MAX_VALUE||p.z()<Integer.MIN_VALUE||p.z()>Integer.MAX_VALUE||p.y()<-64||p.y()>320)return false;
        int x=(int)Math.floor(p.x()),y=(int)(grounded&&Math.abs(p.y()-Math.rint(p.y()))<=.075?Math.rint(p.y()):Math.floor(p.y())),z=(int)Math.floor(p.z());
        String feet=at(x,y,z),head=at(x,y+1,z),floor=grounded?at(x,y-1,z):"jump";
        return "minecraft:air".equals(feet)&&"minecraft:air".equals(head)&&floor!=null&&!floor.equals("minecraft:air");
    }
    static byte[] canonical(Object v){return Stage33PairGuardianEventExporter.canonical(v);}
    static String eventId(Permit p){return hex(UUID.nameUUIDFromBytes(("ORIGINS-STAGE33-NATIVE-RETURN-V1\n"+p.run()+"\n"+hex(p.actor().actor())+"\n"+hex(p.actor().session())+"\n"+p.qualificationEvent()).getBytes(StandardCharsets.US_ASCII)));}
    static byte[] evidence(Permit p,List<Long> marks,long samples,String traceSha){
        return canonical(List.of(EVIDENCE,new TreeMap<>(p.scope()),p.run(),p.route().site(),Stage33ReturnPathWitness.CATALOG,p.geometryProofSha(),
            p.approvalSha(),p.route().qualification(),p.qualificationEvent(),p.qualified(),p.roster().stream().map(Seat::wire).toList(),p.role(),marks,samples,traceSha));
    }
    static byte[] encode(Permit p,long tick,String proofSha){
        var event=new TreeMap<String,Object>();event.put("scope",new TreeMap<>(p.scope()));event.put("kind","return");event.put("run",p.run());event.put("event",eventId(p));
        event.put("actor",hex(p.actor().actor()));event.put("session",hex(p.actor().session()));event.put("observed",tick);event.put("nativeProofSha",proofSha);
        event.put("payload",Map.of("participant",hex(p.actor().actor())));return canonical(List.of(Stage33NativeEventSpool.DOMAIN,event));
    }
    static byte[] envelope(byte[] raw,byte[] key)throws IOException{
        if(raw==null||raw.length<1||raw.length>4096)throw new IOException("bounded native return evidence required");
        byte[] h=(HEADER+"\n"+raw.length+"\n"+GuardianMultiReviewReceipt.mac(key,raw)+"\n").getBytes(StandardCharsets.US_ASCII);
        byte[] out=Arrays.copyOf(h,h.length+raw.length);System.arraycopy(raw,0,out,h.length,raw.length);return out;
    }
    /** Called on native server thread once per tick; all reads refer to the
     * same original actor, connection, world, death statistic and saved tick. */
    synchronized void endWorldTick(class_3218 event){
        if(closed||pending!=null||event!=world||Thread.currentThread()!=nativeThread||!context(world))return;
        try{
            long tick=world.method_8510();
            var s=session(world,player,connection);
            if(tick<permit.issued()||tick>=permit.expires()||!original.same(s)||!authority.current(permit,world,player,original)){observer.absent();return;}
            var pos=new Stage33ReturnPathWitness.Position(player.method_23317(),player.method_23318(),player.method_23321());
            boolean grounded=player.method_24828(),dry=dry(pos,grounded);
            Stage33ReturnPathWitness.Pad pad=null;
            if(grounded&&dry)for(var a:permit.route().pads())if(pos.on(a)&&exactPad(a)){pad=a;break;}
            if(world.method_8510()!=tick||!original.same(session(world,player,connection))||
                !pos.equals(new Stage33ReturnPathWitness.Position(player.method_23317(),player.method_23318(),player.method_23321()))||
                grounded!=player.method_24828()||!authority.current(permit,world,player,original)){observer.absent();return;}
            var result=observer.observe(new Stage33ReturnPathWitness.Tick(tick,s,pos,true,dry,grounded,pad)).orElse(null);
            if(result!=null){var evidence=evidence(permit,result.marks(),result.samples(),result.traceSha());pending=new Pending(evidence,encode(permit,tick,sha(evidence)),eventId(permit));}
        }catch(IllegalAccessException|RuntimeException|LinkageError denied){observer.absent();}
    }
    /** Off-thread private worker; retries exact bytes only. Never reads
     * native state or creates a second observation on failure. */
    synchronized boolean publishPending(){
        if(closed||published||pending==null||Thread.currentThread()==nativeThread)return false;
        try{
            GuardianMultiReviewSpool.publishNativeStage33ReturnEvidence(spoolPath,pending.event(),envelope(pending.evidence(),key));
            spool.publish(pending.raw(),GuardianMultiReviewReceipt.mac(key,pending.raw()));
            published=true;return true;
        }catch(IOException|RuntimeException|LinkageError denied){return false;}
    }
    @Override public synchronized void close(){if(closed)return;closed=true;pending=null;observer.absent();spool.close();Arrays.fill(key,(byte)0);}
}
