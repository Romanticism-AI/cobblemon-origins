package origins.nativeproof;

import com.google.gson.JsonParser;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.nio.charset.StandardCharsets;
import java.io.IOException;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_2338;
import net.minecraft.class_7923;

/** Separate unapproved Rime Watch and Warm Ash starting-realm pair profiles.
 * Broad stock studies do not mount them or modify legacy arena/profile scope.
 * Exact native specimen and dynamic body readback only. */
final class GuardianStage33LowerRealmPairReview {
    static final String STUDY="f19c3754f38ae2d1535230b4366351364dd9375d7b3362a5b1464c9403bb82d4";
    record Profile(String role,String species,int level,String ability,List<GuardianLoadoutSpec.MoveSpec> moves,GuardianMultiArena.Cell seat){
        Profile{moves=List.copyOf(moves);}
    }
    record Draft(String site,String name,String pin,Profile guardian,Profile support,String opening,String basic,String signature,String help,int witnesses){}
    static GuardianLoadoutSpec.MoveSpec m(String id,int pp){return new GuardianLoadoutSpec.MoveSpec(id,pp);}
    static final Draft MORAINE=new Draft("moraine","rime-watch","c61e2b2bd527a75de1f69818c0a40f4fac3d435bdc5f9a4e916f94746250c308",
        new Profile("guardian","cobblemon:swinub",5,"oblivious",List.of(m("tackle",35),m("powdersnow",25),m("odorsleuth",40)),new GuardianMultiArena.Cell(-1772,81,-1056)),
        new Profile("support","cobblemon:snorunt",2,"innerfocus",List.of(m("astonish",15)),new GuardianMultiArena.Cell(-1767,81,-1056)),"odorsleuth","tackle","powdersnow","astonish",139);
    static final Draft CINDERLINE=new Draft("cinderline","warm-ash","a8d15020b1a15d0037e629ce0363b7e38fab8a320351575032c25b7276323abd",
        new Profile("guardian","cobblemon:numel",5,"oblivious",List.of(m("tackle",35),m("ember",25),m("growl",40)),new GuardianMultiArena.Cell(-1695,95,1248)),
        new Profile("support","cobblemon:sandile",2,"moxie",List.of(m("rage",20)),new GuardianMultiArena.Cell(-1695,95,1243)),"growl","tackle","ember","rage",124);
    static boolean known(Draft d){return d==MORAINE||d==CINDERLINE;}
    static boolean exactProfile(Draft draft,byte[] raw){
        try{
            if(!known(draft)||raw==null||raw.length>16384||!draft.pin().equals(Stage33SoloGuardianEventExporter.sha(raw)))return false;
            var d=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();
            if(!draft.site().equals(d.get("site").getAsString())||!STUDY.equals(d.get("candidateProofSha256").getAsString())||
                !GuardianMultiArena.STAGE33_PAIR.manifest().equals(d.get("historicalPairGeometryManifestSha256").getAsString())||
                d.get("approval").getAsBoolean()||d.get("activation").getAsBoolean()||d.get("operatorAuthority").getAsBoolean()||
                !d.get("requiresSeparateApproval").getAsBoolean()||draft.witnesses()!=d.get("rawNativeWitnesses").getAsInt())return false;
            var choice=d.getAsJsonObject("choice");
            if(!draft.opening().equals(choice.get("opening").getAsString())||choice.get("openingTurn").getAsInt()!=1||
                !draft.basic().equals(choice.get("basic").getAsString())||!draft.signature().equals(choice.get("signature").getAsString())||
                choice.get("signatureRhythm").getAsInt()!=4||choice.get("pressureRhythm").getAsInt()!=3||!draft.help().equals(choice.get("support").getAsString()))return false;
            var rows=d.getAsJsonArray("profile");if(rows.size()!=2)return false;
            int i=0;for(var p:List.of(draft.guardian(),draft.support())){
                var r=rows.get(i++).getAsJsonObject();var xyz=r.getAsJsonArray("seat");var moves=r.getAsJsonArray("moves");
                if(!p.role().equals(r.get("role").getAsString())||!p.species().equals(r.get("species").getAsString())||
                    p.level()!=r.get("level").getAsInt()||!p.ability().equals(r.get("ability").getAsString())||xyz.size()!=3||
                    xyz.get(0).getAsInt()!=p.seat().x()||xyz.get(1).getAsInt()!=p.seat().y()||xyz.get(2).getAsInt()!=p.seat().z()||
                    moves.size()!=p.moves().size())return false;
                for(int n=0;n<moves.size();n++){var m=moves.get(n).getAsJsonArray();if(m.size()!=2||!p.moves().get(n).id().equals(m.get(0).getAsString())||p.moves().get(n).pp()!=m.get(1).getAsInt())return false;}
            }
            return true;
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    static boolean known(Profile p){return p==MORAINE.guardian()||p==MORAINE.support()||p==CINDERLINE.guardian()||p==CINDERLINE.support();}
    static boolean shape(Profile p,String species,boolean standard,int level,String ability,GuardianLoadoutObservation.Readiness ready,List<GuardianLoadoutObservation.MoveRead> slots){
        return known(p)&&p.ability().equals(ability)&&GuardianLoadoutObservation.compare(new GuardianLoadoutSpec.Target(p.species(),p.level(),p.moves()),species,standard,level,ready,slots)
            ==GuardianLoadoutObservation.Result.MATCH;
    }
    static boolean inspect(Profile p,Pokemon mon){
        try{
            if(mon==null||mon.getSpecies()==null||mon.getAbility()==null)return false;
            var slots=new ArrayList<GuardianLoadoutObservation.MoveRead>();
            for(var m:mon.getMoveSet().getMovesWithNulls())slots.add(m==null?null:new GuardianLoadoutObservation.MoveRead(m.getName(),m.getCurrentPp(),m.getMaxPp()));
            return shape(p,mon.getSpecies().getResourceIdentifier().toString(),mon.getForm()==mon.getSpecies().getStandardForm(),mon.getLevel(),mon.getAbility().getName(),
                new GuardianLoadoutObservation.Readiness(mon.getCurrentHealth(),mon.getMaxHealth(),mon.getStatus()!=null,!mon.heldItem().method_7960()),slots);
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    static boolean body(Profile p,double x,double y,double z,double x0,double y0,double z0,double x1,double y1,double z1){
        if(!known(p))return false;
        return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)&&Double.isFinite(x0)&&Double.isFinite(y0)&&Double.isFinite(z0)&&
            Double.isFinite(x1)&&Double.isFinite(y1)&&Double.isFinite(z1)&&x0<x1&&y0<y1&&z0<z1&&Math.abs(x-p.seat().x()-.5)<=.35&&
            Math.abs(y-p.seat().y())<=.075&&Math.abs(z-p.seat().z()-.5)<=.35&&x0>=p.seat().x()-1&&x1<=p.seat().x()+2&&
            y0>=p.seat().y()-.075&&y1<=p.seat().y()+3&&z0>=p.seat().z()-1&&z1<=p.seat().z()+2;
    }
    static List<GuardianTactics.Pick> choices(Draft d,Profile p,int turn,int hp,int max,Set<String> legal){
        if(!known(d)||turn<1||hp<1||max<hp||legal==null)return List.of();
        String move;boolean pressed=100L*hp<=35L*max;
        if(p==d.guardian())move=!pressed&&turn==1?d.opening():turn%(pressed?3:4)==0?d.signature():d.basic();
        else if(p==d.support())move=d.help();else return List.of();
        if(!legal.contains(move))return List.of();
        return List.of(new GuardianTactics.Pick(move,p==d.guardian()?"Guardian rhythm":"Support",d.name()+" · "+move,p==d.guardian()?turn-1:turn));
    }
    private static String block(class_3218 w,GuardianMultiArena.Cell c){
        var chunk=w.method_14178().method_21730(c.x()>>4,c.z()>>4);if(chunk==null)return null;
        var state=chunk.method_8320(new class_2338(c.x(),c.y(),c.z()));if(!state.method_26227().method_15769())return null;
        return class_7923.field_41175.method_10221(state.method_26204()).toString();
    }
    private static boolean specimen(class_3218 w,Profile wanted,PokemonEntity e){
        if(e==null||e.method_37908()!=w||w.method_14190(e.method_5667())!=e||!e.method_5805()||!e.method_24828()||
            !e.isUncatchable()||e.isBattleClone()||e.isBattling()||e.getBattleId()!=null)return false;
        var p=e.getPokemon();
        if(p==null||p.getEntity()!=e||p.getOwnerUUID()!=null||p.isBattleClone()||p.getOriginalTrainer()!=null||
            !"NONE".equals(p.getOriginalTrainerType().name())||p.getStoreCoordinates().get()!=null||!inspect(wanted,p))return false;
        var b=e.method_5829();return body(wanted,e.method_23317(),e.method_23318(),e.method_23321(),b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324);
    }
    static boolean nativeShape(Draft d,byte[] profileManifest,byte[] geometryManifest,class_3218 w,PokemonEntity guardian,PokemonEntity support){
        try{
            if(!exactProfile(d,profileManifest)||!Stage33ReturnEventExporter.context(w)||guardian==null||support==null||guardian==support||
                guardian.method_5667().equals(support.method_5667())||guardian.getPokemon()==support.getPokemon()||
                guardian.getPokemon().getUuid().equals(support.getPokemon().getUuid()))return false;
            var r=GuardianMultiArena.stage33Rows(geometryManifest).get(d.site());
            return r!=null&&r.witnesses().size()==d.witnesses()&&r.guardian().equals(d.guardian().seat())&&r.support().equals(d.support().seat())&&
                GuardianMultiArena.witnesses(r,c->block(w,c))&&specimen(w,d.guardian(),guardian)&&specimen(w,d.support(),support);
        }catch(IOException|java.security.NoSuchAlgorithmException|RuntimeException|LinkageError denied){return false;}
    }
}
