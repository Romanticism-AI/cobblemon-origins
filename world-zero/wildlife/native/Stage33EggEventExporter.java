package origins.nativeproof;

import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.*;
import net.minecraft.class_1268;
import net.minecraft.class_1657;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3965;
import net.minecraft.class_7923;
import net.minecraft.class_8609;

/** Unregistered three-capstone architectural contact candidate. Native
 * callback never changes state or cancels a block interaction. The exact
 * frozen original pair and independent guardian receipt are mandatory.
 * No actual egg, guardian activation, faction ownership or reward. */
final class Stage33EggEventExporter implements AutoCloseable {
    static final String FORMAT="ORIGINS-STAGE33-EGG-EXPORT-APPROVAL-1";
    static final String EVIDENCE="ORIGINS-STAGE33-NATIVE-EGG-CONTACTS-V1";
    static final String HEADER="ORIGINS-STAGE33-EGG-EVIDENCE-SPOOL-1";
    record Permit(Map<String,String> scope,String run,Stage33EggContactWitness.Site site,String guardianEvent,long guardianTick,
                  List<Stage33ReturnEventExporter.Seat> roster,long issued,long expires,String approvalSha){
        Permit {scope=Map.copyOf(scope);roster=List.copyOf(roster);}
    }
    interface WorldAuthority{
        /** External reviewed original guardian terminal, installed native
         * Stage33 and original authenticated pair, no client assertion. */
        boolean current(Permit permit,class_3218 world,List<Stage33ReturnPathWitness.Session> original);
    }
    private record Pending(byte[] evidence,byte[] raw,String event){}
    private final Permit permit;private final class_3218 world;private final WorldAuthority authority;
    private final List<Stage33ReturnPathWitness.Session> original;private final Field connection;private final Thread nativeThread;
    private final Stage33EggContactWitness witness;private final Stage33NativeEventSpool spool;private final Path path;private final byte[] key;
    private Pending pending;private boolean closed,published;
    private Stage33EggEventExporter(Permit p,class_3218 w,WorldAuthority a,List<Stage33ReturnPathWitness.Session> sessions,Field f,
                                    Stage33NativeEventSpool spool,Path path,byte[] key){
        permit=p;world=w;authority=a;original=List.copyOf(sessions);connection=f;this.spool=spool;this.path=path;this.key=key.clone();
        witness=new Stage33EggContactWitness(p.site(),original,p.guardianTick(),p.expires());nativeThread=Thread.currentThread();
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
            if(v.length!=17||!v[0].equals(FORMAT)||!v[1].equals(scope.get("deployment"))||!v[2].equals(scope.get("world"))||
                !v[3].equals(scope.get("archive"))||!v[4].equals(scope.get("stage"))||!v[5].equals(scope.get("packset"))||!v[6].equals(scope.get("policy"))||
                !v[9].equals(Stage33EggContactWitness.CATALOG)||!v[10].equals(Stage33EggContactWitness.GEOMETRY)||
                !time(v[12])||!time(v[14])||!time(v[15])||!v[16].equals("explicit-native-original-pair-architectural-egg-contact-no-reward"))return null;
            var site=Stage33EggContactWitness.SITES.get(v[8]);if(site==null)return null;
            var ids=new HashSet<UUID>();for(int i:new int[]{1,2,7,11})if(!ids.add(uuid(v[i])))return null;
            long guardian=Long.parseLong(v[12]),issued=Long.parseLong(v[14]),expires=Long.parseLong(v[15]);
            if(guardian>issued||issued>now||expires<=now||expires-guardian>1200)return null;
            var roster=new ArrayList<Stage33ReturnEventExporter.Seat>();
            for(var row:v[13].split(";",-1)){
                var fields=row.split(",",-1);if(fields.length!=3)return null;
                var seat=new Stage33ReturnEventExporter.Seat(uuid(fields[0]),uuid(fields[1]),uuid(fields[2]));
                if(!ids.add(seat.actor())||!ids.add(seat.session())||!ids.add(seat.lead()))return null;
                roster.add(seat);
            }
            return roster.size()==2?new Permit(scope,v[7],site,v[11],guardian,roster,issued,expires,sha(raw)):null;
        }catch(RuntimeException|LinkageError unavailable){return null;}
    }
    static boolean geometryMatches(byte[] raw){
        return raw!=null&&raw.length<=24576&&Stage33EggContactWitness.GEOMETRY.equals(sha(raw))&&Stage33EggContactWitness.CATALOG.equals(sha(Stage33EggContactWitness.catalogBytes()));
    }
    private static boolean currentPair(Permit p,class_3218 w,List<Stage33ReturnPathWitness.Session> original,Field f)throws IllegalAccessException{
        if(original==null||original.size()!=2)return false;
        if(original.get(0).player()==original.get(1).player()||original.get(0).listener()==original.get(1).listener()||original.get(0).channel()==original.get(1).channel())return false;
        for(int i=0;i<2;i++){
            var s=original.get(i);
            if(!(s.player() instanceof class_3222 player)||!p.roster().get(i).actor().equals(player.method_5667())||
                !s.same(Stage33ReturnEventExporter.session(w,player,f)))return false;
        }
        return true;
    }
    static Optional<Stage33EggEventExporter> openReviewed(boolean explicit,class_3218 world,List<Stage33ReturnPathWitness.Session> original,
        WorldAuthority authority,Path path,Map<String,String> scope,byte[] permitKey,byte[] raw,String mac,String permitPin,
        byte[] eventKey,String eventPin,String deploymentPin,byte[] geometry){
        if(!explicit||world==null||original==null||authority==null||permitKey==null||eventKey==null||!hash(permitPin)||!hash(eventPin)||!hash(deploymentPin)||
            new HashSet<>(List.of(permitPin,eventPin,deploymentPin)).size()!=3||!permitPin.equals(sha(permitKey))||!eventPin.equals(sha(eventKey))||!geometryMatches(geometry))return Optional.empty();
        try{
            if(!Stage33ReturnEventExporter.context(world))return Optional.empty();
            var p=verify(permitKey,raw,mac,scope,world.method_8510());if(p==null)return Optional.empty();
            original=List.copyOf(original);var f=class_8609.class.getDeclaredField("field_45013");
            if(!f.trySetAccessible()||!currentPair(p,world,original,f)||!authority.current(p,world,original))return Optional.empty();
            var spool=Stage33NativeEventSpool.openReviewed(true,path,scope,"egg",eventKey,eventPin,deploymentPin).orElse(null);
            return spool==null?Optional.empty():Optional.of(new Stage33EggEventExporter(p,world,authority,original,f,spool,path,eventKey));
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return Optional.empty();}
    }
    private String at(int x,int y,int z){
        var chunk=world.method_14178().method_21730(x>>4,z>>4);if(chunk==null)return null;
        var state=chunk.method_8320(new class_2338(x,y,z));
        if(!state.method_26227().method_15769())return null;
        return class_7923.field_41175.method_10221(state.method_26204()).toString();
    }
    private boolean block(Stage33EggContactWitness.Cell p){return ("minecraft:"+p.material()).equals(at(p.x(),p.y(),p.z()));}
    private boolean exactGeometry(){
        if(!block(permit.site().target())||!permit.site().adjacent().stream().allMatch(this::block))return false;
        for(var p:permit.site().pads()){
            if(!("minecraft:"+p.material()).equals(at(p.x(),p.y()-1,p.z()))||
                !"minecraft:air".equals(at(p.x(),p.y(),p.z()))||!"minecraft:air".equals(at(p.x(),p.y()+1,p.z())))return false;
            for(int cx=(p.x()-5)>>4;cx<=(p.x()+5)>>4;cx++)
                for(int cz=(p.z()-5)>>4;cz<=(p.z()+5)>>4;cz++)if(world.method_14178().method_21730(cx,cz)==null)return false;
        }
        return true;
    }
    private boolean bothOnPads(){
        for(int i=0;i<2;i++){
            var p=(class_3222)original.get(i).player();var q=permit.site().pads().get(i);
            if(!p.method_24828()||!p.method_5998(class_1268.field_5808).method_7960()||
                Math.abs(p.method_23317()-q.x()-.5)>.30||Math.abs(p.method_23318()-q.y())>.075||Math.abs(p.method_23321()-q.z()-.5)>.30)return false;
        }
        return true;
    }
    private boolean target(class_3965 h){
        if(h==null||!"BLOCK".equals(h.method_17783().name()))return false;
        var p=h.method_17777();var q=permit.site().target();
        return p.method_10263()==q.x()&&p.method_10264()==q.y()&&p.method_10260()==q.z();
    }
    static byte[] canonical(Object v){return Stage33PairGuardianEventExporter.canonical(v);}
    static String eventId(Permit p){return hex(UUID.nameUUIDFromBytes(("ORIGINS-STAGE33-NATIVE-EGG-V1\n"+p.run()+"\n"+p.guardianEvent()).getBytes(StandardCharsets.US_ASCII)));}
    static byte[] evidence(Permit p,List<Stage33EggContactWitness.Contact> contacts){
        var rows=new ArrayList<List<Object>>();
        for(var c:contacts){
            var seat=p.roster().get(c.role()-1);
            rows.add(List.of(hex(seat.actor()),hex(seat.session()),hex(seat.lead()),c.tick(),p.site().pads().get(c.role()-1).wire(),p.site().target().wire(),c.face()));
        }
        return canonical(List.of(EVIDENCE,new TreeMap<>(p.scope()),p.run(),p.site().name(),Stage33EggContactWitness.CATALOG,Stage33EggContactWitness.GEOMETRY,p.approvalSha(),
            p.guardianEvent(),p.guardianTick(),p.roster().stream().map(Stage33ReturnEventExporter.Seat::wire).toList(),rows,
            Math.abs(contacts.get(0).tick()-contacts.get(1).tick())+1));
    }
    static byte[] encode(Permit p,long tick,String proofSha){
        var e=new TreeMap<String,Object>();e.put("scope",new TreeMap<>(p.scope()));e.put("kind","egg");e.put("run",p.run());e.put("event",eventId(p));
        e.put("actor",hex(p.roster().getFirst().actor()));e.put("session",hex(p.roster().getFirst().session()));e.put("observed",tick);e.put("nativeProofSha",proofSha);
        e.put("payload",Map.of("participants",p.roster().stream().map(s->hex(s.actor())).toList()));return canonical(List.of(Stage33NativeEventSpool.DOMAIN,e));
    }
    static byte[] envelope(byte[] raw,byte[] key)throws IOException{
        if(raw==null||raw.length<1||raw.length>4096)throw new IOException("bounded native egg evidence required");
        byte[] h=(HEADER+"\n"+raw.length+"\n"+GuardianMultiReviewReceipt.mac(key,raw)+"\n").getBytes(StandardCharsets.US_ASCII);
        byte[] out=Arrays.copyOf(h,h.length+raw.length);System.arraycopy(raw,0,out,h.length,raw.length);return out;
    }
    /** Explicit future host must invoke this from the genuine native block
     * use callback on server thread; no registration or action cancellation. */
    synchronized void observeUse(class_1657 actor,class_1937 level,class_1268 hand,class_3965 hit){
        if(closed||pending!=null||Thread.currentThread()!=nativeThread||level!=world||hand!=class_1268.field_5808||!(actor instanceof class_3222 player)||!target(hit))return;
        try{
            long tick=world.method_8510();int role=permit.roster().getFirst().actor().equals(player.method_5667())?1:permit.roster().getLast().actor().equals(player.method_5667())?2:0;
            if(role==0||original.get(role-1).player()!=player)return;
            if(tick<permit.issued()||tick>=permit.expires()||!currentPair(permit,world,original,connection)||!authority.current(permit,world,original)||!bothOnPads()||!exactGeometry()){
                witness.absent();return;
            }
            if(!(player.method_5745(4.25,1.0f,false) instanceof class_3965 ray)||!target(ray)||hit.method_17780()!=ray.method_17780())return;
            if(world.method_8510()!=tick||!currentPair(permit,world,original,connection)||!bothOnPads()||!exactGeometry()||!authority.current(permit,world,original)){
                witness.absent();return;
            }
            var result=witness.observe(new Stage33EggContactWitness.Tick(role,tick,original.get(role-1),permit.site().pads().get(role-1),permit.site().target(),
                ray.method_17780().name(),true,true,true,true)).orElse(null);
            if(result!=null){
                var e=evidence(permit,result.contacts());pending=new Pending(e,encode(permit,tick,sha(e)),eventId(permit));
            }
        }catch(IllegalAccessException|RuntimeException|LinkageError unavailable){witness.absent();}
    }
    /** Mandatory host tick invalidates unfinished contact if either exact
     * original native seat moves away, disconnects, dies, or expires. */
    synchronized void endWorldTick(class_3218 event){
        if(closed||pending!=null||Thread.currentThread()!=nativeThread||event!=world)return;
        try{
            long tick=world.method_8510();witness.nativeTick(tick,tick<permit.expires()&&currentPair(permit,world,original,connection)&&bothOnPads()&&authority.current(permit,world,original));
        }catch(IllegalAccessException|RuntimeException|LinkageError unavailable){witness.absent();}
    }
    synchronized boolean publishPending(){
        if(closed||published||pending==null||Thread.currentThread()==nativeThread)return false;
        try{
            GuardianMultiReviewSpool.publishNativeStage33EggEvidence(path,pending.event(),envelope(pending.evidence(),key));
            spool.publish(pending.raw(),GuardianMultiReviewReceipt.mac(key,pending.raw()));published=true;return true;
        }catch(IOException|RuntimeException|LinkageError unavailable){return false;}
    }
    @Override public synchronized void close(){if(closed)return;closed=true;pending=null;witness.absent();spool.close();Arrays.fill(key,(byte)0);}
}
