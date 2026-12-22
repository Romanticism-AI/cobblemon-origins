package origins.nativeproof;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_2338;
import net.minecraft.class_7923;
/** Exact selected development profile; no host/spawn/dispatch or production authorization. */
final class GuardianStage33LaterSelectionReview {
    static final String PIN="ee966285b6d20f836d5dcadddf54b662158964a1f21cd4f612517b313c651af1";
    record Profile(String species,int level,String ability,List<GuardianLoadoutSpec.MoveSpec> moves,GuardianMultiArena.Cell seat){}
    record Draft(String site,Profile guardian,Profile support,String basic,String signature,String help,String opening,int openingTurn,int rhythm,int pressure,int witnesses){}
    static GuardianLoadoutSpec.MoveSpec m(String id,int pp){return new GuardianLoadoutSpec.MoveSpec(id,pp);}
    static final List<Draft> DRAFTS=List.of(
        new Draft("iceglass",new Profile("cobblemon:snorunt",6,"innerfocus",List.of(m("astonish",15),m("powdersnow",25),m("leer",30)),new GuardianMultiArena.Cell(-1437,125,-1874)),new Profile("cobblemon:swinub",4,"oblivious",List.of(m("tackle",35)),new GuardianMultiArena.Cell(-1433,125,-1872)),"astonish","powdersnow","tackle","leer",1,3,3,114),
        new Draft("fulgar",new Profile("cobblemon:magnemite",7,"magnetpull",List.of(m("tackle",35),m("thundershock",30)),new GuardianMultiArena.Cell(2426,113,227)),new Profile("cobblemon:lotad",3,"raindish",List.of(m("astonish",15)),new GuardianMultiArena.Cell(2426,113,232)),"tackle","thundershock","astonish",null,0,4,3,135),
        new Draft("blackglass",new Profile("cobblemon:rhyhorn",6,"lightningrod",List.of(m("tackle",35),m("smackdown",15),m("tailwhip",30)),new GuardianMultiArena.Cell(-1195,92,1990)),new Profile("cobblemon:numel",2,"oblivious",List.of(m("tackle",35)),new GuardianMultiArena.Cell(-1191,92,1986)),"tackle","smackdown","tackle","tailwhip",1,4,3,140),
        new Draft("whiteout",new Profile("cobblemon:sneasel",10,"innerfocus",List.of(m("scratch",35),m("feintattack",20),m("leer",30)),new GuardianMultiArena.Cell(-611,162,-2253)),new Profile("cobblemon:snorunt",6,"innerfocus",List.of(m("astonish",15)),new GuardianMultiArena.Cell(-606,162,-2250)),"scratch","feintattack","astonish","leer",1,4,3,118),
        new Draft("thunderhead",new Profile("cobblemon:luxray",10,"rivalry",List.of(m("tackle",35),m("thundershock",30),m("charge",20)),new GuardianMultiArena.Cell(1913,138,-918)),new Profile("cobblemon:magnemite",6,"magnetpull",List.of(m("tackle",35)),new GuardianMultiArena.Cell(1912,138,-923)),"tackle","thundershock","tackle","charge",1,4,3,141),
        new Draft("ashencrown",new Profile("cobblemon:camerupt",10,"solidrock",List.of(m("ember",25),m("flameburst",15),m("growl",40)),new GuardianMultiArena.Cell(198,161,2140)),new Profile("cobblemon:numel",5,"oblivious",List.of(m("tackle",35)),new GuardianMultiArena.Cell(194,161,2135)),"ember","flameburst","tackle","growl",1,4,3,127));
    static boolean known(Draft d){return DRAFTS.stream().anyMatch(x->x==d);}
    static boolean known(Profile p){return DRAFTS.stream().anyMatch(x->x.guardian()==p||x.support()==p);}
    static boolean exact(byte[] selection){return selection!=null&&selection.length<65536&&PIN.equals(Stage33SoloGuardianEventExporter.sha(selection));}
    static boolean shape(Profile p,String species,boolean standard,int level,String ability,GuardianLoadoutObservation.Readiness ready,List<GuardianLoadoutObservation.MoveRead> slots){
        return known(p)&&p.ability().equals(ability)&&GuardianLoadoutObservation.compare(new GuardianLoadoutSpec.Target(p.species(),p.level(),p.moves()),species,standard,level,ready,slots)==GuardianLoadoutObservation.Result.MATCH;
    }
    static boolean inspect(Profile p,Pokemon mon){
        try {
            if(mon==null||mon.getSpecies()==null||mon.getAbility()==null)return false;
            var slots=new ArrayList<GuardianLoadoutObservation.MoveRead>();
            for(var m:mon.getMoveSet().getMovesWithNulls())slots.add(m==null?null:new GuardianLoadoutObservation.MoveRead(m.getName(),m.getCurrentPp(),m.getMaxPp()));
            return shape(p,mon.getSpecies().getResourceIdentifier().toString(),mon.getForm()==mon.getSpecies().getStandardForm(),mon.getLevel(),mon.getAbility().getName(),new GuardianLoadoutObservation.Readiness(mon.getCurrentHealth(),mon.getMaxHealth(),mon.getStatus()!=null,!mon.heldItem().method_7960()),slots);
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    static String move(Draft d,Profile p,int turn,int hp,int max,Set<String> legal){
        if(!known(d)||turn<1||hp<1||max<hp||legal==null)return null;
        boolean press=100L*hp<=35L*max;
        String m=p==d.guardian()?(!press&&turn==d.openingTurn()&&d.opening()!=null?d.opening():turn%(press?d.pressure():d.rhythm())==0?d.signature():d.basic()):p==d.support()?d.help():null;
        return m!=null&&legal.contains(m)?m:null;
    }
    static boolean body(Profile p,double x,double y,double z,double x0,double y0,double z0,double x1,double y1,double z1){
        if(!known(p))return false;
        return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)&&Double.isFinite(x0)&&Double.isFinite(y0)&&Double.isFinite(z0)&&Double.isFinite(x1)&&Double.isFinite(y1)&&Double.isFinite(z1)&&x0<x1&&y0<y1&&z0<z1&&Math.abs(x-p.seat().x()-.5)<=.35&&Math.abs(y-p.seat().y())<=.075&&Math.abs(z-p.seat().z()-.5)<=.35&&x0>=p.seat().x()-1&&x1<=p.seat().x()+2&&y0>=p.seat().y()-.075&&y1<=p.seat().y()+3&&z0>=p.seat().z()-1&&z1<=p.seat().z()+2;
    }
    private static String block(class_3218 w,GuardianMultiArena.Cell c){
        var chunk=w.method_14178().method_21730(c.x()>>4,c.z()>>4);if(chunk==null)return null;
        var state=chunk.method_8320(new class_2338(c.x(),c.y(),c.z()));if(!state.method_26227().method_15771())return null;
        return class_7923.field_41175.method_10221(state.method_26204()).toString();
    }
    private static boolean specimen(class_3218 w,Profile p,PokemonEntity e){
        if(e==null||e.method_37908()!=w||w.method_14190(e.method_5667())!=e||!e.method_5805()||!e.method_24828()||!e.isUncatchable()||e.isBattleClone()||e.isBattling()||e.getBattleId()!=null)return false;
        var mon=e.getPokemon();if(mon==null||mon.getEntity()!=e||mon.getOwnerUUID()!=null||mon.isBattleClone()||mon.getOriginalTrainer()!=null||!"NONE".equals(mon.getOriginalTrainerType().name())||mon.getStoreCoordinates().get()!=null||!inspect(p,mon))return false;
        var b=e.method_5829();return body(p,e.method_23317(),e.method_23318(),e.method_23321(),b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324);
    }
    static boolean nativeShape(Draft d,byte[] selection,byte[] geometryManifest,class_3218 w,PokemonEntity guardian,PokemonEntity support){
        try{
            if(!known(d)||!exact(selection)||!Stage33ReturnEventExporter.context(w)||guardian==null||support==null||guardian==support||guardian.method_5667().equals(support.method_5667())||guardian.getPokemon()==support.getPokemon()||guardian.getPokemon().getUuid().equals(support.getPokemon().getUuid()))return false;
            var r=GuardianMultiArena.stage33Rows(geometryManifest).get(d.site());
            return r!=null&&r.witnesses().size()==d.witnesses()&&r.guardian().equals(d.guardian().seat())&&r.support().equals(d.support().seat())&&GuardianMultiArena.witnesses(r,c->block(w,c))&&specimen(w,d.guardian(),guardian)&&specimen(w,d.support(),support);
        }catch(java.io.IOException|java.security.NoSuchAlgorithmException|RuntimeException|LinkageError denied){return false;}
    }
}
