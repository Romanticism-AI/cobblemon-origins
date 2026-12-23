package origins.nativeproof;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;

/** Separate selected development deployment. Historical 33-pack/native permits
 * cannot authorize it; independent current installed 43-pack world proof is required. */
final class GuardianSelectedNativeScope {
    static final String DOMAIN="ORIGINS-STAGE33-SELECTED-GUARDIAN-PERMIT-V1";
    static final String CORRECTED_PACKSET="ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390";
    static final String PAIR=GuardianStage33LaterSelectionReview.PIN,SOLO=GuardianStage33SoloSelectionReview.PIN;
    enum Mode{solo,pair}
    record Seat(UUID actor,UUID session,UUID lead){}
    record Permit(Map<String,String> scope,String run,String site,Mode mode,UUID nonce,List<Seat> seats,long issued,long expires,String permitSha){}
    record Profile(String species,int level,String ability,List<GuardianLoadoutSpec.MoveSpec> moves,GuardianMultiArena.Cell seat,String basic,String signature,String opening,int openingTurn,int rhythm,int pressure,boolean alpha){
        Profile{moves=List.copyOf(moves);}
    }
    record Selected(String site,Mode mode,List<Profile> profiles,Map<GuardianMultiArena.Cell,String> witnesses,String geometryManifest,String selectionManifest,List<GuardianMultiArena.Cell> roomAnchors){
        Selected{profiles=List.copyOf(profiles);witnesses=Map.copyOf(witnesses);roomAnchors=List.copyOf(roomAnchors);}
    }
    /** Native PokemonServerDelegate only links the stock active state on an entity tick.
     * A newly inserted entity may be unassociated, but a battle cannot be. */
    static boolean stockAssociation(boolean same,boolean absent,boolean ready,boolean grounded,long inserted,long now){
        if(same==absent)return false; // foreign association or contradictory observation
        return !ready||same&&grounded&&inserted>=0&&now>inserted;
    }
    // Stock faint may remove the entity association before partner is defeated.
    // Original BattlePokemon object/identity must still be held by the caller.
    static boolean stockBattleAssociation(boolean same,boolean absent,boolean nativeFainted){return same&&!absent||absent&&!same&&nativeFainted;}
    static boolean ashenAlpha(Profile p){return p!=null&&p.alpha()&&p.level()==10&&"cobblemon:camerupt".equals(p.species())&&p.seat().equals(new GuardianMultiArena.Cell(198,161,2140));}
    static Map<GuardianMultiArena.Cell,String> ashenAlphaWitness(){
        var cells=new HashMap<GuardianMultiArena.Cell,String>();
        for(int x=196;x<=200;x++)for(int z=2138;z<=2142;z++)for(int y=160;y<=163;y++)cells.put(new GuardianMultiArena.Cell(x,y,z),y==160?"minecraft:smooth_basalt":"minecraft:air");
        return Map.copyOf(cells);
    }
    static boolean bodyEnvelope(Profile p,double minX,double minY,double minZ,double maxX,double maxY,double maxZ,boolean ready){
        if(p==null||!(minX<maxX&&minY<maxY&&minZ<maxZ))return false;
        var c=p.seat();boolean a=ashenAlpha(p);double width=maxX-minX,depth=maxZ-minZ,height=maxY-minY;
        // Native released Camerupt Alpha width 3.00377, height 2.25283.
        // Only this exact anchor has independently verified 5x5 support/headroom;
        // no other guardian gets a broader footprint, or arbitrary overscaling.
        int r=a?2:1;
        return minX>=c.x()-r&&maxX<=c.x()+r+1&&minZ>=c.z()-r&&maxZ<=c.z()+r+1&&minY>=c.y()-.075&&maxY<=c.y()+3
            &&(!a||width<=3.05&&depth<=3.05&&height<=2.30&&(!ready||width>3&&depth>3&&height>=2.20));
    }
    static boolean exactScope(Map<String,String> scope){
        try{
            if(scope==null||!scope.keySet().equals(Set.of("deployment","world","archive","stage","packset","policy","geometryBasis","pairSelection","soloSelection")))return false;
            return !Stage33SoloGuardianEventExporter.uuid(scope.get("deployment")).equals(Stage33SoloGuardianEventExporter.uuid(scope.get("world")))
                &&FiftyRegionalAdmission.digest(scope.get("archive"))&&FiftyRegionalAdmission.digest(scope.get("stage"))&&scope.get("packset").equals(CORRECTED_PACKSET)
                &&scope.get("policy").equals(Stage33NativeEventSpool.POLICY)&&scope.get("geometryBasis").equals(Stage33NativeEventSpool.ARCHIVE)&&scope.get("pairSelection").equals(PAIR)&&scope.get("soloSelection").equals(SOLO);
        }catch(RuntimeException denied){return false;}
    }
    static boolean site(String site,Mode mode,int n){
        if(site==null||mode==null||n!=(mode==Mode.pair?2:1))return false;
        return Set.of("moraine","reedglass","cinderline","iceglass","fulgar","blackglass").contains(site)||mode==Mode.pair&&Set.of("whiteout","thunderhead","ashencrown").contains(site);
    }
    static Permit verify(Map<String,String> scope,byte[] raw,String mac,byte[] key,long now){
        try{
            if(!exactScope(scope)||raw==null||raw.length>8192||key==null||key.length!=32||Arrays.equals(key,new byte[32])||mac==null||!mac.matches("[0-9a-f]{64}")||!MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            var r=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(r.size()!=2||!DOMAIN.equals(r.get(0).getAsString()))return null;
            var v=r.get(1).getAsJsonObject();if(!v.keySet().equals(Set.of("scope","run","site","mode","nonce","seats","issued","expires"))||!v.getAsJsonObject("scope").keySet().equals(scope.keySet()))return null;
            for(var e:scope.entrySet())if(!e.getValue().equals(v.getAsJsonObject("scope").get(e.getKey()).getAsString()))return null;
            var run=v.get("run").getAsString();var rid=Stage33SoloGuardianEventExporter.uuid(run);var nonce=Stage33SoloGuardianEventExporter.uuid(v.get("nonce").getAsString());
            var site=v.get("site").getAsString();var mode=Mode.valueOf(v.get("mode").getAsString());var seats=new ArrayList<Seat>();var ids=new HashSet<UUID>(List.of(rid,nonce,Stage33SoloGuardianEventExporter.uuid(scope.get("deployment")),Stage33SoloGuardianEventExporter.uuid(scope.get("world"))));if(ids.size()!=4)return null;
            for(var a:v.getAsJsonArray("seats")){var p=a.getAsJsonArray();if(p.size()!=3)return null;var seat=new Seat(Stage33SoloGuardianEventExporter.uuid(p.get(0).getAsString()),Stage33SoloGuardianEventExporter.uuid(p.get(1).getAsString()),Stage33SoloGuardianEventExporter.uuid(p.get(2).getAsString()));if(!ids.add(seat.actor())||!ids.add(seat.session())||!ids.add(seat.lead()))return null;seats.add(seat);}
            long issued=v.get("issued").getAsLong(),expires=v.get("expires").getAsLong();if(!site(site,mode,seats.size())||issued<0||issued>now||expires<=now||expires-issued>12000)return null;
            var canonical=new TreeMap<String,Object>();canonical.put("scope",new TreeMap<>(scope));canonical.put("run",run);canonical.put("site",site);canonical.put("mode",mode.name());canonical.put("nonce",Stage33SoloGuardianEventExporter.hex(nonce));canonical.put("seats",seats.stream().map(s->List.of(Stage33SoloGuardianEventExporter.hex(s.actor()),Stage33SoloGuardianEventExporter.hex(s.session()),Stage33SoloGuardianEventExporter.hex(s.lead()))).toList());canonical.put("issued",issued);canonical.put("expires",expires);
            if(!Arrays.equals(raw,Stage33PairGuardianEventExporter.canonical(List.of(DOMAIN,canonical))))return null;
            return new Permit(Map.copyOf(scope),run,site,mode,nonce,List.copyOf(seats),issued,expires,Stage33SoloGuardianEventExporter.sha(raw));
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    /** Signed geometry includes return trails. Room must be restricted to
     * actual guardian/player/combine arena anchors, never the entire trail. */
    static List<GuardianMultiArena.Cell> soloRoomAnchors(String site,byte[] geometry){
        try{var root=JsonParser.parseString(new String(geometry,StandardCharsets.US_ASCII)).getAsJsonObject();
            for(var v:root.getAsJsonArray("physicalRows")){var row=v.getAsJsonObject();if(!(row.has("site")?row.get("site").getAsString():"reedglass").equals(site))continue;
                var out=new ArrayList<GuardianMultiArena.Cell>();for(String k:List.of("guardian","player","combine")){var a=row.getAsJsonArray(k);if(a==null||a.size()!=3)return List.of();out.add(new GuardianMultiArena.Cell(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt()));}
                return out.size()==3?List.copyOf(out):List.of();
            }
        }catch(RuntimeException|LinkageError denied){}return List.of();
    }
    static Selected select(Permit p,byte[] pairSelection,byte[] soloSelection,byte[] lowerProfile,byte[] geometry){
        try{
            if(p==null||!exactScope(p.scope())||!site(p.site(),p.mode(),p.seats().size()))return null;
            if(p.mode()==Mode.solo){
                if(!GuardianStage33SoloSelectionReview.exact(soloSelection))return null;
                var d=GuardianStage33SoloSelectionReview.DRAFTS.stream().filter(x->x.site().equals(p.site())).findFirst().orElse(null);
                if(d==null)return null;var cells=GuardianStage33SoloSelectionReview.cells(d,geometry);
                return cells.size()!=d.witnesses()?null:new Selected(p.site(),p.mode(),List.of(new Profile(d.species(),d.level(),d.ability(),d.moves(),d.seat(),d.basic(),d.signature(),d.opening(),d.openingTurn(),d.rhythm(),d.pressure(),true)),cells,d.geometry(),SOLO,soloRoomAnchors(p.site(),geometry));
            }
            if(!GuardianStage33LaterSelectionReview.exact(pairSelection))return null;
            var row=("reedglass".equals(p.site())?GuardianMultiArena.stage33ReedglassRows(geometry):GuardianMultiArena.stage33Rows(geometry)).get(p.site());if(row==null)return null;
            List<Profile> profiles;
            if("reedglass".equals(p.site())){
                if(!GuardianReedglassCurrentPairReview.exactProfile(lowerProfile))return null;
                var g=GuardianReedglassCurrentPairReview.GUARDIAN;var h=GuardianReedglassCurrentPairReview.SUPPORT;
                profiles=List.of(new Profile(g.species(),g.level(),g.ability(),g.moves(),g.seat(),"bubble","bubble","watersport",1,1,1,true),new Profile(h.species(),h.level(),h.ability(),h.moves(),h.seat(),"astonish","astonish",null,0,1,1,false));
            }else if(Set.of("moraine","cinderline").contains(p.site())){
                var d="moraine".equals(p.site())?GuardianStage33LowerRealmPairReview.MORAINE:GuardianStage33LowerRealmPairReview.CINDERLINE;
                if(!GuardianStage33LowerRealmPairReview.exactProfile(d,lowerProfile))return null;
                var g=d.guardian();var h=d.support();
                profiles=List.of(new Profile(g.species(),g.level(),g.ability(),g.moves(),g.seat(),d.basic(),d.signature(),d.opening(),1,4,3,true),new Profile(h.species(),h.level(),h.ability(),h.moves(),h.seat(),d.help(),d.help(),null,0,1,1,false));
            }else{
                var d=GuardianStage33LaterSelectionReview.DRAFTS.stream().filter(x->x.site().equals(p.site())).findFirst().orElse(null);if(d==null)return null;
                var g=d.guardian();var h=d.support();
                profiles=List.of(new Profile(g.species(),g.level(),g.ability(),g.moves(),g.seat(),d.basic(),d.signature(),d.opening(),d.openingTurn(),d.rhythm(),d.pressure(),true),new Profile(h.species(),h.level(),h.ability(),h.moves(),h.seat(),d.help(),d.help(),null,0,1,1,false));
            }
            if(!profiles.get(0).seat().equals(row.guardian())||!profiles.get(1).seat().equals(row.support()))return null;
            var witnesses=new HashMap<>(row.witnesses());
            if("ashencrown".equals(p.site())){
                if(!ashenAlpha(profiles.getFirst()))return null;
                for(var cell:ashenAlphaWitness().entrySet()){
                    var existing=witnesses.putIfAbsent(cell.getKey(),cell.getValue());if(existing!=null&&!existing.equals(cell.getValue()))return null;
                }
            }
            return new Selected(p.site(),p.mode(),profiles,witnesses,GuardianMultiArena.stage33PairScope(p.site()).manifest(),PAIR,List.of(row.guardian(),row.support(),row.first(),row.second(),row.combine()));
        }catch(java.io.IOException|java.security.NoSuchAlgorithmException|RuntimeException|LinkageError denied){return null;}
    }
}
