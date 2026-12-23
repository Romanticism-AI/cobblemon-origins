package origins.nativeproof;

import com.google.gson.JsonParser;
import java.nio.charset.StandardCharsets;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.util.*;
import java.io.IOException;
import net.minecraft.class_3218;
import net.minecraft.class_2338;
import net.minecraft.class_7923;

/** Separate fairer L3 Reed Current candidate from broad stock-root study.
 * Neither historical 5+5 pair nor canonical L3 sole profile is repinned.
 * Read-only specimen/actual body review; no reservation, authority or mount. */
final class GuardianReedglassCurrentPairReview {
    static final String PIN="1ae6190e737c56d6135de77685550759c3fb5004dbfb7aa3ef36ad18534a38f8";
    static final String STUDY="b4b6ae227b58d8b2d81f69db71e14977df5e4ab5ef20403c6db537a7ac7fc8bf";
    record Profile(String role,String species,int level,String ability,List<GuardianLoadoutSpec.MoveSpec> moves,GuardianMultiArena.Cell seat) {
        Profile{moves=List.copyOf(moves);}
    }
    static final Profile GUARDIAN=new Profile("guardian","cobblemon:poliwag",3,"damp",List.of(new GuardianLoadoutSpec.MoveSpec("bubble",30),
        new GuardianLoadoutSpec.MoveSpec("watersport",15)),new GuardianMultiArena.Cell(1499,69,673));
    static final Profile SUPPORT=new Profile("support","cobblemon:lotad",2,"raindish",List.of(new GuardianLoadoutSpec.MoveSpec("astonish",15)),
        new GuardianMultiArena.Cell(1502,69,668));
    static boolean exactProfile(byte[] raw){
        try{
            if(raw==null||raw.length>16384||!PIN.equals(Stage33SoloGuardianEventExporter.sha(raw)))return false;
            var d=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();
            if(!STUDY.equals(d.get("candidateProofSha256").getAsString())||
                !GuardianMultiArena.STAGE33_REEDGLASS_PAIR.manifest().equals(d.get("historicalPairGeometryManifestSha256").getAsString())||
                d.get("approval").getAsBoolean()||d.get("activation").getAsBoolean()||d.get("operatorAuthority").getAsBoolean()||
                !d.get("requiresSeparateApproval").getAsBoolean())return false;
            var rows=d.getAsJsonArray("profile");if(rows.size()!=2)return false;
            int i=0;for(var p:List.of(GUARDIAN,SUPPORT)){
                var r=rows.get(i++).getAsJsonObject();var xyz=r.getAsJsonArray("seat");var moves=r.getAsJsonArray("moves");
                if(!p.role().equals(r.get("role").getAsString())||!p.species().equals(r.get("species").getAsString())||
                    p.level()!=r.get("level").getAsInt()||!p.ability().equals(r.get("ability").getAsString())||
                    xyz.size()!=3||xyz.get(0).getAsInt()!=p.seat().x()||xyz.get(1).getAsInt()!=p.seat().y()||xyz.get(2).getAsInt()!=p.seat().z()||
                    moves.size()!=p.moves().size())return false;
                for(int n=0;n<moves.size();n++){var m=moves.get(n).getAsJsonArray();if(m.size()!=2||!p.moves().get(n).id().equals(m.get(0).getAsString())||p.moves().get(n).pp()!=m.get(1).getAsInt())return false;}
            }
            return true;
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    static boolean shape(Profile p,String species,boolean standard,int level,String ability,GuardianLoadoutObservation.Readiness ready,List<GuardianLoadoutObservation.MoveRead> slots){
        if((p!=GUARDIAN&&p!=SUPPORT)||!p.ability().equals(ability))return false;
        return GuardianLoadoutObservation.compare(new GuardianLoadoutSpec.Target(p.species(),p.level(),p.moves()),species,standard,level,ready,slots)
            ==GuardianLoadoutObservation.Result.MATCH;
    }
    static boolean inspect(Profile p,Pokemon m){
        try{
            if(m==null||m.getSpecies()==null||m.getAbility()==null)return false;
            var slots=new ArrayList<GuardianLoadoutObservation.MoveRead>();
            for(var x:m.getMoveSet().getMovesWithNulls())slots.add(x==null?null:new GuardianLoadoutObservation.MoveRead(x.getName(),x.getCurrentPp(),x.getMaxPp()));
            return shape(p,m.getSpecies().getResourceIdentifier().toString(),m.getForm()==m.getSpecies().getStandardForm(),m.getLevel(),m.getAbility().getName(),
                new GuardianLoadoutObservation.Readiness(m.getCurrentHealth(),m.getMaxHealth(),m.getStatus()!=null,!m.heldItem().method_7960()),slots);
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    static boolean body(Profile p,double x,double y,double z,double x0,double y0,double z0,double x1,double y1,double z1){
        if(p!=GUARDIAN&&p!=SUPPORT)return false;
        return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)&&Double.isFinite(x0)&&Double.isFinite(y0)&&Double.isFinite(z0)&&
            Double.isFinite(x1)&&Double.isFinite(y1)&&Double.isFinite(z1)&&x0<x1&&y0<y1&&z0<z1&&
            Math.abs(x-p.seat().x()-.5)<=.35&&Math.abs(y-p.seat().y())<=.075&&Math.abs(z-p.seat().z()-.5)<=.35&&
            x0>=p.seat().x()-1&&x1<=p.seat().x()+2&&y0>=p.seat().y()-.075&&y1<=p.seat().y()+3&&z0>=p.seat().z()-1&&z1<=p.seat().z()+2;
    }
    static List<GuardianTactics.Pick> choices(Profile p,int turn,int hp,int max,Set<String> legal){
        if(turn<1||hp<1||max<hp||legal==null)return List.of();
        if(p==GUARDIAN){
            if(turn==1)return legal.contains("watersport")?List.of(new GuardianTactics.Pick("watersport","Current begins","Sluice water scatters",turn-1)):List.of();
            if(legal.contains("bubble"))return List.of(new GuardianTactics.Pick("bubble","Current surge","Bubbles scatter across the channel",turn-1));
        }
        if(p==SUPPORT&&legal.contains("astonish"))return List.of(new GuardianTactics.Pick("astonish","Reed cover","Lotad rises from the bank",turn));
        return List.of();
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
    /** Exact existing physical arena only. Requires explicit future
     * separately signed authority before it could ever enter a roster. */
    static boolean nativeShape(byte[] profileManifest,byte[] geometryManifest,class_3218 w,PokemonEntity guardian,PokemonEntity support){
        try{
            if(!exactProfile(profileManifest)||!Stage33ReturnEventExporter.context(w)||guardian==null||support==null||
                guardian==support||guardian.method_5667().equals(support.method_5667())||guardian.getPokemon()==support.getPokemon()||
                guardian.getPokemon().getUuid().equals(support.getPokemon().getUuid()))return false;
            var row=GuardianMultiArena.stage33ReedglassRows(geometryManifest).get("reedglass");
            return row!=null&&row.guardian().equals(GUARDIAN.seat())&&row.support().equals(SUPPORT.seat())&&
                GuardianMultiArena.witnesses(row,c->block(w,c))&&specimen(w,GUARDIAN,guardian)&&specimen(w,SUPPORT,support);
        }catch(IOException|java.security.NoSuchAlgorithmException|RuntimeException|LinkageError denied){return false;}
    }
}
