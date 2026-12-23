package origins.nativeproof;

import com.google.gson.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.time.Instant;
import java.lang.reflect.Field;
import net.minecraft.class_2338;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;
import net.minecraft.class_8609;
import net.minecraft.class_9015;

/** Read-only source candidate for actual corrected nine-room survey progress.
 * The exact immutable 33-pack base is insufficient. No scheduler signer,
 * server registration, world mutation or activation exists here. */
final class Stage33SurveyProgressWitness {
    static final String ANCHORS="f244f6a02348a0cb5153e71b0964b0841aa50afd4d1fe6fc01d160f18349579e";
    static final String CORRECTED_PACKSET="ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390";
    static final String CONTROLLER="5f33822a0b0ccebede37c25e7386c94fbdcd7f079846ca1da2022477f2cc7c06";
    static final List<String> PHASES=List.of("start","prepare","test","combine");
    static final int MISSING=Integer.MIN_VALUE;
    record Station(String phase,int order,int activeRole,int x,int y,int z,String support) {
        boolean near(Stage33ReturnPathWitness.Position p) {
            if(p==null||!p.finite())return false;
            return Math.sqrt(Math.pow(p.x()-x-.5,2)+Math.pow(p.y()-y,2)+Math.pow(p.z()-z-.5,2))<=2.7;
        }
    }
    record Puzzle(String phase,List<String> armed,String done,String stamp,String leave){
        Puzzle{armed=List.copyOf(armed);}
    }
    record Site(String name,int code,int realm,int minimum,List<Station> stations,Puzzle puzzle){
        Site{stations=List.copyOf(stations);}
    }
    static Map<String,Site> catalog(byte[] raw)throws IOException{
        try{
            if(raw==null||raw.length>65536||!Stage33SoloGuardianEventExporter.sha(raw).equals(ANCHORS))throw new IOException("wrong exact survey anchors");
            var doc=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();
            if(!doc.get("basePacksetSha256").getAsString().equals(Stage33NativeEventSpool.PACKSET)||doc.get("baseCanQualify").getAsBoolean()||
                !doc.get("fullCorrectedInstallationRequired").getAsBoolean()||!doc.get("correctedControllerSha256").getAsString().equals(CONTROLLER))throw new IOException("base cannot qualify");
            var result=new HashMap<String,Site>();
            for(var item:doc.getAsJsonArray("rows")){
                var r=item.getAsJsonObject();var list=new ArrayList<Station>();
                for(var obj:r.getAsJsonArray("stations")){
                    var row=obj.getAsJsonObject();var xyz=row.getAsJsonArray("exactAnchor");
                    int n=list.size();String phase=row.get("phase").getAsString();
                    if(n>=4||!phase.equals(PHASES.get(n))||row.get("nativeStageBefore").getAsInt()!=n||row.get("nativeStageAfter").getAsInt()!=n+1)
                        throw new IOException("invalid ordered survey anchor");
                    list.add(new Station(phase,n,row.get("activeRoleInDuo").getAsInt(),xyz.get(0).getAsInt(),xyz.get(1).getAsInt(),xyz.get(2).getAsInt(),row.get("support").getAsString()));
                }
                var p=r.getAsJsonObject("puzzle");var flags=new ArrayList<String>();for(var flag:p.getAsJsonArray("armedFlags"))flags.add(flag.getAsString());
                var puzzle=new Puzzle(p.get("phase").getAsString(),flags,p.get("doneObjective").getAsString(),
                    p.get("repeatStamp").isJsonNull()?null:p.get("repeatStamp").getAsString(),
                    p.get("leaveStamp").isJsonNull()?null:p.get("leaveStamp").getAsString());
                String site=r.get("site").getAsString();
                if(list.size()!=4||result.put(site,new Site(site,r.get("siteCode").getAsInt(),r.get("realmCode").getAsInt(),
                    r.get("minimumLevel").getAsInt(),list,puzzle))!=null)throw new IOException("duplicate/missing survey site");
            }
            if(result.size()!=9)throw new IOException("incomplete survey site catalog");
            return Map.copyOf(result);
        }catch(RuntimeException|LinkageError denied){throw new IOException("invalid exact survey catalog",denied);}
    }
    /** Exact corrected provider directory readback, not equivalent to native
     * enabled-pack authority. Legacy 33 and overlay-only directories fail. */
    static boolean exactPhysicalPackset(Path directory){
        try{
            if(directory==null||!directory.isAbsolute()||!directory.equals(directory.toRealPath())||!Files.isDirectory(directory,LinkOption.NOFOLLOW_LINKS))return false;
            var hashes=new TreeMap<String,String>();
            try(var paths=Files.list(directory)){
                for(var p:paths.toList()){
                    String n=p.getFileName().toString();
                    if(!n.matches("[A-Za-z0-9_.-]+\\.zip")||!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||Files.size(p)>64L*1024*1024)return false;
                    var sha=MessageDigest.getInstance("SHA-256");
                    try(var in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){var b=new byte[65536];for(int r;(r=in.read(b))!=-1;)sha.update(b,0,r);}
                    hashes.put(n,HexFormat.of().formatHex(sha.digest()));
                }
            }
            // The actual selected world has the canonical dormant core plus
            // 43 providers, not merely an isolated overlay archive.
            if(hashes.size()!=44||!Woodland43NativeRoster.PINS.get("core").equals(hashes.remove(Full43NativeRoster.CORE_NAME)))return false;
            return hashes.equals(new TreeMap<>(Full43NativeRoster.PROVIDERS))&&CONTROLLER.equals(hashes.get("ORIGINS-Canonical-Room-Authority-OFF.zip"))&&
                CORRECTED_PACKSET.equals(Stage33SoloGuardianEventExporter.sha(Stage33PairGuardianEventExporter.canonical(hashes)));
        }catch(Exception|LinkageError denied){return false;}
    }
    static final class PhysicalReview {
        private final Path path;private final Instant at;
        private PhysicalReview(Path path,Instant at){this.path=path;this.at=at;}
        Path path(){return path;}
        boolean fresh(Instant now){return !now.isBefore(at)&&!now.isAfter(at.plusSeconds(120));}
    }
    /** Call only on the off-thread installation reviewer. Native callbacks
     * never scan or hash provider files. The separately supplied independent
     * world authority must also verify the enabled exact composition. */
    static Optional<PhysicalReview> reviewPhysicalPackset(Path directory){
        return exactPhysicalPackset(directory)?Optional.of(new PhysicalReview(directory,Instant.now())):Optional.empty();
    }
    record Seat(Stage33ReturnPathWitness.Session session,Stage33ReturnPathWitness.Position position,boolean grounded,boolean dry,Map<String,Integer> scores) {
        Seat{scores=Map.copyOf(scores);}
        int get(String key){return scores.getOrDefault(key,MISSING);}
    }
    record Tick(long saved,List<Seat> seats,Set<String> armed,boolean stationExact) {
        Tick{seats=List.copyOf(seats);armed=Set.copyOf(armed);}
    }
    static final class Transition {
        private final String phase;
        private final long observed;
        private final int activeRole;
        private Transition(String phase,long observed,int activeRole){this.phase=phase;this.observed=observed;this.activeRole=activeRole;}
        String phase(){return phase;}long observed(){return observed;}int activeRole(){return activeRole;}
    }
    private final Site site;
    private final List<Stage33ReturnPathWitness.Session> original;
    private final int nonce;
    private final long expires;
    private Tick previous;private int stage;private boolean retired;
    Stage33SurveyProgressWitness(Site site,List<Stage33ReturnPathWitness.Session> original,int nonce,long expires){
        if(site==null||original==null||original.size()<1||original.size()>2||site.minimum()==10&&original.size()!=2||nonce<=0||expires<=0||
            original.stream().anyMatch(s->s==null||!s.valid())||original.size()==2&&(original.get(0).player()==original.get(1).player()||
                original.get(0).channel()==original.get(1).channel()||original.get(0).world()!=original.get(1).world()))throw new IllegalArgumentException("exact original survey roles");
        this.site=site;this.original=List.copyOf(original);this.nonce=nonce;this.expires=expires;
    }
    private boolean seat(Seat s,int role,int stage){
        if(s==null||!original.get(role-1).same(s.session())||s.position()==null||!s.position().finite()||!s.dry())return false;
        return s.get("ocs_stage")==stage&&s.get("ocs_nonce")==nonce&&s.get("ocs_seen")==nonce&&s.get("ocs_group")==nonce&&s.get("ocs_bg")==nonce&&
            s.get("ocs_size")==original.size()&&s.get("ocs_bz")==original.size()&&s.get("ocs_role")==role&&s.get("ocs_br")==role&&
            s.get("ocs_site")==site.code()&&s.get("ocs_bs")==site.code()&&s.get("ocs_bw")==site.realm()&&
            s.get("owz_realm")==site.realm()&&s.get("owpa_home")==site.realm()&&s.get("owpa_slot1")==1&&
            s.get("owzp_lv")>=site.minimum()&&s.get("owzp_lv")<=10&&s.get("ocs_level")>=site.minimum()&&s.get("ocs_level")<=10&&
            s.get("ocs_min")==site.minimum()&&s.get("owzp_class")>=1&&s.get("owzp_class")<=6&&s.get("ocs_exp")==expires&&
            s.get("owz_entry_safe")==0&&s.get("owca_death")==0&&s.get("ocs_exit")!=nonce&&s.get("ocs_dm")>=0&&s.get("ocs_dm")==s.get("ocs_deaths");
    }
    private boolean controls(Tick t,Station station){
        if(!t.stationExact())return false;
        for(var s:t.seats())if(!s.grounded()||!station.near(s.position()))return false;
        if(t.seats().size()==2){
            var a=t.seats().get(0).position();var b=t.seats().get(1).position();
            if(Math.sqrt(Math.pow(a.x()-b.x(),2)+Math.pow(a.y()-b.y(),2)+Math.pow(a.z()-b.z(),2))>3.3)return false;
        }
        if(!site.puzzle().phase().equals(station.phase()))return true;
        var p=site.puzzle();if(!t.armed().containsAll(p.armed()))return false;
        for(var s:t.seats()){
            if(s.get(p.done())!=nonce)return false;
            if(p.stamp()!=null&&(s.get(p.stamp())<0||s.get(p.stamp())!=s.get(p.leave())))return false;
        }
        return true;
    }
    void retire(){retired=true;previous=null;}
    Optional<Transition> observe(Tick t){
        if(retired||t==null||stage==4)return Optional.empty();
        if(t.saved()<0||t.saved()>=expires||t.seats().size()!=original.size()||
            previous!=null&&t.saved()-previous.saved()!=1){retire();return Optional.empty();}
        int next=t.seats().getFirst().get("ocs_stage");
        if(next<stage||next>stage+1||previous==null&&next!=0){retire();return Optional.empty();}
        for(int i=0;i<original.size();i++)if(!seat(t.seats().get(i),i+1,next)||previous!=null&&!t.seats().get(i).position().adjacent(previous.seats().get(i).position())){retire();return Optional.empty();}
        if(next==stage){previous=t;return Optional.empty();}
        var station=site.stations().get(stage);
        if(!controls(previous,station)||!controls(t,station)){retire();return Optional.empty();}
        int role=original.size()==1?1:station.activeRole();
        stage=next;previous=t;
        return Optional.of(new Transition(station.phase(),t.saved(),role));
    }
    /** External authority must independently verify exact enabled corrected
     * deployment and original native linked lead/profile. This class cannot
     * manufacture that approval/receipt. */
    interface WorldAuthority {
        boolean current(class_3218 world,List<class_3222> players,List<Stage33ReturnPathWitness.Session> original,
                        Path reviewedProviderDirectory,String correctedPackset,String anchorProof);
    }
    private static int score(class_3218 w,class_9015 holder,String key){
        var board=w.method_8503().method_3845();var obj=board.method_1170(key);if(obj==null)return MISSING;
        var v=board.method_55430(holder,obj);return v==null?MISSING:v.method_55397();
    }
    private static int flag(class_3218 w,String holder,String objective){return score(w,class_9015.method_55422(holder),objective);}
    private static String block(class_3218 w,int x,int y,int z){
        var chunk=w.method_14178().method_21730(x>>4,z>>4);if(chunk==null)return null;
        var state=chunk.method_8320(new class_2338(x,y,z));if(!state.method_26227().method_15769())return null;
        return class_7923.field_41175.method_10221(state.method_26204()).toString();
    }
    private static boolean dry(class_3218 w,Stage33ReturnPathWitness.Position p,boolean grounded){
        if(!p.finite()||p.x()<Integer.MIN_VALUE||p.x()>Integer.MAX_VALUE||p.z()<Integer.MIN_VALUE||p.z()>Integer.MAX_VALUE||p.y()<-64||p.y()>320)return false;
        int x=(int)Math.floor(p.x()),z=(int)Math.floor(p.z()),y=(int)(grounded&&Math.abs(p.y()-Math.rint(p.y()))<=.075?Math.rint(p.y()):Math.floor(p.y()));
        String floor=grounded?block(w,x,y-1,z):"jump";
        return "minecraft:air".equals(block(w,x,y,z))&&"minecraft:air".equals(block(w,x,y+1,z))&&floor!=null&&
            !Set.of("minecraft:air","minecraft:cave_air","minecraft:void_air","minecraft:water","minecraft:lava","minecraft:powder_snow","minecraft:fire","minecraft:soul_fire","minecraft:magma_block").contains(floor);
    }
    static final class Native {
        private final Stage33SurveyProgressWitness machine;
        private final class_3218 world;
        private final List<class_3222> players;
        private final WorldAuthority authority;
        private final Field field;
        private final PhysicalReview review;
        private Native(Stage33SurveyProgressWitness machine,class_3218 world,List<class_3222> players,WorldAuthority authority,Field field,PhysicalReview review){
            this.machine=machine;this.world=world;this.players=List.copyOf(players);this.authority=authority;this.field=field;this.review=review;
        }
        static Optional<Native> openReviewed(boolean explicit,byte[] anchors,String site,class_3218 world,List<class_3222> players,
                List<Stage33ReturnPathWitness.Session> original,int nonce,long expires,PhysicalReview physical,WorldAuthority authority){
            try{
                // File read must be done during separate review before this
                // adapter is attached. This dormant factory is not a callback.
                if(!explicit||authority==null||physical==null||!physical.fresh(Instant.now())||!Stage33ReturnEventExporter.context(world)||
                    players==null||original==null||players.size()!=original.size())return Optional.empty();
                var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible())return Optional.empty();
                for(int i=0;i<players.size();i++)if(!original.get(i).same(Stage33ReturnEventExporter.session(world,players.get(i),f)))return Optional.empty();
                if(!authority.current(world,players,original,physical.path(),CORRECTED_PACKSET,ANCHORS))return Optional.empty();
                return Optional.of(new Native(new Stage33SurveyProgressWitness(catalog(anchors).get(site),original,nonce,expires),world,players,authority,f,physical));
            }catch(IOException|ReflectiveOperationException|RuntimeException|LinkageError denied){return Optional.empty();}
        }
        boolean retired(){return machine.retired;}
        boolean complete(){return machine.stage==4&&!machine.retired;}
        Optional<Transition> tick(){
            try{
                if(machine.retired||machine.stage==4)return Optional.empty();
                if(!Stage33ReturnEventExporter.context(world)||!authority.current(world,players,machine.original,review.path(),CORRECTED_PACKSET,ANCHORS)){machine.retire();return Optional.empty();}
                long tick=world.method_8510();
                if(tick>Integer.MAX_VALUE||flag(world,"#now","ocs_clock")!=tick||flag(world,"#armed","owca_gate")!=1||flag(world,"#armed","owpa_gate")!=1||
                    flag(world,"#armed","ocs_ctl")!=1||flag(world,"#geometry","ocs_ctl")!=1||flag(world,"#room_"+machine.site.name(),"ocs_ctl")!=1||
                    flag(world,"#r"+machine.nonce,"ocs_live")!=1){machine.retire();return Optional.empty();}
                var keys=new ArrayList<>(List.of("ocs_stage","ocs_nonce","ocs_seen","ocs_group","ocs_bg","ocs_size","ocs_bz","ocs_role","ocs_br","ocs_site","ocs_bs",
                    "ocs_bw","owz_realm","owpa_home","owpa_slot1","owzp_lv","ocs_level","ocs_min","owzp_class","ocs_exp","owz_entry_safe","owca_death","ocs_exit","ocs_dm","ocs_deaths"));
                var p=machine.site.puzzle();keys.add(p.done());if(p.stamp()!=null){keys.add(p.stamp());keys.add(p.leave());}
                var seats=new ArrayList<Seat>();
                for(int i=0;i<players.size();i++){
                    var player=players.get(i);var s=Stage33ReturnEventExporter.session(world,player,field);
                    if(!machine.original.get(i).same(s)){machine.retire();return Optional.empty();}
                    var scores=new HashMap<String,Integer>();for(var key:keys)scores.put(key,score(world,player,key));
                    var pos=new Stage33ReturnPathWitness.Position(player.method_23317(),player.method_23318(),player.method_23321());boolean grounded=player.method_24828();
                    seats.add(new Seat(s,pos,grounded,dry(world,pos,grounded),scores));
                }
                var armed=new HashSet<String>();for(var gate:p.armed())if(flag(world,"#armed",gate)==1)armed.add(gate);
                var a=machine.site.stations().get(machine.stage);
                boolean exact=a.support().equals(block(world,a.x(),a.y()-1,a.z()))&&"minecraft:air".equals(block(world,a.x(),a.y(),a.z()))&&
                    "minecraft:air".equals(block(world,a.x(),a.y()+1,a.z()));
                if(world.method_8510()!=tick||!authority.current(world,players,machine.original,review.path(),CORRECTED_PACKSET,ANCHORS)){
                    machine.retire();return Optional.empty();}
                return machine.observe(new Tick(tick,seats,armed,exact));
            }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){machine.retire();return Optional.empty();}
        }
    }
}
