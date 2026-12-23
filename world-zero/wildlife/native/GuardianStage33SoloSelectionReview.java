package origins.nativeproof;
import com.google.gson.JsonParser;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.minecraft.*;
/** Exact selected scout/juvenile solo guardian profiles. Distinct from dual alpha profile.
 * No capstone solo, no spawn, dispatch, permit or runtime mount. */
final class GuardianStage33SoloSelectionReview {
    static final String PIN="cdb955c8a9795a2ffd6d2b4ad89c040b34deb0c2667c0a81c058992cd80e4b09";
    record Draft(String site,String geometry,String species,int level,String ability,List<GuardianLoadoutSpec.MoveSpec> moves,GuardianMultiArena.Cell seat,String basic,String signature,String opening,int openingTurn,int rhythm,int pressure,int witnesses){}
    static GuardianLoadoutSpec.MoveSpec m(String id,int pp){return new GuardianLoadoutSpec.MoveSpec(id,pp);}
    static final List<Draft> DRAFTS=List.of(
        new Draft("moraine","db3a992fc9eb2036a45e9414816ff66fde8cfda6f21e1c55b97b0bd18e0544c3","cobblemon:swinub",2,"oblivious",List.of(m("tackle",35),m("odorsleuth",40)),new GuardianMultiArena.Cell(-1772,81,-1056),"tackle","tackle","odorsleuth",1,4,3,417),
        new Draft("reedglass","de02eab6d7ef39d49552aac3a0bfcef01fe82feaffbb6a40be8721f6580f1016","cobblemon:poliwag",2,"damp",List.of(m("bubble",30),m("watersport",15)),new GuardianMultiArena.Cell(1499,69,673),"bubble","bubble","watersport",1,4,3,176),
        new Draft("cinderline","db3a992fc9eb2036a45e9414816ff66fde8cfda6f21e1c55b97b0bd18e0544c3","cobblemon:numel",2,"oblivious",List.of(m("tackle",35),m("growl",40)),new GuardianMultiArena.Cell(-1695,95,1248),"tackle","tackle","growl",1,4,3,542),
        new Draft("iceglass","db3a992fc9eb2036a45e9414816ff66fde8cfda6f21e1c55b97b0bd18e0544c3","cobblemon:snorunt",4,"innerfocus",List.of(m("astonish",15),m("powdersnow",25)),new GuardianMultiArena.Cell(-1437,125,-1874),"astonish","powdersnow",null,1,4,3,371),
        new Draft("fulgar","db3a992fc9eb2036a45e9414816ff66fde8cfda6f21e1c55b97b0bd18e0544c3","cobblemon:shinx",4,"rivalry",List.of(m("tackle",35),m("thundershock",30),m("leer",30)),new GuardianMultiArena.Cell(2426,113,227),"tackle","thundershock","leer",1,4,3,132),
        new Draft("blackglass","db3a992fc9eb2036a45e9414816ff66fde8cfda6f21e1c55b97b0bd18e0544c3","cobblemon:rhyhorn",2,"lightningrod",List.of(m("tackle",35),m("tailwhip",30)),new GuardianMultiArena.Cell(-1195,92,1990),"tackle","tackle","tailwhip",1,4,3,553));
    static boolean known(Draft d){return DRAFTS.stream().anyMatch(x->x==d);}
    static boolean exact(byte[] selection){return selection!=null&&selection.length<32768&&PIN.equals(Stage33SoloGuardianEventExporter.sha(selection));}
    static boolean shape(Draft p,String species,boolean standard,int level,String ability,GuardianLoadoutObservation.Readiness ready,List<GuardianLoadoutObservation.MoveRead> slots){
        return known(p)&&p.ability().equals(ability)&&GuardianLoadoutObservation.compare(new GuardianLoadoutSpec.Target(p.species(),p.level(),p.moves()),species,standard,level,ready,slots)==GuardianLoadoutObservation.Result.MATCH;
    }
    static boolean inspect(Draft p,Pokemon mon){
        try{
            if(mon==null||mon.getSpecies()==null||mon.getAbility()==null)return false;
            var slots=new ArrayList<GuardianLoadoutObservation.MoveRead>();
            for(var m:mon.getMoveSet().getMovesWithNulls())slots.add(m==null?null:new GuardianLoadoutObservation.MoveRead(m.getName(),m.getCurrentPp(),m.getMaxPp()));
            return shape(p,mon.getSpecies().getResourceIdentifier().toString(),mon.getForm()==mon.getSpecies().getStandardForm(),mon.getLevel(),mon.getAbility().getName(),new GuardianLoadoutObservation.Readiness(mon.getCurrentHealth(),mon.getMaxHealth(),mon.getStatus()!=null,!mon.heldItem().method_7960()),slots);
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    static String move(Draft d,int turn,int hp,int max,Set<String> legal){
        if(!known(d)||turn<1||hp<1||max<hp||legal==null)return null;
        boolean press=100L*hp<=35L*max;String m=!press&&turn==d.openingTurn()&&d.opening()!=null?d.opening():turn%(press?d.pressure():d.rhythm())==0?d.signature():d.basic();return legal.contains(m)?m:null;
    }
    static boolean body(Draft p,double x,double y,double z,double x0,double y0,double z0,double x1,double y1,double z1){
        if(!known(p))return false;
        return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)&&Double.isFinite(x0)&&Double.isFinite(y0)&&Double.isFinite(z0)&&Double.isFinite(x1)&&Double.isFinite(y1)&&Double.isFinite(z1)&&x0<x1&&y0<y1&&z0<z1&&Math.abs(x-p.seat().x()-.5)<=.35&&Math.abs(y-p.seat().y())<=.075&&Math.abs(z-p.seat().z()-.5)<=.35&&x0>=p.seat().x()-1&&x1<=p.seat().x()+2&&y0>=p.seat().y()-.075&&y1<=p.seat().y()+3&&z0>=p.seat().z()-1&&z1<=p.seat().z()+2;
    }
    static Map<GuardianMultiArena.Cell,String> cells(Draft d,byte[] geometry){
        try{
            if(!known(d)||geometry==null||geometry.length>2_000_000||!d.geometry().equals(Stage33SoloGuardianEventExporter.sha(geometry)))return Map.of();
            var root=JsonParser.parseString(new String(geometry,StandardCharsets.US_ASCII)).getAsJsonObject();
            for(var element:root.getAsJsonArray("physicalRows")){
                var r=element.getAsJsonObject();String site=r.has("site")?r.get("site").getAsString():"reedglass";if(!site.equals(d.site()))continue;
                var g=r.getAsJsonArray("guardian");if(!d.seat().equals(new GuardianMultiArena.Cell(g.get(0).getAsInt(),g.get(1).getAsInt(),g.get(2).getAsInt())))return Map.of();
                var map=new HashMap<GuardianMultiArena.Cell,String>();
                for(var e:r.getAsJsonArray("witnesses")){var a=e.getAsJsonArray();if(a.size()!=4||map.put(new GuardianMultiArena.Cell(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt()),a.get(3).getAsString())!=null)return Map.of();}
                return map.size()==d.witnesses()?Map.copyOf(map):Map.of();
            }
        }catch(RuntimeException|LinkageError denied){return Map.of();}
        return Map.of();
    }
    private static String block(class_3218 w,GuardianMultiArena.Cell c){
        var chunk=w.method_14178().method_21730(c.x()>>4,c.z()>>4);if(chunk==null)return null;var state=chunk.method_8320(new class_2338(c.x(),c.y(),c.z()));if(!state.method_26227().method_15769())return null;return class_7923.field_41175.method_10221(state.method_26204()).toString();
    }
    static boolean nativeShape(Draft p,byte[] selection,byte[] geometry,class_3218 w,PokemonEntity e){
        try{
            if(!known(p)||!exact(selection)||!Stage33ReturnEventExporter.context(w)||e==null||e.method_37908()!=w||w.method_14190(e.method_5667())!=e||!e.method_5805()||!e.method_24828()||!e.isUncatchable()||e.isBattleClone()||e.isBattling()||e.getBattleId()!=null)return false;
            var mon=e.getPokemon();if(mon==null||mon.getEntity()!=e||mon.getOwnerUUID()!=null||mon.isBattleClone()||mon.getOriginalTrainer()!=null||!"NONE".equals(mon.getOriginalTrainerType().name())||mon.getStoreCoordinates().get()!=null||!inspect(p,mon))return false;
            var cells=cells(p,geometry);if(cells.size()!=p.witnesses()||cells.entrySet().stream().anyMatch(x->!x.getValue().equals(block(w,x.getKey()))))return false;
            var b=e.method_5829();return body(p,e.method_23317(),e.method_23318(),e.method_23321(),b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324);
        }catch(RuntimeException|LinkageError denied){return false;}
    }
}
