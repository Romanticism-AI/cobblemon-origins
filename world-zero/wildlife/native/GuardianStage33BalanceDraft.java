package origins.nativeproof;

import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.PokemonBattleActor;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.util.*;

/** Separate provisional native stock profile/choice review. Never repins
 * GuardianLoadoutSpec, creates a Pokémon, authorizes a site or sends actions. */
final class GuardianStage33BalanceDraft {
    record Move(String id,int pp){}
    enum Mode { STOCK_SOLO,PAIR_GUARDIAN,PAIR_SUPPORT,OPTIONAL_REPEAT_GUARDIAN }
    enum Phase { OPENING,BASIC,SIGNATURE,SUPPORT }
    record Profile(String id,String site,Mode mode,String species,int level,String ability,List<Move> moves,
                   String basic,String signature,String opening,int steadyRhythm,int pressureRhythm){}
    static final Profile REEDGLASS=new Profile("reedglass-poliwag-l3-damp-opening","reedglass",Mode.STOCK_SOLO,"cobblemon:poliwag",3,"damp",
        List.of(new Move("bubble",30),new Move("watersport",15)),"bubble","bubble","watersport",1,1);
    static final Profile FULGAR=new Profile("fulgar-magnemite-l7-stock","fulgar",Mode.PAIR_GUARDIAN,"cobblemon:magnemite",7,"magnetpull",
        List.of(new Move("tackle",35),new Move("thundershock",30)),"tackle","thundershock",null,4,3);
    static final Profile FULGAR_SUPPORT=new Profile("fulgar-poliwag-l4-stock","fulgar",Mode.PAIR_SUPPORT,"cobblemon:poliwag",4,"waterabsorb",
        List.of(new Move("watergun",25)),"watergun","watergun",null,1,1);
    static final Profile FULGAR_OPTIONAL=new Profile("fulgar-magnemite-l8-optional-repeat","fulgar",Mode.OPTIONAL_REPEAT_GUARDIAN,"cobblemon:magnemite",8,"magnetpull",
        List.of(new Move("tackle",35),new Move("thundershock",30)),"tackle","thundershock",null,4,3);
    static final Profile MORAINE=new Profile("moraine-swinub-l5-powder-snow","moraine",Mode.PAIR_GUARDIAN,"cobblemon:swinub",5,"oblivious",
        List.of(new Move("tackle",35),new Move("powdersnow",25),new Move("odorsleuth",40)),"tackle","powdersnow","odorsleuth",4,3);
    static final Profile MORAINE_SUPPORT=new Profile("moraine-swinub-l3-support","moraine",Mode.PAIR_SUPPORT,"cobblemon:swinub",3,"oblivious",
        List.of(new Move("tackle",35)),"tackle","tackle",null,1,1);
    static final Profile CINDERLINE=new Profile("cinderline-numel-l5-ember","cinderline",Mode.PAIR_GUARDIAN,"cobblemon:numel",5,"oblivious",
        List.of(new Move("tackle",35),new Move("ember",25),new Move("growl",40)),"tackle","ember","growl",4,3);
    static final Profile CINDERLINE_SUPPORT=new Profile("cinderline-numel-l3-support","cinderline",Mode.PAIR_SUPPORT,"cobblemon:numel",3,"oblivious",
        List.of(new Move("tackle",35)),"tackle","tackle",null,1,1);
    static final Profile ICEGLASS=new Profile("iceglass-snorunt-l6-powder-snow","iceglass",Mode.PAIR_GUARDIAN,"cobblemon:snorunt",6,"innerfocus",
        List.of(new Move("astonish",15),new Move("powdersnow",25),new Move("leer",30)),"astonish","powdersnow","leer",3,3);
    static final Profile ICEGLASS_SUPPORT=new Profile("iceglass-swinub-l4-support","iceglass",Mode.PAIR_SUPPORT,"cobblemon:swinub",4,"oblivious",
        List.of(new Move("tackle",35)),"tackle","tackle",null,1,1);
    static final Profile BLACKGLASS=new Profile("blackglass-rhyhorn-l6-smack-down","blackglass",Mode.PAIR_GUARDIAN,"cobblemon:rhyhorn",6,"lightningrod",
        List.of(new Move("tackle",35),new Move("smackdown",15),new Move("tailwhip",30)),"tackle","smackdown","tailwhip",4,3);
    static final Profile BLACKGLASS_SUPPORT=new Profile("blackglass-numel-l4-support","blackglass",Mode.PAIR_SUPPORT,"cobblemon:numel",4,"oblivious",
        List.of(new Move("tackle",35)),"tackle","tackle",null,1,1);
    static final Profile WHITEOUT=new Profile("whiteout-sneasel-l10-feint-attack","whiteout",Mode.PAIR_GUARDIAN,"cobblemon:sneasel",10,"innerfocus",
        List.of(new Move("scratch",35),new Move("feintattack",20),new Move("leer",30)),"scratch","feintattack","leer",3,2);
    static final Profile WHITEOUT_SUPPORT=new Profile("whiteout-snorunt-l8-support","whiteout",Mode.PAIR_SUPPORT,"cobblemon:snorunt",8,"innerfocus",
        List.of(new Move("astonish",15)),"astonish","astonish",null,1,1);
    static final Profile THUNDERHEAD=new Profile("thunderhead-luxray-l10-live-charge","thunderhead",Mode.PAIR_GUARDIAN,"cobblemon:luxray",10,"rivalry",
        List.of(new Move("tackle",35),new Move("thundershock",30),new Move("charge",20)),"tackle","thundershock","charge",3,2);
    static final Profile THUNDERHEAD_SUPPORT=new Profile("thunderhead-magnemite-l8-support","thunderhead",Mode.PAIR_SUPPORT,"cobblemon:magnemite",8,"magnetpull",
        List.of(new Move("tackle",35)),"tackle","tackle",null,1,1);
    static final Profile ASHENCROWN=new Profile("ashencrown-camerupt-l10-flame-burst","ashencrown",Mode.PAIR_GUARDIAN,"cobblemon:camerupt",10,"solidrock",
        List.of(new Move("ember",25),new Move("flameburst",15),new Move("growl",40)),"ember","flameburst","growl",4,3);
    static final Profile ASHENCROWN_SUPPORT=new Profile("ashencrown-numel-l5-support","ashencrown",Mode.PAIR_SUPPORT,"cobblemon:numel",5,"oblivious",
        List.of(new Move("tackle",35)),"tackle","tackle",null,1,1);
    private static final List<Profile> PROFILES=List.of(REEDGLASS,FULGAR,FULGAR_SUPPORT,FULGAR_OPTIONAL,
        MORAINE,MORAINE_SUPPORT,CINDERLINE,CINDERLINE_SUPPORT,ICEGLASS,ICEGLASS_SUPPORT,BLACKGLASS,BLACKGLASS_SUPPORT,
        WHITEOUT,WHITEOUT_SUPPORT,THUNDERHEAD,THUNDERHEAD_SUPPORT,ASHENCROWN,ASHENCROWN_SUPPORT);
    static List<Profile> profiles(){return PROFILES;}

    static Profile profile(String id){return PROFILES.stream().filter(p->p.id().equals(id)).findFirst().orElse(null);}
    static boolean shape(Profile p,String species,boolean standard,int level,String ability,
                         GuardianLoadoutObservation.Readiness hp,List<GuardianLoadoutObservation.MoveRead> moves){
        if(p==null||!PROFILES.contains(p)||!p.species().equals(species)||!standard||p.level()!=level||!p.ability().equals(ability)||hp==null||
            hp.maximumHp()<1||hp.currentHp()!=hp.maximumHp()||hp.hasPersistentStatus()||hp.hasHeldItem()||moves==null||moves.size()!=4)return false;
        for(int i=0;i<4;i++){
            var m=moves.get(i);
            if(i>=p.moves().size()){if(m!=null)return false;}
            else{var exact=p.moves().get(i);if(m==null||!exact.id().equals(m.id())||exact.pp()!=m.pp()||exact.pp()!=m.maxPp())return false;}
        }
        return true;
    }
    static boolean inspect(Profile p,Pokemon mon){
        try{
            if(mon==null||p==null)return false;
            var species=mon.getSpecies();var slots=new ArrayList<GuardianLoadoutObservation.MoveRead>();
            for(var m:mon.getMoveSet().getMovesWithNulls())slots.add(m==null?null:new GuardianLoadoutObservation.MoveRead(m.getName(),m.getCurrentPp(),m.getMaxPp()));
            return shape(p,species.getResourceIdentifier().toString(),mon.getForm()==species.getStandardForm(),mon.getLevel(),mon.getAbility().getName(),
                new GuardianLoadoutObservation.Readiness(mon.getCurrentHealth(),mon.getMaxHealth(),mon.getStatus()!=null,!mon.heldItem().method_7960()),slots);
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    record Intent(String move,Phase phase,int turn,int targetOffset) {}
    static final class Rotation {
        private final Profile profile;
        private int signatureOrdinal,basicOrdinal,last;
        private Intent pending;
        private Rotation(Profile p,String run){profile=p;signatureOrdinal=Integer.parseInt(run.substring(31),16)&1;}
        static Optional<Rotation> reviewOnly(boolean explicit,Map<String,String> scope,Profile p,String run){
            if(!explicit||!Stage33NativeEventSpool.exactScope(scope)||!Stage33NativeEventSpool.id(run)||p==null||!PROFILES.contains(p))return Optional.empty();
            return Optional.of(new Rotation(p,run));
        }
        Optional<Intent> next(int turn,int hp,int max,Set<String> legal){
            if(turn<=last||turn<1||hp<1||max<hp||legal==null||pending!=null)return Optional.empty();
            var options=new LinkedHashMap<String,Phase>();
            if(profile.mode()==Mode.PAIR_SUPPORT){options.put(profile.basic(),Phase.SUPPORT);}
            else{
                boolean pressured=100L*hp<=35L*max;
                if(turn==1&&!pressured&&profile.opening()!=null)options.put(profile.opening(),Phase.OPENING);
                boolean signature=turn%(pressured?profile.pressureRhythm():profile.steadyRhythm())==0;
                if(signature){options.putIfAbsent(profile.signature(),Phase.SIGNATURE);options.putIfAbsent(profile.basic(),Phase.BASIC);}
                else{options.putIfAbsent(profile.basic(),Phase.BASIC);options.putIfAbsent(profile.signature(),Phase.SIGNATURE);}
            }
            for(var e:options.entrySet()){
                if(!legal.contains(e.getKey())||profile.moves().stream().noneMatch(m->m.id().equals(e.getKey())))continue;
                int offset=switch(e.getValue()){case SIGNATURE->signatureOrdinal;case BASIC->basicOrdinal;case SUPPORT->turn;case OPENING->0;};
                return Optional.of(pending=new Intent(e.getKey(),e.getValue(),turn,offset));
            }
            return Optional.empty();
        }
        /** Review-state only. Future host must tie this to its exact accepted native choice. */
        boolean accept(Intent e){
            if(e==null||pending!=e||e.turn()<=last)return false;
            if(e.phase()==Phase.SIGNATURE)signatureOrdinal++;
            if(e.phase()==Phase.BASIC)basicOrdinal++;
            last=e.turn();pending=null;return true;
        }
        boolean refuse(Intent e){if(e==null||pending!=e)return false;pending=null;return true;}
        Optional<MoveActionResponse> nativePreview(Intent e,ActiveBattlePokemon active,ShowdownMoveset moves){
            try{
                if(e==null||e!=pending||active==null||moves==null||moves.hasActiveGimmick()||!active.isAlive()||
                    !(active.getActor() instanceof PokemonBattleActor actor)||actor.getPokemon()!=active.getBattlePokemon())return Optional.empty();
                var battle=active.getBattle();if(battle==null||battle.getEnded()||!battle.isPvW()||BattleRegistry.getBattle(battle.getBattleId())!=battle)return Optional.empty();
                var original=actor.getPokemon().getOriginalPokemon();
                if(original==null||actor.getEntity()==null||actor.getEntity().getPokemon()!=original||!actor.getEntity().isUncatchable()||actor.getEntity().isBattleClone()||
                    original.getOwnerUUID()!=null||original.isBattleClone()||original.getStoreCoordinates().get()!=null||
                    !profile.species().equals(original.getSpecies().getResourceIdentifier().toString())||
                    profile.level()!=original.getLevel()||!profile.ability().equals(original.getAbility().getName())||original.getForm()!=original.getSpecies().getStandardForm())return Optional.empty();
                int published=battle.getTurn();if(e.turn()!=published&&(published==Integer.MAX_VALUE||e.turn()!=published+1))return Optional.empty();
                var options=moves.getMoves().stream().filter(m->e.move().equals(m.getId())&&m.canBeUsed()&&!m.getDisabled()&&m.getPp()>0).toList();
                if(options.size()!=1)return Optional.empty();
                var move=options.getFirst();var target=move.getTarget();String pnx=null;
                if(Set.of(MoveTarget.normal,MoveTarget.any,MoveTarget.adjacentFoe).contains(target)){
                    var nativeTargets=move.getTargets(active);if(nativeTargets==null)return Optional.empty();
                    var foes=nativeTargets.stream().filter(t->t instanceof ActiveBattlePokemon a&&a.isAlive()&&!active.isAllied(t)&&t.hasPokemon()&&t.getPNX()!=null)
                        .map(Targetable::getPNX).distinct().sorted().toList();
                    if(foes.isEmpty())return Optional.empty();pnx=foes.get(Math.floorMod(e.targetOffset(),foes.size()));
                }else if(!Set.of(MoveTarget.allAdjacent,MoveTarget.allAdjacentFoes,MoveTarget.all,MoveTarget.foeSide,MoveTarget.self).contains(target))return Optional.empty();
                var response=new MoveActionResponse(e.move(),pnx,null);
                return response.isValid(active,moves,false)?Optional.of(response):Optional.empty();
            }catch(RuntimeException|LinkageError denied){return Optional.empty();}
        }
    }
}
