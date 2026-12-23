package origins.partybond.root;

import java.util.IdentityHashMap;
import java.util.HashSet;
import java.util.UUID;

/** Private exact accepted server action scheduler. It is not an input/authentication issuer. */
final class PrivateCombatInputScheduler {
    enum Role { WARRIOR, HUNTER, ROGUE, MAGE, PRIEST, GUARDIAN_RESERVED, GUARDIAN }
    enum Skill {
        SUCKER_PUNCH("F006",Role.ROGUE,0), WICKLIGHT("F014",Role.MAGE,6), ASTONISH("F015",Role.ROGUE,0),
        SHELL_GUARD("F016",Role.WARRIOR,0), TIDE_SLIDE("F017",Role.HUNTER,7), RALTS_WARD("F018",Role.PRIEST,6),
        BRAVE_STANCE("F019",Role.WARRIOR,0), DIVING_RESCUE("F020",Role.PRIEST,7), SPIKE_VOLLEY("F021",Role.HUNTER,7), SHADOW_OUT("F022",Role.ROGUE,4), SILK_LINE("F023",Role.MAGE,7), SNOW_HOLLOW("F024",Role.MAGE,8), WISH("F029",Role.PRIEST,8), ICE_BEAM("F030",Role.MAGE,9), ICE_BEAM_NOZZLE("F030",Role.MAGE,6), SUPERSONIC("F032",Role.HUNTER,4), ECHO_LOCK("F032",Role.HUNTER,8), IRON_BRACE("F033",Role.GUARDIAN_RESERVED,3), POSITIVE_CHARGE("F034",Role.MAGE,5), NEGATIVE_CHARGE("F034",Role.MAGE,5), FIELD_BREAK("F034",Role.MAGE,11), DEWBUD_MEND("F035",Role.PRIEST,5), SEED_SHOT("F036",Role.MAGE,5), HARVEST("F036",Role.MAGE,11), STRING_SHOT("F037",Role.HUNTER,5), THREAD_REEL("F037",Role.HUNTER,8), SOOTHE_WIND("F038",Role.PRIEST,7), PRESSURE_VENT("F039",Role.WARRIOR,9), DRAIN_PUNCH("F039",Role.WARRIOR,6), LOW_SWEEP("F039",Role.WARRIOR,5), DRIFTLINE("F040",Role.HUNTER,7), RETURN_LANE("F040",Role.HUNTER,7), RALLY_CHIRP("F042",Role.HUNTER,4), GALE_PECK("F042",Role.HUNTER,4), CLOSING_PASS("F042",Role.HUNTER,8), FOG_LENS("F043",Role.MAGE,8), GASTLY_NIGHT_SHADE("F043",Role.MAGE,6), FOGFOLD("F043",Role.MAGE,11), CLING_THREAD("F044",Role.ROGUE,4), VOLT_TAP("F044",Role.ROGUE,6), LILY_FLOAT("F045",Role.PRIEST,7), LEAF_RILL("F045",Role.PRIEST,6), POND_RETURN("F045",Role.PRIEST,8), MACHOP_FOCUS("F046",Role.WARRIOR,5), MACHOP_LOW_KICK("F046",Role.WARRIOR,5), GUARDBREAKER("F046",Role.WARRIOR,7), POLAR_PIN("F047",Role.MAGE,5), MAGNEMITE_THUNDER_SHOCK("F047",Role.MAGE,5), FLUX_BRIDGE("F047",Role.MAGE,10), COTTON_SPORE("F048",Role.PRIEST,6), WOOL_DRESSING("F048",Role.PRIEST,4), NIGHT_POWDER("F049",Role.MAGE,6), ODDISH_ABSORB("F049",Role.MAGE,5), ACID_VEIL("F049",Role.MAGE,7), SPARK_SHOT("F050",Role.MAGE,4), PICHU_NUZZLE("F050",Role.MAGE,3), SHORTOUT("F050",Role.MAGE,8), RIOLU_FORCE_PALM("F051",Role.WARRIOR,3), VACUUM_WAVE("F051",Role.WARRIOR,5), AURA_HAMMER("F051",Role.WARRIOR,8), ROOKIDEE_PECK("F052",Role.WARRIOR,0), FEATHER_RUSH("F052",Role.WARRIOR,9), POWER_TRIP("F052",Role.WARRIOR,7), FEATHER_STAKE("F053",Role.HUNTER,6), ROWLET_LEAF_DART("F053",Role.HUNTER,5), FAN_OF_LEAVES("F053",Role.HUNTER,7), RETURN_QUILL("F053",Role.HUNTER,9), CROSS_CUT("F054",Role.ROGUE,0), COUNTER_CUT("F054",Role.ROGUE,3), CARVE_ARC("F054",Role.ROGUE,10), SIGNAL_FLASH("F056",Role.ROGUE,3), SPARK_RAKE("F056",Role.ROGUE,3), PURSUIT_CURRENT("F056",Role.ROGUE,7), STUN_SPORE("F057",Role.PRIEST,5), SPORE_BED("F057",Role.PRIEST,6), PSYSHOCK("F058",Role.MAGE,5), CELL_SPLIT("F058",Role.MAGE,6), VISCOUS_LENS("F058",Role.MAGE,4), PRESSURE_COLLAPSE("F058",Role.MAGE,9), SCREE_PECK("F059",Role.HUNTER,4), FEATHER_WAKE("F059",Role.HUNTER,5), TALON_HALT("F059",Role.HUNTER,2), TERRITORY_SWEEP("F059",Role.HUNTER,8), RECLAIM_SHOT("F059",Role.HUNTER,9), TWIN_TAIL_CUT("F060",Role.ROGUE,7), GUARDIAN_RAZOR_LEAF("F061",Role.GUARDIAN_RESERVED,4), WEEDLE_POISON_STING("F062",Role.ROGUE,3), VENOM_SILK_SLASH("F062",Role.ROGUE,4), SPLIT_DOSE("F062",Role.ROGUE,5), PINPOINT_VENOM("F062",Role.ROGUE,7), DRAGON_CLAW("F063",Role.WARRIOR,5), ROCK_FURROW("F063",Role.WARRIOR,7), NOTCHED_CLEAVE("F063",Role.WARRIOR,11), CLIFF_RAM_STRIKE("F064",Role.WARRIOR,6), CHARMANDER_EMBER_BASE("F065",Role.MAGE,5), CHARMANDER_EMBER_HOT("F065",Role.MAGE,8), CHARMANDER_FIRELINE_BASE("F065",Role.MAGE,7), CHARMANDER_FIRELINE_HOT("F065",Role.MAGE,10), CHARMANDER_HEAT_VENT("F065",Role.MAGE,4), CHARMANDER_TAILFLARE("F065",Role.MAGE,11), CHERUBI_FRUIT_MEND("F066",Role.PRIEST,4), CYNDAQUIL_EMBER_QUILLS("F067",Role.ROGUE,3), DEINO_PROBE_BASE("F068",Role.WARRIOR,7), DEINO_PROBE_READ("F068",Role.WARRIOR,4), DEINO_CLAMP_BASE("F068",Role.WARRIOR,11), DEINO_CLAMP_READ("F068",Role.WARRIOR,8), GUARDIAN_RUBBLE_FAN("F069",Role.GUARDIAN_RESERVED,8), EKANS_NEEDLE_FANG("F070",Role.ROGUE,4), EKANS_CONSTRICT("F070",Role.ROGUE,8), EKANS_VENOM_TURN("F070",Role.ROGUE,5), FUECOCO_SPARK_SYLLABLE("F071",Role.MAGE,5), ANSWERING_ARC("F071",Role.MAGE,8), SCALDING_REST("F071",Role.MAGE,6), FURNACE_CHORUS("F071",Role.MAGE,13),
        PIPLUP_BUBBLE("F017",Role.HUNTER,5),PIPLUP_PECK("F017",Role.HUNTER,6),PIPLUP_BREAKER("F017",Role.HUNTER,9),PIPLUP_BRINE("F017",Role.HUNTER,10),
        LITWICK_EMBER("F014",Role.MAGE,5),LITWICK_WISP("F014",Role.MAGE,0),LITWICK_HEX("F014",Role.MAGE,7),LITWICK_SNUFF("F014",Role.MAGE,9),
        ZORUA_TRAIL("F031",Role.ROGUE,6),ZORUA_WRONG_SIDE("F031",Role.ROGUE,4),ZORUA_NIGHT_SLASH("F031",Role.ROGUE,4),ZORUA_SHADOW_SWIPE("F031",Role.ROGUE,5),ZORUA_REVERSAL("F031",Role.ROGUE,8),
        SWINUB_SCENT("F028",Role.HUNTER,5),SWINUB_PROBE("F028",Role.HUNTER,6),SWINUB_POWDER("F028",Role.HUNTER,6),SWINUB_SPEAR("F028",Role.HUNTER,10),SWINUB_TRAIL("F028",Role.HUNTER,7),
        STARLY_GUST("F027",Role.HUNTER,5),STARLY_DIVE("F027",Role.HUNTER,6),STARLY_RHYTHM("F027",Role.HUNTER,7),STARLY_CROSSFIRE("F027",Role.HUNTER,9),STARLY_HORIZON("F027",Role.HUNTER,9),
        SOUTH_CHOMP("F72",Role.ROGUE,5),
        SOUTH_SCENT_SHOT("F73",Role.HUNTER,5),
        SOUTH_WATCHFIRE_STEP("F73",Role.HUNTER,2),
        SOUTH_CAUTERIZING_SHOT("F73",Role.HUNTER,9),
        SOUTH_PEBBLE_TAP("F74",Role.PRIEST,4),
        SOUTH_CALL_QUARRY("F75",Role.HUNTER,6),
        SOUTH_PACK_BOLT("F75",Role.HUNTER,4),
        SOUTH_GRAVEL_FIST("F76",Role.WARRIOR,5),
        SOUTH_SALT_FLICK("F77",Role.PRIEST,5),
        SOUTH_KILN_SHOT("F78",Role.MAGE,5),
        SOUTH_LEAF_DART("F79",Role.PRIEST,5),
        SOUTH_CINDER_SHOT("F80",Role.HUNTER,6),
        SOUTH_FLAME_WHEEL("F80",Role.HUNTER,7),
        SOUTH_BLAZE_RUN("F80",Role.HUNTER,11),
        SOUTH_FLAME_CHARGE("F84",Role.WARRIOR,9),
        SOUTH_HEARTH_STANCE("F84",Role.WARRIOR,6),
        SOUTH_FLAME_FEINT("F86",Role.MAGE,6),
        SOUTH_SANDILE_BITE("F82",Role.ROGUE,5),
        SOUTH_ASSURANCE("F82",Role.ROGUE,8),
        SOUTH_TORCHIC_PECK("F84",Role.WARRIOR,5),
        SOUTH_POLIWAG_POUND("F88",Role.WARRIOR,5),
        SOUTH_WATER_GUN("F88",Role.WARRIOR,6),
        SOUTH_SAND_SPIT("F85",Role.HUNTER,5),
        SOUTH_VULPIX_EMBER("F86",Role.MAGE,5),
        SOUTH_LEECH_LIFE("F87",Role.PRIEST,6),
        SOUTH_POLLEN_HOSTILE("F87",Role.PRIEST,7),
        SOUTH_MUD_SLAP("F90",Role.ROGUE,5),
        SOUTH_DIGLETT_SCRATCH("F90",Role.ROGUE,5),
        SOUTH_DUST_BANK("F72",Role.ROGUE,6),
        SOUTH_GIBLE_CROSSCUT("F72",Role.ROGUE,9),
        SOUTH_TRAIL_SWEEP("F73",Role.HUNTER,7),
        SOUTH_KEEPER_VOLLEY("F73",Role.HUNTER,10),
        SOUTH_DUSK_PEN("F75",Role.HUNTER,8),
        SOUTH_GATHERING_VOICE("F75",Role.HUNTER,10),
        SOUTH_FENCE_FLARE("F75",Role.HUNTER,7),
        SOUTH_DIRT_BRACE("F76",Role.WARRIOR,13),
        SOUTH_ROCK_MAUL("F76",Role.WARRIOR,11),
        SOUTH_SCREE_BELLOW("F76",Role.WARRIOR,7),
        SOUTH_MOUNTAIN_BREAK("F76",Role.WARRIOR,15),
        SOUTH_RINSE_STONE("F77",Role.PRIEST,6),
        SOUTH_WHITE_SEAL("F77",Role.PRIEST,11),
        SOUTH_GRAIN_CIRCLE("F77",Role.PRIEST,9),
        SOUTH_SUNLIT_REMEDY("F79",Role.PRIEST,10),
        SOUTH_SPROUT_STEP("F79",Role.PRIEST,6),
        SOUTH_POLLEN_ALLY("F87",Role.PRIEST,7),
        SOUTH_STERILE_MYCELIUM("F87",Role.PRIEST,11),
        SOUTH_MAGMA_PIN("F78",Role.MAGE,7),
        SOUTH_PRESSURE_CHECK("F78",Role.MAGE,12),
        SOUTH_PRESSURE_RELEASE("F78",Role.MAGE,14),
        SOUTH_STEAM_LEAK("F78",Role.MAGE,8),
        SOUTH_AROMATIC_GUARD("F79",Role.PRIEST,7),
        SOUTH_SUNLEAF_INFUSION("F79",Role.PRIEST,12),
        SOUTH_HOOF_SPARK("F80",Role.HUNTER,8),
        SOUTH_TRAIL_GATE("F80",Role.HUNTER,8),
        SOUTH_CROSSING_BITE("F82",Role.ROGUE,10),
        SOUTH_DUNE_SIDESTEP("F82",Role.ROGUE,5),
        SOUTH_SAND_ATTACK("F82",Role.ROGUE,7),
        SOUTH_CONFUSE_RAY("F86",Role.MAGE,8),
        SOUTH_SLIPSTREAM_STEP("F88",Role.WARRIOR,4),
        SOUTH_RETREAT_LINE("F85",Role.HUNTER,5),
        SOUTH_EMBER_SALVO("F84",Role.WARRIOR,8),
        SOUTH_HEARTH_KICK("F84",Role.WARRIOR,11),
        SOUTH_BUBBLE_RING("F88",Role.WARRIOR,9),
        SOUTH_EDDY_RUSH("F88",Role.WARRIOR,11),
        SOUTH_PIT_MARKER("F85",Role.HUNTER,7),
        SOUTH_JAW_SIGNAL("F85",Role.HUNTER,8),
        SOUTH_SAND_TOMB("F85",Role.HUNTER,11),
        SOUTH_BRUSHFIRE("F86",Role.MAGE,7),
        SOUTH_FOXFIRE("F86",Role.MAGE,12),
        SOUTH_SPORE_PATCH("F87",Role.PRIEST,8),
        SOUTH_FUNGAL_BLOOM("F87",Role.PRIEST,13),
        SOUTH_RIFT_SCRATCH("F90",Role.ROGUE,8),
        SOUTH_AFTERCUT("F90",Role.ROGUE,9),
        SOUTH_FISSURE_LINE("F72",Role.ROGUE,7),
        SOUTH_EDGE_LEAP("F72",Role.ROGUE,5),
        SOUTH_PATCH_UP("F74",Role.PRIEST,7),
        SOUTH_TRIAGE_WRAP("F74",Role.PRIEST,8),
        SOUTH_POCKET_RECOVERY("F74",Role.PRIEST,12),
        SOUTH_TRAVEL_CARE("F74",Role.PRIEST,6),
        SOUTH_BRINE_DRAW("F77",Role.PRIEST,8),
        SOUTH_BURROW_SLIP("F90",Role.ROGUE,6),
        CORRECTED_TURTWIG_RAZOR_LEAF("F061",Role.GUARDIAN,4),CORRECTED_DWEBBLE_RUBBLE_FAN("F069",Role.GUARDIAN,8),
        CORRECTED_DUSKULL_GAZE("F041",Role.GUARDIAN,5),CORRECTED_DUSKULL_GRAVE("F041",Role.GUARDIAN,9),
        CORRECTED_THREAD_GUARD("F055",Role.GUARDIAN,4),CORRECTED_ARON_IRON_BRACE("F033",Role.GUARDIAN,3),CORRECTED_HOOTHOOT_DREAM_EATER("F013",Role.HUNTER,6),CORRECTED_PIDGEY_QUICK_ATTACK("F004",Role.HUNTER,4),CORRECTED_ABRA_TELEPORT("F007",Role.MAGE,10);
        boolean southern(){return name().startsWith("SOUTH_");}
        boolean northernNative(){return name().startsWith("STARLY_")||name().startsWith("SWINUB_")||name().startsWith("ZORUA_")||name().startsWith("LITWICK_")||name().startsWith("PIPLUP_");}
        boolean background(){return this==SOUTH_FISSURE_LINE||this==SOUTH_POCKET_RECOVERY||this==SOUTH_GRAIN_CIRCLE||this==SOUTH_DUSK_PEN||this==SOUTH_MAGMA_PIN||this==SOUTH_STEAM_LEAK||this==SOUTH_TRAIL_GATE||this==SOUTH_PIT_MARKER||this==SOUTH_BRUSHFIRE||this==SOUTH_FOXFIRE||this==SOUTH_SPORE_PATCH;}
        final String family;final Role role;final int windup;
        Skill(String f,Role r,int w){family=f;role=r;windup=w;}
    }
    enum Direction { NONE, LEFT, RIGHT, BACK }
    enum Phase { START, FINISH, PULSE, DELIVERY }
    enum Effect { STARTED, MORE_PULSES, DELAYED, HIT_WITH_RETURN, MARKED, ARMED_BACKGROUND, CLOSED_POLICY, CONSUMED, APPLIED, NO_CHANGE, REFUSED, UNKNOWN }
    enum State { OFF, INVALID, BUSY, REPLAY, STALE, WAIT, EXPIRED, STAGED, STARTED, PULSING, DELAYED, HIT_WITH_RETURN, MARKED, ARMED_BACKGROUND, CLOSED_POLICY, CONSUMED, APPLIED, NO_CHANGE, REFUSED, UNKNOWN }
    record Scope(Object server,Object world,Object actor,Object connection,Object session,Object life,Object profile,
                 Object room,Object bond,UUID account,UUID specimen,String family,Role role,Object affinity){
        boolean valid(){return server!=null&&world!=null&&actor!=null&&connection!=null&&session!=null&&life!=null&&profile!=null&&room!=null
            &&bond!=null&&real(account)&&real(specimen)&&family!=null&&role!=null&&affinity!=null;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&server==s.server&&world==s.world&&actor==s.actor&&connection==s.connection
            &&session==s.session&&life==s.life&&profile==s.profile&&room==s.room&&bond==s.bond&&account.equals(s.account)
            &&specimen.equals(s.specimen)&&family.equals(s.family)&&role==s.role&&affinity==s.affinity;}
    }
    record Request(UUID id,Object nativeAcceptedEvent,Skill skill,Direction direction){
        boolean valid(Scope s){return real(id)&&nativeAcceptedEvent!=null&&skill!=null&&direction!=null&&s!=null&&s.valid()
            &&java.util.Objects.equals(CorrectedCombatRoster.canonical(skill.family),CorrectedCombatRoster.canonical(s.family))&&skill.role==s.role&&(skill==Skill.TIDE_SLIDE?direction!=Direction.NONE:skill==Skill.SHADOW_OUT?direction==Direction.LEFT||direction==Direction.RIGHT:direction==Direction.NONE);}
        boolean same(Request r){return r!=null&&id.equals(r.id)&&nativeAcceptedEvent==r.nativeAcceptedEvent&&skill==r.skill&&direction==r.direction;}
    }
    interface Handler{
        Skill skill();
        default int windup(Scope s,int t){return skill().windup;}
        Effect execute(Cue cue,Phase phase,int tick);
        /** Windup abandoned or ambiguous effect: retire private controller, no refund/retry. */
        void cancel();
    }
    static final class Cue{
        private final Scope scope;private final Request request;private final Handler handler;private final int start,due;
        private Cue(Scope s,Request r,Handler h,int t,int windup){scope=s;request=r;handler=h;start=t;due=t+windup;}
        Scope scope(){return scope;} Request request(){return request;} Handler handler(){return handler;} int start(){return start;} int due(){return due;}
    }
    record Stage(State state,Cue cue){}
    private final Thread worker=Thread.currentThread();private final boolean enabled;
    private final HashSet<UUID> ids=new HashSet<>();private final IdentityHashMap<Object,Boolean> events=new IdentityHashMap<>();
    private Cue pending,deferred,dispatching;private Phase dispatchPhase;private int dispatchTick=-1,clock=-1;
    private boolean began,busy,closed;private int pulseOrdinal,nextPulseTick=-1;
    PrivateCombatInputScheduler(boolean enabled){this.enabled=enabled;}
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    private boolean current(int t){return enabled&&!closed&&Thread.currentThread()==worker&&t>=0&&t>=clock;}
    private void release(boolean cancel){var c=pending;pending=null;boolean didBegin=began;began=false;pulseOrdinal=0;nextPulseTick=-1;
        if(cancel&&didBegin&&c!=null)try{c.handler.cancel();}catch(RuntimeException|LinkageError unknown){closed=true;}}
    private static int pulseLimit(Skill s){return s==Skill.SPIKE_VOLLEY?3:s==Skill.SOOTHE_WIND||s==Skill.TWIN_TAIL_CUT?1:0;}
    private static int pulseInterval(Skill s){return s==Skill.SPIKE_VOLLEY?3:s==Skill.SOOTHE_WIND?20:s==Skill.TWIN_TAIL_CUT?5:0;}
    private int deliveryDue(){return deferred==null?-1:deferred.due+(deferred.request.skill==Skill.SUPERSONIC?13:40);}
    private void retireDeferred(boolean cancel){var c=deferred;deferred=null;
        if(cancel&&c!=null)try{c.handler.cancel();}catch(RuntimeException|LinkageError unknown){closed=true;}}
    private boolean expireDeferred(int t){if(deferred!=null&&t>deliveryDue()){retireDeferred(true);return true;}return false;}
    private static Stage no(State s){return new Stage(s,null);}
    private boolean expire(int t){
        if(pending==null)return false;
        if(t>(began?(pulseOrdinal>0?nextPulseTick:pending.due):pending.start)){release(true);return true;}
        return false;
    }
    /** Shares the same replay/owner slot with a separately authenticated no-Bond class action.
     * This reserves only a native accepted event, never authorizes or executes a class effect. */
    State reserveClassAction(UUID id,Object event,int t){
        if(!current(t))return State.OFF;if(busy)return State.BUSY;
        clock=t;expire(t);expireDeferred(t);if(closed)return State.OFF;
        if(pending!=null||deferred!=null)return State.BUSY;
        if(!real(id)||event==null)return State.INVALID;if(ids.contains(id)||events.containsKey(event))return State.REPLAY;
        if(ids.size()>=65536){close();return State.OFF;}ids.add(id);events.put(event,Boolean.TRUE);return State.STAGED;
    }
    Stage stage(Scope s,Request r,Handler h,int t){
        if(!current(t))return no(State.OFF);
        if(busy)return no(State.BUSY);
        clock=t;expire(t);expireDeferred(t);
        if(deferred!=null&&!deferred.scope.same(s))retireDeferred(true);
        if(closed)return no(State.OFF);
        if(pending!=null){
            if(!pending.scope.same(s)){release(true);return no(State.STALE);}
            return no(State.BUSY);
        }
        if(r==null||!r.valid(s)||h==null||h.skill()!=r.skill||t>Integer.MAX_VALUE-r.skill.windup-(r.skill==Skill.SPIKE_VOLLEY?9:r.skill==Skill.SOOTHE_WIND?20:r.skill==Skill.TWIN_TAIL_CUT?5:r.skill==Skill.WISH?40:r.skill==Skill.SUPERSONIC?13:0))return no(State.INVALID);
        if(deferred!=null&&r.skill==deferred.request.skill)return no(State.BUSY);
        if(ids.contains(r.id)||events.containsKey(r.nativeAcceptedEvent))return no(State.REPLAY);
        if(ids.size()>=65536){close();return no(State.OFF);}
        int windup;busy=true;try{windup=h.windup(s,t);}catch(RuntimeException|LinkageError ex){close();return no(State.OFF);}finally{busy=false;}
        if(closed)return no(State.OFF);
        if(windup!=r.skill.windup&&!(r.skill==Skill.SOUTH_SCENT_SHOT&&windup==3))return no(State.INVALID);
        ids.add(r.id);events.put(r.nativeAcceptedEvent,Boolean.TRUE);
        pending=new Cue(s,r,h,t,windup);return new Stage(State.STAGED,pending);
    }
    State dispatch(Cue cue,Scope s,Request currentRequest,Phase phase,int t){
        if(!current(t))return State.OFF;if(busy)return State.BUSY;
        clock=t;
        boolean expiredPending=expire(t),expiredDelivery=expireDeferred(t);
        if(closed)return State.OFF;
        if(phase==Phase.DELIVERY){
            if(expiredDelivery)return State.EXPIRED;
            return dispatchDelivery(cue,s,currentRequest,t);
        }
        if(expiredPending)return State.EXPIRED;
        if(cue==null||pending!=cue||phase==null)return State.REPLAY;
        if(!cue.scope.same(s)||!cue.request.same(currentRequest)){release(true);return State.STALE;}
        if(phase==Phase.START){if(began||t!=cue.start)return State.REPLAY;}
        else if(phase==Phase.FINISH){
            if(!began||cue.request.skill.windup==0||pulseOrdinal>0)return State.REPLAY;
            if(t<cue.due)return State.WAIT;
            if(cue.request.skill==Skill.ECHO_LOCK&&deferred!=null&&deferred.request.skill==Skill.SUPERSONIC&&deliveryDue()==t)return State.WAIT;
            if(t!=cue.due){release(true);return State.EXPIRED;}
        }else{
            if(!began||pulseLimit(cue.request.skill)==0||pulseOrdinal<1||pulseOrdinal>pulseLimit(cue.request.skill))return State.REPLAY;
            if(t<nextPulseTick)return State.WAIT;if(t!=nextPulseTick){release(true);return State.EXPIRED;}
        }
        // Consume exact phase before entering any root-specific native callback.
        busy=true;dispatching=cue;dispatchPhase=phase;dispatchTick=t;
        if(phase==Phase.START)began=true;
        try{
            var effect=cue.handler.execute(cue,phase,t);
            if(closed||dispatching!=cue||pending!=cue)return State.UNKNOWN;
            if(effect==Effect.STARTED&&phase==Phase.START&&cue.request.skill.windup>0)return State.STARTED;
            if(effect==Effect.MORE_PULSES&&pulseLimit(cue.request.skill)>0&&phase!=Phase.START&&pulseOrdinal<pulseLimit(cue.request.skill)){
                pulseOrdinal++;nextPulseTick=t+pulseInterval(cue.request.skill);return State.PULSING;
            }
            if(effect==Effect.DELAYED&&cue.request.skill==Skill.WISH&&phase==Phase.FINISH){
                deferred=cue;release(false);return State.DELAYED;
            }
            if(effect==Effect.HIT_WITH_RETURN&&cue.request.skill==Skill.SUPERSONIC&&phase==Phase.FINISH){
                deferred=cue;release(false);return State.HIT_WITH_RETURN; // outward hit real; Echo not yet returned
            }
            if(effect==Effect.CLOSED_POLICY&&(cue.request.skill==Skill.HARVEST||cue.request.skill==Skill.LEAF_RILL||cue.request.skill==Skill.GUARDBREAKER)&&phase==Phase.FINISH){
                release(false);return State.CLOSED_POLICY; // no native write, own Seed state unchanged
            }
            if(effect==Effect.CONSUMED&&cue.request.skill==Skill.TWIN_TAIL_CUT&&phase==Phase.PULSE&&pulseOrdinal==1){release(false);return State.CONSUMED;}
            if(effect==Effect.CONSUMED&&(cue.request.skill==Skill.ROOKIDEE_PECK||cue.request.skill==Skill.CROSS_CUT)&&phase==Phase.START){release(false);return State.CONSUMED;}
            if(effect==Effect.CONSUMED&&cue.request.skill==Skill.TWIN_TAIL_CUT&&phase==Phase.PULSE&&pulseOrdinal==1){release(false);return State.CONSUMED;}
            if(effect==Effect.ARMED_BACKGROUND&&cue.request.skill.background()&&phase==Phase.FINISH){release(false);return State.ARMED_BACKGROUND;}
            if(effect==Effect.CONSUMED&&(cue.request.skill.southern()||cue.request.skill.northernNative())&&phase==Phase.FINISH){release(false);return State.CONSUMED;}
            if(effect==Effect.CONSUMED&&(cue.request.skill==Skill.PRESSURE_VENT||cue.request.skill==Skill.DRAIN_PUNCH||cue.request.skill==Skill.LOW_SWEEP||cue.request.skill==Skill.DRIFTLINE||cue.request.skill==Skill.RETURN_LANE||cue.request.skill==Skill.GALE_PECK||cue.request.skill==Skill.CLOSING_PASS||cue.request.skill==Skill.FOG_LENS||cue.request.skill==Skill.GASTLY_NIGHT_SHADE||cue.request.skill==Skill.FOGFOLD||cue.request.skill==Skill.CLING_THREAD||cue.request.skill==Skill.VOLT_TAP||cue.request.skill==Skill.LILY_FLOAT||cue.request.skill==Skill.LEAF_RILL||cue.request.skill==Skill.POND_RETURN||cue.request.skill==Skill.MACHOP_FOCUS||cue.request.skill==Skill.MACHOP_LOW_KICK||cue.request.skill==Skill.GUARDBREAKER||cue.request.skill==Skill.POLAR_PIN||cue.request.skill==Skill.MAGNEMITE_THUNDER_SHOCK||cue.request.skill==Skill.FLUX_BRIDGE||cue.request.skill==Skill.COTTON_SPORE||cue.request.skill==Skill.WOOL_DRESSING||cue.request.skill==Skill.NIGHT_POWDER||cue.request.skill==Skill.ODDISH_ABSORB||cue.request.skill==Skill.ACID_VEIL||cue.request.skill==Skill.SPARK_SHOT||cue.request.skill==Skill.PICHU_NUZZLE||cue.request.skill==Skill.SHORTOUT||cue.request.skill==Skill.RIOLU_FORCE_PALM||cue.request.skill==Skill.VACUUM_WAVE||cue.request.skill==Skill.AURA_HAMMER||cue.request.skill==Skill.FEATHER_RUSH||cue.request.skill==Skill.POWER_TRIP||cue.request.skill==Skill.FEATHER_STAKE||cue.request.skill==Skill.ROWLET_LEAF_DART||cue.request.skill==Skill.FAN_OF_LEAVES||cue.request.skill==Skill.RETURN_QUILL||cue.request.skill==Skill.COUNTER_CUT||cue.request.skill==Skill.CARVE_ARC||cue.request.skill==Skill.SIGNAL_FLASH||cue.request.skill==Skill.SPARK_RAKE||cue.request.skill==Skill.PURSUIT_CURRENT||cue.request.skill==Skill.STUN_SPORE||cue.request.skill==Skill.SPORE_BED||cue.request.skill==Skill.PSYSHOCK||cue.request.skill==Skill.CELL_SPLIT||cue.request.skill==Skill.VISCOUS_LENS||cue.request.skill==Skill.PRESSURE_COLLAPSE||cue.request.skill==Skill.SCREE_PECK||cue.request.skill==Skill.FEATHER_WAKE||cue.request.skill==Skill.TALON_HALT||cue.request.skill==Skill.TERRITORY_SWEEP||cue.request.skill==Skill.RECLAIM_SHOT||cue.request.skill==Skill.GUARDIAN_RAZOR_LEAF||cue.request.skill==Skill.WEEDLE_POISON_STING||cue.request.skill==Skill.VENOM_SILK_SLASH||cue.request.skill==Skill.SPLIT_DOSE||cue.request.skill==Skill.PINPOINT_VENOM||cue.request.skill==Skill.DRAGON_CLAW||cue.request.skill==Skill.ROCK_FURROW||cue.request.skill==Skill.NOTCHED_CLEAVE||cue.request.skill==Skill.CLIFF_RAM_STRIKE||cue.request.skill==Skill.CHARMANDER_EMBER_BASE||cue.request.skill==Skill.CHARMANDER_EMBER_HOT||cue.request.skill==Skill.CHARMANDER_FIRELINE_BASE||cue.request.skill==Skill.CHARMANDER_FIRELINE_HOT||cue.request.skill==Skill.CHARMANDER_HEAT_VENT||cue.request.skill==Skill.CHARMANDER_TAILFLARE||cue.request.skill==Skill.CYNDAQUIL_EMBER_QUILLS||cue.request.skill==Skill.DEINO_PROBE_BASE||cue.request.skill==Skill.DEINO_PROBE_READ||cue.request.skill==Skill.DEINO_CLAMP_BASE||cue.request.skill==Skill.DEINO_CLAMP_READ||cue.request.skill==Skill.GUARDIAN_RUBBLE_FAN||cue.request.skill==Skill.CORRECTED_TURTWIG_RAZOR_LEAF||cue.request.skill==Skill.CORRECTED_DWEBBLE_RUBBLE_FAN||cue.request.skill==Skill.CORRECTED_DUSKULL_GAZE||cue.request.skill==Skill.CORRECTED_HOOTHOOT_DREAM_EATER||cue.request.skill==Skill.EKANS_NEEDLE_FANG||cue.request.skill==Skill.EKANS_CONSTRICT||cue.request.skill==Skill.EKANS_VENOM_TURN||cue.request.skill==Skill.FUECOCO_SPARK_SYLLABLE||cue.request.skill==Skill.ANSWERING_ARC||cue.request.skill==Skill.SCALDING_REST||cue.request.skill==Skill.FURNACE_CHORUS)&&phase==Phase.FINISH){
                release(false);return State.CONSUMED; // exact cast/cooldown/Pressure release, no proven native HP hit
            }
            if((effect==Effect.APPLIED||effect==Effect.NO_CHANGE)&&(phase!=Phase.START||cue.request.skill.windup==0)){
                release(false);return effect==Effect.APPLIED?State.APPLIED:State.NO_CHANGE;
            }
            if(effect==Effect.REFUSED){release(phase!=Phase.START);return State.REFUSED;}
            release(true);retireDeferred(true);closed=true;return State.UNKNOWN;
        }catch(RuntimeException|LinkageError uncertain){release(true);retireDeferred(true);closed=true;return State.UNKNOWN;}
        finally{dispatching=null;dispatchPhase=null;dispatchTick=-1;busy=false;}
    }
    private State dispatchDelivery(Cue cue,Scope s,Request request,int t){
        if(cue==null||deferred!=cue)return State.REPLAY;
        if(!cue.scope.same(s)||!cue.request.same(request)){retireDeferred(true);return State.STALE;}
        if(t<deliveryDue())return State.WAIT;
        if(t!=deliveryDue()){retireDeferred(true);return State.EXPIRED;}
        deferred=null;busy=true;dispatching=cue;dispatchPhase=Phase.DELIVERY;dispatchTick=t;
        try{
            var effect=cue.handler.execute(cue,Phase.DELIVERY,t);
            if(closed||dispatching!=cue)return State.UNKNOWN;
            if(effect==Effect.APPLIED)return State.APPLIED;
            if(effect==Effect.NO_CHANGE)return State.NO_CHANGE;
            if(effect==Effect.MARKED&&cue.request.skill==Skill.SUPERSONIC)return State.MARKED;
            if(effect==Effect.REFUSED)return State.REFUSED;
            cue.handler.cancel();release(true);closed=true;return State.UNKNOWN;
        }catch(RuntimeException|LinkageError uncertain){
            try{cue.handler.cancel();}catch(RuntimeException|LinkageError ignored){}
            release(true);closed=true;return State.UNKNOWN;
        }finally{dispatching=null;dispatchPhase=null;dispatchTick=-1;busy=false;}
    }
    int expectedTick(Cue cue,Phase phase){
        if(Thread.currentThread()!=worker||closed||cue==null||phase==null)return -1;
        if(phase==Phase.DELIVERY)return deferred==cue?deliveryDue():-1;
        if(pending!=cue)return -1;
        if(phase==Phase.START)return cue.start;
        if(phase==Phase.FINISH)return pulseOrdinal==0?cue.due:-1;
        return pulseLimit(cue.request.skill)>0&&pulseOrdinal>0?nextPulseTick:-1;
    }
    boolean dispatchWitness(Object exactCue,Skill skill,Phase phase,int tick,Scope current){
        return Thread.currentThread()==worker&&enabled&&!closed&&busy&&dispatching==exactCue&&dispatching!=null&&dispatching.request.skill==skill
            &&dispatchPhase==phase&&dispatchTick==tick&&dispatching.scope.same(current);
    }
    boolean dispatchEventWitness(Object nativeEvent,Skill skill,Phase phase,int tick,Scope current){
        return nativeEvent!=null&&Thread.currentThread()==worker&&dispatching!=null&&dispatching.request.nativeAcceptedEvent==nativeEvent
            &&dispatchWitness(dispatching,skill,phase,tick,current);
    }
    boolean invalidate(Cue cue,int t){
        if(!current(t)||busy||cue==null||pending!=cue&&deferred!=cue)return false;
        clock=t;if(deferred==cue)retireDeferred(true);else release(true);return true;
    }
    void advance(int t,Scope current){
        if(!current(t)||busy)return;clock=t;expire(t);expireDeferred(t);
        if(pending!=null&&!pending.scope.same(current))release(true);
        if(deferred!=null&&!deferred.scope.same(current))retireDeferred(true);
    }
    void close(){if(Thread.currentThread()==worker){closed=true;release(true);retireDeferred(true);dispatching=null;dispatchPhase=null;dispatchTick=-1;}}
}
