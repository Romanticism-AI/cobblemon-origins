package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.Stage33ClassProfileView;
import java.util.UUID;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
import static origins.partybond.root.RootBondPolicy.*;

/** OFF native accepted server-input staging. No login bypass, network listener, synthetic accepted action, automatic scheduler callback or registration. */
final class PrivateNativeCombatInputGate {
    interface Authority{
        /** Exact independently authenticated connection session, earned role/profile, uninterrupted life/room and active bond. */
        Scope current(MinecraftServer server,class_3218 world,class_3222 actor,int tick);
        /** The exact admitted native server event, resolved independently; never synthesize from packet, item name or a client action id. */
        Request accepted(Scope scope,Object nativeEvent,int tick);
        /** Same immutable accepted event, phase and exact due tick from independent scheduler/encounter owner. */
        boolean stillAccepted(Scope scope,Request request,Phase phase,int tick);
        default boolean previewAccepted(Scope s,Request r,int t){return stillAccepted(s,r,Phase.START,t);}
        /** Separate provisional role proof; selectable class scoreboard is not a Guardian authorization. */
        boolean reservedGuardian(Scope scope,int tick);
        /** Existing trusted exclusive gate lease; only one gate identity may be current for a native connection/session. */
        boolean exclusiveGate(Scope scope,Object gateIdentity,int tick);
    }
    /** Distinct class action scope: no invented Bond specimen, same admitted native owner/gate and earned class revision. */
    record ClassScope(Object session,Object life,Object profile,Object room,Stage33ClassProfileView talents){
        boolean same(ClassScope b){return b!=null&&session!=null&&session==b.session&&life!=null&&life==b.life&&profile!=null&&profile==b.profile&&room!=null&&room==b.room&&talents!=null&&talents.sameLoadout(b.talents);}
    }
    enum ClassSkill{PRIEST_AID(5,null),WARRIOR_FRONT_GUARD(1,NativeStage33ClassStrike.Skill.FRONT_GUARD),ROGUE_INCISION(2,NativeStage33ClassStrike.Skill.INCISION),HUNTER_AIM(3,NativeStage33ClassStrike.Skill.AIM),MAGE_BURST(4,NativeStage33ClassStrike.Skill.BURST),GUARDIAN_BRACE(NativeStage33GuardianAction.Skill.BRACE),GUARDIAN_LINK(NativeStage33GuardianAction.Skill.LINK),GUARDIAN_LINE(NativeStage33GuardianAction.Skill.LINE),GUARDIAN_SHELTER(NativeStage33GuardianAction.Skill.SHELTER),GUARDIAN_CHALLENGE(NativeStage33GuardianAction.Skill.CHALLENGE);
        final int role;final NativeStage33ClassStrike.Skill strike;final NativeStage33GuardianAction.Skill guardian;ClassSkill(int r,NativeStage33ClassStrike.Skill k){role=r;strike=k;guardian=null;}ClassSkill(NativeStage33GuardianAction.Skill g){role=6;strike=null;guardian=g;}}
    record ClassRequest(UUID id,Object nativeEvent,ClassSkill skill){
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&nativeEvent!=null&&skill!=null;}
        boolean same(ClassRequest r){return r!=null&&valid()&&r.valid()&&id.equals(r.id)&&nativeEvent==r.nativeEvent&&skill==r.skill;}
    }
    interface ClassAuthority{
        ClassScope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        ClassRequest accepted(ClassScope s,Object originalNativeEvent,int t);
        boolean stillAccepted(ClassScope s,ClassRequest r,Phase phase,int t);
        default boolean previewAccepted(ClassScope s,ClassRequest r,int t){return stillAccepted(s,r,Phase.START,t);}
        boolean exclusiveGate(ClassScope s,Object gateIdentity,int t);
    }
    static final class ClassCue{
        private final ClassScope scope;private final ClassRequest request;private final int start,due;
        private ClassCue(ClassScope s,ClassRequest r,int t,int windup){scope=s;request=r;start=t;due=t+windup;}
        ClassScope scope(){return scope;}ClassRequest request(){return request;}int due(){return due;}
    }
    record ClassStage(State state,ClassCue cue){}
    private interface Binding{boolean current(MinecraftServer s,class_3218 w,class_3222 a);}
    private interface Execute{Effect run(Cue cue,Phase phase,int tick);}
    private interface Tick{boolean run(int t);}
    boolean prepareController(Handler h,int t){if(!live(t)||!(h instanceof BoundHandler b)||!b.bound(server,world,actor))return false;return b.tick==null?!b.skill.background():retainSouthernBackground(h,t);}
    static boolean exactController(Handler h,Skill expected,MinecraftServer s,class_3218 w,class_3222 p){return h instanceof BoundHandler b&&b.skill==expected&&b.bound(s,w,p);}
    private static final class BoundHandler implements Handler{
        private final Skill skill;private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;
        private final Binding binding;private final Execute execute;private final Runnable retirement;private final Object controller;private final Tick tick;
        BoundHandler(Skill sk,MinecraftServer s,class_3218 w,class_3222 a,Binding b,Execute e,Runnable r,Object controller,Tick tick){
            skill=sk;server=s;world=w;actor=a;binding=b;execute=e;retirement=r;this.controller=controller;this.tick=tick;
        }
        boolean bound(MinecraftServer s,class_3218 w,class_3222 a){return server==s&&world==w&&actor==a&&binding.current(s,w,a);}
        public Skill skill(){return skill;}
        public int windup(Scope scope,int t){return skill==Skill.SOUTH_SCENT_SHOT&&controller instanceof NativeSouthernDirect direct?direct.previewScent(t):skill.windup;}
        public Effect execute(Cue cue,Phase phase,int tick){
            if(!bound(server,world,actor))return Effect.UNKNOWN;
            return execute.run(cue,phase,tick);
        }
        public void cancel(){retirement.run();}
    }
    private static Handler bind(Skill sk,MinecraftServer s,class_3218 w,class_3222 a,Binding b,Execute e,Runnable r){
        if(s==null||w==null||a==null||!s.method_18854()||!b.current(s,w,a))throw new IllegalArgumentException("exact private input controller binding");
        return new BoundHandler(sk,s,w,a,b,e,r,null,null);
    }
    private static Handler bindSouthern(Skill sk,MinecraftServer s,class_3218 w,class_3222 a,Binding b,Execute e,Runnable r,Object controller,Tick tick){
        if(sk==null||!sk.southern()||s==null||w==null||a==null||controller==null||!s.method_18854()||!b.current(s,w,a))throw new IllegalArgumentException("exact southern input controller binding");
        return new BoundHandler(sk,s,w,a,b,e,r,controller,tick);
    }
    // Exact typed southern adapters share the original per-owner scheduler and immutable cue.
    // Distinguish armed background work from an actually settled hit/heal.
    private static Effect southernState(Phase phase,String state,String... completed){
        if("OFF".equals(state)||"UNKNOWN".equals(state))return Effect.UNKNOWN;
        if("REFUSED".equals(state)||"BLOCKED".equals(state)||"NOT_READY".equals(state)||"INVALID".equals(state))return Effect.REFUSED;
        if(phase==Phase.START)return "WINDUP".equals(state)||"AIMING".equals(state)?Effect.STARTED:Effect.UNKNOWN;
        if(phase!=Phase.FINISH)return Effect.REFUSED;
        if("CONSUMED".equals(state))return Effect.CONSUMED;
        if("TELEGRAPH".equals(state)||"PLACED".equals(state)||"PINNED".equals(state)||"GATE".equals(state)||"PIT".equals(state)||"PEN".equals(state)||"MARKED".equals(state)||"LAID".equals(state))return Effect.ARMED_BACKGROUND;
        for(String exact:completed)if(exact.equals(state))return Effect.APPLIED;
        return Effect.UNKNOWN;
    }
    static Skill southernRoute(NativeDiglettArea.Skill ability){return ability==null?null:switch(ability){case RIFT->Skill.SOUTH_RIFT_SCRATCH;case AFTER->Skill.SOUTH_AFTERCUT;};}
    static Skill southernRoute(NativeGibleArea.Skill ability){return ability==null?null:switch(ability){case DUST->Skill.SOUTH_DUST_BANK;case CROSS->Skill.SOUTH_GIBLE_CROSSCUT;};}
    static Skill southernRoute(NativeGrowlitheArea.Skill ability){return ability==null?null:switch(ability){case TRAIL->Skill.SOUTH_TRAIL_SWEEP;case VOLLEY->Skill.SOUTH_KEEPER_VOLLEY;};}
    static Skill southernRoute(NativeHoundourPen.Skill ability){return ability==null?null:switch(ability){case PEN->Skill.SOUTH_DUSK_PEN;case VOICE->Skill.SOUTH_GATHERING_VOICE;case FENCE->Skill.SOUTH_FENCE_FLARE;};}
    static Skill southernRoute(NativeLarvitarBraceMaul.Skill ability){return ability==null?null:switch(ability){case BRACE->Skill.SOUTH_DIRT_BRACE;case MAUL->Skill.SOUTH_ROCK_MAUL;};}
    static Skill southernRoute(NativeLarvitarScree.Skill ability){return ability==null?null:switch(ability){case SCREE->Skill.SOUTH_SCREE_BELLOW;};}
    static Skill southernRoute(NativeNumelPinArea.Skill ability){return ability==null?null:switch(ability){case PIN->Skill.SOUTH_MAGMA_PIN;case CHECK->Skill.SOUTH_PRESSURE_CHECK;case RELEASE->Skill.SOUTH_PRESSURE_RELEASE;case STEAM->Skill.SOUTH_STEAM_LEAK;};}
    static Skill southernRoute(NativeParasPatch.Skill ability){return ability==null?null:switch(ability){case PATCH->Skill.SOUTH_SPORE_PATCH;case BLOOM->Skill.SOUTH_FUNGAL_BLOOM;};}
    static Skill southernRoute(NativePetililWard.Skill ability){return ability==null?null:switch(ability){case AROMATIC->Skill.SOUTH_AROMATIC_GUARD;case INFUSION->Skill.SOUTH_SUNLEAF_INFUSION;};}
    static Skill southernRoute(NativePonytaField.Skill ability){return ability==null?null:switch(ability){case HOOF->Skill.SOUTH_HOOF_SPARK;case GATE->Skill.SOUTH_TRAIL_GATE;};}
    static Skill southernRoute(NativeSandileCrossing.Skill ability){return ability==null?null:switch(ability){case CROSS->Skill.SOUTH_CROSSING_BITE;};}
    static Skill southernRoute(NativeSouthernChargeArea.Skill ability){return ability==null?null:switch(ability){case SALVO->Skill.SOUTH_EMBER_SALVO;case KICK->Skill.SOUTH_HEARTH_KICK;case BUBBLE->Skill.SOUTH_BUBBLE_RING;case RUSH->Skill.SOUTH_EDDY_RUSH;};}
    static Skill southernRoute(NativeSouthernDirect.Skill ability){return ability==null?null:switch(ability){case CHOMP->Skill.SOUTH_CHOMP;case SCENT->Skill.SOUTH_SCENT_SHOT;case CAUTERIZE->Skill.SOUTH_CAUTERIZING_SHOT;case PEBBLE->Skill.SOUTH_PEBBLE_TAP;case CALL->Skill.SOUTH_CALL_QUARRY;case BOLT->Skill.SOUTH_PACK_BOLT;case GRAVEL->Skill.SOUTH_GRAVEL_FIST;case SALT_FLICK->Skill.SOUTH_SALT_FLICK;case KILN_SHOT->Skill.SOUTH_KILN_SHOT;case LEAF_DART->Skill.SOUTH_LEAF_DART;case CINDER_SHOT->Skill.SOUTH_CINDER_SHOT;case SANDILE_BITE->Skill.SOUTH_SANDILE_BITE;case ASSURANCE->Skill.SOUTH_ASSURANCE;case PECK->Skill.SOUTH_TORCHIC_PECK;case POUND->Skill.SOUTH_POLIWAG_POUND;case WATER_GUN->Skill.SOUTH_WATER_GUN;case SAND_SPIT->Skill.SOUTH_SAND_SPIT;case VULPIX_EMBER->Skill.SOUTH_VULPIX_EMBER;case LEECH_LIFE->Skill.SOUTH_LEECH_LIFE;case POLLEN_PUFF->Skill.SOUTH_POLLEN_HOSTILE;case MUD_SLAP->Skill.SOUTH_MUD_SLAP;case DIGLETT_SCRATCH->Skill.SOUTH_DIGLETT_SCRATCH;};}
    static Skill southernRoute(NativeSouthernHealing.Skill ability){return ability==null?null:switch(ability){case RINSE->Skill.SOUTH_RINSE_STONE;case WHITE->Skill.SOUTH_WHITE_SEAL;case SUNLIT->Skill.SOUTH_SUNLIT_REMEDY;case SPROUT->Skill.SOUTH_SPROUT_STEP;case POLLEN->Skill.SOUTH_POLLEN_ALLY;case STERILE->Skill.SOUTH_STERILE_MYCELIUM;};}
    static Skill southernRoute(NativeTrapinchPit.Skill ability){return ability==null?null:switch(ability){case PIT->Skill.SOUTH_PIT_MARKER;case JAW->Skill.SOUTH_JAW_SIGNAL;case TOMB->Skill.SOUTH_SAND_TOMB;};}
    static Skill southernRoute(NativeVulpixFire.Skill ability){return ability==null?null:switch(ability){case BRUSH->Skill.SOUTH_BRUSHFIRE;case FOX->Skill.SOUTH_FOXFIRE;};}
    static Handler southernDiglettArea(MinecraftServer s,class_3218 w,class_3222 a,NativeDiglettArea c,NativeDiglettArea.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern DiglettArea");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeDiglettArea.Step.AIM:NativeDiglettArea.Step.FINISH,ability).state().name(),"HIT"),c::revoke,c,c::advance);
    }
    static Handler southernDiglettBurrow(MinecraftServer s,class_3218 w,class_3222 a,NativeDiglettBurrow c){
        if(c==null)throw new IllegalArgumentException("missing exact SOUTH_BURROW_SLIP");
        return bindSouthern(Skill.SOUTH_BURROW_SLIP,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,(p==Phase.START?c.begin(cue,t):c.finish(cue,t)).name(),"MOVED"),c::revoke,c,null);
    }
    static Handler southernGibleArea(MinecraftServer s,class_3218 w,class_3222 a,NativeGibleArea c,NativeGibleArea.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern GibleArea");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeGibleArea.Step.AIM:NativeGibleArea.Step.FINISH,ability).state().name(),"HIT"),c::revoke,c,c::advance);
    }
    static Handler southernGibleEdgeLeap(MinecraftServer s,class_3218 w,class_3222 a,NativeGibleEdgeLeap c){
        if(c==null)throw new IllegalArgumentException("missing exact SOUTH_EDGE_LEAP");
        return bindSouthern(Skill.SOUTH_EDGE_LEAP,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,(p==Phase.START?c.begin(cue,t):c.finish(cue,t)).name(),"MOVED","HIT"),c::revoke,c,c::advance);
    }
    static Handler southernGibleFissureLine(MinecraftServer s,class_3218 w,class_3222 a,NativeGibleFissureLine c){
        if(c==null)throw new IllegalArgumentException("missing exact SOUTH_FISSURE_LINE");
        return bindSouthern(Skill.SOUTH_FISSURE_LINE,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.invoke(cue,t,p==Phase.START?GibleFissureLine.Step.AIM:GibleFissureLine.Step.FINISH).status().name()),c::revoke,c,c::advance);
    }
    static Handler southernGrowlitheArea(MinecraftServer s,class_3218 w,class_3222 a,NativeGrowlitheArea c,NativeGrowlitheArea.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern GrowlitheArea");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeGrowlitheArea.Step.AIM:NativeGrowlitheArea.Step.FINISH,ability).state().name(),"HIT"),c::revoke,c,c::advance);
    }
    static Handler southernHappinyPatchUpPATCH(MinecraftServer s,class_3218 w,class_3222 a,NativeHappinyPatchUp c){
        if(c==null)throw new IllegalArgumentException("missing exact SOUTH_PATCH_UP");
        return bindSouthern(Skill.SOUTH_PATCH_UP,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeHappinyPatchUp.Step.AIM:NativeHappinyPatchUp.Step.FINISH).state().name(),"HEALED"),c::revoke,c,c::advance);
    }
    static Handler southernHappinyPatchUpTRIAGE(MinecraftServer s,class_3218 w,class_3222 a,NativeHappinyPatchUp c,SouthernSupportWardBank bank){
        if(c==null||bank==null)throw new IllegalArgumentException("missing exact SOUTH_TRIAGE_WRAP");
        return bindSouthern(Skill.SOUTH_TRIAGE_WRAP,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.triage(cue,t,p==Phase.START?NativeHappinyPatchUp.Step.AIM:NativeHappinyPatchUp.Step.FINISH,bank).state().name(),"HEALED"),c::revoke,c,c::advance);
    }
    static Skill southernRoute(NativeSouthernWeakenCast.Skill k){return k==null?null:switch(k){case SAND->Skill.SOUTH_SAND_ATTACK;case CONFUSE->Skill.SOUTH_CONFUSE_RAY;};}
    static Handler southernWeaken(MinecraftServer s,class_3218 w,class_3222 a,NativeSouthernWeakenCast c,NativeSouthernWeakenCast.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern weakness");var sk=southernRoute(ability);if(sk.windup!=ability.cast)throw new IllegalStateException();
        return bindSouthern(sk,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeSouthernWeakenCast.Step.AIM:NativeSouthernWeakenCast.Step.FINISH,ability).state().name(),"HIT"),c::revoke,c,c::advance);
    }
    static Handler southernGrainCircle(MinecraftServer s,class_3218 w,class_3222 a,NativeGrainCircle c){if(c==null)throw new IllegalArgumentException("missing Grain Circle");return bindSouthern(Skill.SOUTH_GRAIN_CIRCLE,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.FINISH).name()),c::revoke,c,c::advance);}
    static Handler southernLarvitarMountain(MinecraftServer s,class_3218 w,class_3222 a,NativeLarvitarMountain c){if(c==null)throw new IllegalArgumentException("missing Mountain Break");return bindSouthern(Skill.SOUTH_MOUNTAIN_BREAK,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeLarvitarMountain.Step.AIM:NativeLarvitarMountain.Step.FINISH,NativeLarvitarMountain.Skill.MOUNTAIN).state().name(),"HIT"),c::revoke,c,c::advance);}
    static Handler southernTorchicHearth(MinecraftServer s,class_3218 w,class_3222 a,NativeTorchicHearth c){if(c==null)throw new IllegalArgumentException("missing Hearth Stance");return bindSouthern(Skill.SOUTH_HEARTH_STANCE,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.FINISH).name(),"HELD"),c::revoke,c,c::advance);}
    static Skill southernRoute(NativeSouthernDashStrike.Skill k){return k==null?null:switch(k){case WHEEL->Skill.SOUTH_FLAME_WHEEL;case BLAZE->Skill.SOUTH_BLAZE_RUN;case CHARGE->Skill.SOUTH_FLAME_CHARGE;case FEINT->Skill.SOUTH_FLAME_FEINT;};}
    static Handler southernDashStrike(MinecraftServer s,class_3218 w,class_3222 a,NativeSouthernDashStrike c){if(c==null||c.skill()==null)throw new IllegalArgumentException("missing exact southern dash");var sk=southernRoute(c.skill());if(sk.windup!=c.skill().cast)throw new IllegalStateException();return bindSouthern(sk,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,(p==Phase.START?c.begin(cue,t):c.finish(cue,t)).name(),"MOVED","HIT"),c::revoke,c,c::advance);}
    static Skill southernRoute(NativeSouthernPaceStep.Skill k){return k==null?null:switch(k){case DUNE->Skill.SOUTH_DUNE_SIDESTEP;case SLIPSTREAM->Skill.SOUTH_SLIPSTREAM_STEP;case RETREAT->Skill.SOUTH_RETREAT_LINE;case WATCHFIRE->Skill.SOUTH_WATCHFIRE_STEP;};}
    static Handler southernPaceStep(MinecraftServer s,class_3218 w,class_3222 a,NativeSouthernPaceStep c){
        if(c==null||c.skill()==null)throw new IllegalArgumentException("missing exact southern pace step");var sk=southernRoute(c.skill());if(sk.windup!=c.skill().cast)throw new IllegalStateException("cast discrepancy");
        return bindSouthern(sk,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,(p==Phase.START?c.begin(cue,t):c.finish(cue,t)).name(),"MOVED"),c::revoke,c,c::advance);
    }
    static Handler southernHappinyTravel(MinecraftServer s,class_3218 w,class_3222 a,NativeHappinyTravel c){
        if(c==null)throw new IllegalArgumentException("missing exact SOUTH_TRAVEL_CARE");
        return bindSouthern(Skill.SOUTH_TRAVEL_CARE,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.FINISH).name(),"PACED"),c::revoke,c,c::advance);
    }
    static Handler southernHappinyPocket(MinecraftServer s,class_3218 w,class_3222 a,NativeHappinyPocket c){
        if(c==null)throw new IllegalArgumentException("missing exact SOUTH_POCKET_RECOVERY");
        return bindSouthern(Skill.SOUTH_POCKET_RECOVERY,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.FINISH).name()),c::revoke,c,c::advance);
    }
    static Handler southernHoundourPen(MinecraftServer s,class_3218 w,class_3222 a,NativeHoundourPen c,NativeHoundourPen.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern HoundourPen");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeHoundourPen.Step.AIM:NativeHoundourPen.Step.FINISH,ability).state().name(),"HIT","PACED"),c::revoke,c,c::advance);
    }
    static Handler southernLarvitarBraceMaul(MinecraftServer s,class_3218 w,class_3222 a,NativeLarvitarBraceMaul c,NativeLarvitarBraceMaul.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern LarvitarBraceMaul");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeLarvitarBraceMaul.Step.AIM:NativeLarvitarBraceMaul.Step.FINISH,ability).state().name(),"BRACED","HIT"),c::revoke,c,c::advance);
    }
    static Handler southernLarvitarScree(MinecraftServer s,class_3218 w,class_3222 a,NativeLarvitarScree c,NativeLarvitarScree.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern LarvitarScree");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeLarvitarScree.Step.AIM:NativeLarvitarScree.Step.FINISH,ability).state().name(),"HIT"),c::revoke,c,c::advance);
    }
    static Handler southernNacliBrineDraw(MinecraftServer s,class_3218 w,class_3222 a,NativeNacliBrineDraw c){
        if(c==null)throw new IllegalArgumentException("missing exact SOUTH_BRINE_DRAW");
        return bindSouthern(Skill.SOUTH_BRINE_DRAW,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.draw(cue,t,p==Phase.START?NativeNacliBrineDraw.Step.AIM:NativeNacliBrineDraw.Step.FINISH).state().name(),"DRAWN"),c::revoke,c,null);
    }
    static Handler southernNumelPinArea(MinecraftServer s,class_3218 w,class_3222 a,NativeNumelPinArea c,NativeNumelPinArea.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern NumelPinArea");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeNumelPinArea.Step.AIM:NativeNumelPinArea.Step.FINISH,ability).state().name(),"HIT"),c::revoke,c,c::advance);
    }
    static Handler southernParasPatch(MinecraftServer s,class_3218 w,class_3222 a,NativeParasPatch c,NativeParasPatch.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern ParasPatch");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,ability,t,p==Phase.FINISH).name(),"HEALED"),c::revoke,c,c::advance);
    }
    static Handler southernPetililWard(MinecraftServer s,class_3218 w,class_3222 a,NativePetililWard c,NativePetililWard.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern PetililWard");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativePetililWard.Step.AIM:NativePetililWard.Step.FINISH,ability).state().name(),"WARD"),c::revoke,c,null);
    }
    static Handler southernPonytaField(MinecraftServer s,class_3218 w,class_3222 a,NativePonytaField c,NativePonytaField.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern PonytaField");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativePonytaField.Step.AIM:NativePonytaField.Step.FINISH,ability).state().name(),"HIT"),c::revoke,c,c::advance);
    }
    static Handler southernSandileCrossing(MinecraftServer s,class_3218 w,class_3222 a,NativeSandileCrossing c,NativeSandileCrossing.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern SandileCrossing");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeSandileCrossing.Step.AIM:NativeSandileCrossing.Step.FINISH,ability).state().name(),"HIT"),c::revoke,c,c::advance);
    }
    static Handler southernChargeArea(MinecraftServer s,class_3218 w,class_3222 a,NativeSouthernChargeArea c,NativeSouthernChargeArea.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern SouthernChargeArea");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeSouthernChargeArea.Step.AIM:NativeSouthernChargeArea.Step.FINISH,ability).state().name(),"HIT"),c::revoke,c,c::advance);
    }
    static Handler southernDirect(MinecraftServer s,class_3218 w,class_3222 a,NativeSouthernDirect c,NativeSouthernDirect.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern SouthernDirect");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeSouthernDirect.Step.AIM:NativeSouthernDirect.Step.FINISH,ability).state().name(),"HIT"),c::revoke,c,c::advance);
    }
    static Handler southernHealing(MinecraftServer s,class_3218 w,class_3222 a,NativeSouthernHealing c,NativeSouthernHealing.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern SouthernHealing");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeSouthernHealing.Step.AIM:NativeSouthernHealing.Step.FINISH,ability).state().name(),"HEALED","PACED","SEALED"),c::revoke,c,t->c.advance(t,ability));
    }
    static Handler southernTrapinchPit(MinecraftServer s,class_3218 w,class_3222 a,NativeTrapinchPit c,NativeTrapinchPit.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern TrapinchPit");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeTrapinchPit.Step.AIM:NativeTrapinchPit.Step.FINISH,ability).state().name(),"HIT"),c::revoke,c,c::advance);
    }
    static Handler southernVulpixFire(MinecraftServer s,class_3218 w,class_3222 a,NativeVulpixFire c,NativeVulpixFire.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact southern VulpixFire");
        var skill=southernRoute(ability);
        if(skill.windup!=ability.cast)throw new IllegalStateException("native southern cast mismatch");
        return bindSouthern(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeVulpixFire.Step.AIM:NativeVulpixFire.Step.FINISH,ability).state().name(),"HIT"),c::revoke,c,c::advance);
    }
    static Handler suckerPunch(MinecraftServer s,class_3218 w,class_3222 a,NativeRattataSuckerPunch c){
        if(c==null)throw new IllegalArgumentException("missing Sucker Punch");
        return bind(Skill.SUCKER_PUNCH,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START)return Effect.REFUSED;
            // The controller must still receive the native original admitted action, not a scheduler-created alias.
            var result=c.cast(cue.request().nativeAcceptedEvent(),t);
            return result==RattataSuckerPunch.Outcome.HIT?Effect.APPLIED:result==RattataSuckerPunch.Outcome.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler wicklight(MinecraftServer s,class_3218 w,class_3222 a,NativeLitwickWicklight c){
        if(c==null)throw new IllegalArgumentException("missing Wicklight");
        return bind(Skill.WICKLIGHT,s,w,a,c::boundTo,(cue,p,t)->{
            var result=c.cast(cue,t,p==Phase.START?LitwickWicklight.Step.AIM:LitwickWicklight.Step.FINISH).state();
            if(p==Phase.START&&result==LitwickWicklight.State.WINDUP)return Effect.STARTED;
            if(p==Phase.FINISH&&result==LitwickWicklight.State.PLACED)return Effect.APPLIED;
            return result==LitwickWicklight.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler astonish(MinecraftServer s,class_3218 w,class_3222 a,NativeMisdreavusAstonish c){
        if(c==null)throw new IllegalArgumentException("missing Astonish");
        return bind(Skill.ASTONISH,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START)return Effect.REFUSED;
            var result=c.strike(cue.request().nativeAcceptedEvent(),t).state();
            return result==MisdreavusAstonish.State.SETTLED?Effect.APPLIED:
                result==MisdreavusAstonish.State.UNKNOWN||result==MisdreavusAstonish.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler raltsWard(MinecraftServer s,class_3218 w,class_3222 a,NativeRaltsWard c){
        if(c==null)throw new IllegalArgumentException("missing Ralts ward");
        return bind(Skill.RALTS_WARD,s,w,a,c::boundTo,(cue,p,t)->{
            var result=c.update(cue,t,p==Phase.START?RaltsEmpathicWard.Step.WARD_AIM:RaltsEmpathicWard.Step.WARD_FINISH).state();
            if(p==Phase.START&&result==RaltsEmpathicWard.State.WINDUP)return Effect.STARTED;
            if(p==Phase.FINISH&&result==RaltsEmpathicWard.State.SHIELDED)return Effect.APPLIED;
            if(p==Phase.FINISH&&result==RaltsEmpathicWard.State.KEPT)return Effect.NO_CHANGE;
            return result==RaltsEmpathicWard.State.UNKNOWN||result==RaltsEmpathicWard.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler shellGuard(MinecraftServer s,class_3218 w,class_3222 a,NativeOshawottShellDuel c){
        if(c==null)throw new IllegalArgumentException("missing Shell Guard");
        return bind(Skill.SHELL_GUARD,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START)return Effect.REFUSED;
            var result=c.arm(cue,t).state();
            return result==OshawottShellDuel.State.ARMED?Effect.APPLIED:result==OshawottShellDuel.State.UNKNOWN||result==OshawottShellDuel.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler tideSlide(MinecraftServer s,class_3218 w,class_3222 a,NativePiplupTideSlideWriter c){
        if(c==null)throw new IllegalArgumentException("missing Tide Slide");
        return bind(Skill.TIDE_SLIDE,s,w,a,c::boundTo,(cue,p,t)->{
            var input=switch(cue.request().direction()){case LEFT->TideSlidePolicy.Input.LEFT;case RIGHT->TideSlidePolicy.Input.RIGHT;
                case BACK->TideSlidePolicy.Input.BACK;case NONE->null;};
            if(input==null)return Effect.REFUSED;
            var result=p==Phase.START?c.begin(cue,t,input):c.finish(cue,t);
            if(p==Phase.START&&result==TideSlidePolicy.Result.CASTING)return Effect.STARTED;
            if(p==Phase.FINISH&&result==TideSlidePolicy.Result.MOVED)return Effect.APPLIED;
            return result==TideSlidePolicy.Result.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler braveStance(MinecraftServer s,class_3218 w,class_3222 a,NativeRuffletBraveStance c){
        if(c==null)throw new IllegalArgumentException("missing Brave Stance");
        return bind(Skill.BRAVE_STANCE,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START)return Effect.REFUSED;
            var result=c.arm(cue,t);return result==RuffletBraveStance.Arm.ARMED?Effect.APPLIED:result==RuffletBraveStance.Arm.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler divingRescue(MinecraftServer s,class_3218 w,class_3222 a,NativeSeelDivingRescue c){
        if(c==null)throw new IllegalArgumentException("missing Diving Rescue");
        return bind(Skill.DIVING_RESCUE,s,w,a,c::boundTo,(cue,p,t)->{
            var result=c.cast(cue,t,p==Phase.START?SeelDivingRescue.Step.AIM:SeelDivingRescue.Step.FINISH).status();
            if(p==Phase.START&&result==SeelDivingRescue.Status.WINDUP)return Effect.STARTED;
            if(p==Phase.FINISH&&result==SeelDivingRescue.Status.RESCUED)return Effect.APPLIED;
            if(p==Phase.FINISH&&result==SeelDivingRescue.Status.EMPTY)return Effect.NO_CHANGE;
            return result==SeelDivingRescue.Status.OFF||result==SeelDivingRescue.Status.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler cherubiFruit(MinecraftServer s,class_3218 w,class_3222 a,NativeCherubiFruitMend c){
        if(c==null)throw new IllegalArgumentException("missing F066 exact Fruit Mend");
        return bind(Skill.CHERUBI_FRUIT_MEND,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeCherubiFruitMend.Step.AIM:NativeCherubiFruitMend.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeCherubiFruitMend.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeCherubiFruitMend.State.HEALED)return Effect.APPLIED;
            return r.state()==NativeCherubiFruitMend.State.OFF||r.state()==NativeCherubiFruitMend.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler deinoBite(MinecraftServer s,class_3218 w,class_3222 a,NativeDeinoBite c,NativeDeinoBite.Skill ability,boolean fast){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F068 exact Bite");
        var skill=switch(ability){case PROBE->fast?Skill.DEINO_PROBE_READ:Skill.DEINO_PROBE_BASE;case CLAMP->fast?Skill.DEINO_CLAMP_READ:Skill.DEINO_CLAMP_BASE;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeDeinoBite.Step.AIM:NativeDeinoBite.Step.FINISH,ability,fast);
            if(p==Phase.START&&r.state()==NativeDeinoBite.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeDeinoBite.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeDeinoBite.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeDeinoBite.State.OFF||r.state()==NativeDeinoBite.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler charmanderHeat(MinecraftServer s,class_3218 w,class_3222 a,NativeCharmanderHeat c,NativeCharmanderHeat.Skill ability,boolean hot){
        if(c==null||ability==null||hot&&(ability!=NativeCharmanderHeat.Skill.EMBER&&ability!=NativeCharmanderHeat.Skill.FIRELINE))throw new IllegalArgumentException("missing F065 actual Heat");
        var skill=switch(ability){case EMBER->hot?Skill.CHARMANDER_EMBER_HOT:Skill.CHARMANDER_EMBER_BASE;case FIRELINE->hot?Skill.CHARMANDER_FIRELINE_HOT:Skill.CHARMANDER_FIRELINE_BASE;case VENT->Skill.CHARMANDER_HEAT_VENT;case TAILFLARE->Skill.CHARMANDER_TAILFLARE;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeCharmanderHeat.Step.AIM:NativeCharmanderHeat.Step.FINISH,ability,hot);
            if(p==Phase.START&&r.state()==NativeCharmanderHeat.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeCharmanderHeat.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeCharmanderHeat.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeCharmanderHeat.State.OFF||r.state()==NativeCharmanderHeat.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler cyndaquilQuills(MinecraftServer s,class_3218 w,class_3222 a,NativeCyndaquilQuills c){
        if(c==null)throw new IllegalArgumentException("missing F067 actual Ember Quills");
        return bind(Skill.CYNDAQUIL_EMBER_QUILLS,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeCyndaquilQuills.Step.AIM:NativeCyndaquilQuills.Step.FINISH,NativeCyndaquilQuills.Skill.QUILL);
            if(p==Phase.START&&r.state()==NativeCyndaquilQuills.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeCyndaquilQuills.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeCyndaquilQuills.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeCyndaquilQuills.State.OFF||r.state()==NativeCyndaquilQuills.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler dwebbleRubble(MinecraftServer s,class_3218 w,class_3222 a,NativeDwebbleRubbleFan c){
        if(c==null)throw new IllegalArgumentException("missing F069 reserved Guardian Rubble Fan");
        return bind(Skill.GUARDIAN_RUBBLE_FAN,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeDwebbleRubbleFan.Step.AIM:NativeDwebbleRubbleFan.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeDwebbleRubbleFan.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeDwebbleRubbleFan.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeDwebbleRubbleFan.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeDwebbleRubbleFan.State.OFF||r.state()==NativeDwebbleRubbleFan.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler correctedDwebbleRubble(MinecraftServer s,class_3218 w,class_3222 a,NativeCorrectedDwebbleRubbleFan c){
        if(c==null)throw new IllegalArgumentException("missing F069 selected Guardian Rubble Fan");
        return bind(Skill.CORRECTED_DWEBBLE_RUBBLE_FAN,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeCorrectedDwebbleRubbleFan.Step.AIM:NativeCorrectedDwebbleRubbleFan.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeCorrectedDwebbleRubbleFan.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeCorrectedDwebbleRubbleFan.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeCorrectedDwebbleRubbleFan.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeCorrectedDwebbleRubbleFan.State.OFF||r.state()==NativeCorrectedDwebbleRubbleFan.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler bagonCliff(MinecraftServer s,class_3218 w,class_3222 a,NativeBagonCliffStrike c){
        if(c==null)throw new IllegalArgumentException("missing F064 actual Cliff Ram Strike");
        return bind(Skill.CLIFF_RAM_STRIKE,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeBagonCliffStrike.Step.AIM:NativeBagonCliffStrike.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeBagonCliffStrike.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeBagonCliffStrike.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeBagonCliffStrike.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeBagonCliffStrike.State.OFF||r.state()==NativeBagonCliffStrike.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler axewNotch(MinecraftServer s,class_3218 w,class_3222 a,NativeAxewNotch c,NativeAxewNotch.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F063 actual Notch");
        var skill=switch(ability){case CLAW->Skill.DRAGON_CLAW;case FURROW->Skill.ROCK_FURROW;case CLEAVE->Skill.NOTCHED_CLEAVE;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeAxewNotch.Step.AIM:NativeAxewNotch.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeAxewNotch.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeAxewNotch.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeAxewNotch.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeAxewNotch.State.OFF||r.state()==NativeAxewNotch.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler fuecocoChorus(MinecraftServer s,class_3218 w,class_3222 a,NativeFuecocoChorus c,NativeFuecocoChorus.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F071 actual Chorus");
        var skill=switch(ability){case SYLLABLE->Skill.FUECOCO_SPARK_SYLLABLE;case ARC->Skill.ANSWERING_ARC;case REST->Skill.SCALDING_REST;case CHORUS->Skill.FURNACE_CHORUS;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeFuecocoChorus.Step.AIM:NativeFuecocoChorus.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeFuecocoChorus.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeFuecocoChorus.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeFuecocoChorus.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeFuecocoChorus.State.OFF||r.state()==NativeFuecocoChorus.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler ekansDose(MinecraftServer s,class_3218 w,class_3222 a,NativeEkansDose c,NativeEkansDose.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F070 actual Dose");
        var skill=switch(ability){case NEEDLE->Skill.EKANS_NEEDLE_FANG;case CONSTRICT->Skill.EKANS_CONSTRICT;case TURN->Skill.EKANS_VENOM_TURN;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeEkansDose.Step.AIM:NativeEkansDose.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeEkansDose.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeEkansDose.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeEkansDose.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeEkansDose.State.OFF||r.state()==NativeEkansDose.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler weedleVenom(MinecraftServer s,class_3218 w,class_3222 a,NativeWeedleVenom c,NativeWeedleVenom.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F062 actual Venom");
        var skill=switch(ability){case STING->Skill.WEEDLE_POISON_STING;case SILK->Skill.VENOM_SILK_SLASH;case SPLIT->Skill.SPLIT_DOSE;case PINPOINT->Skill.PINPOINT_VENOM;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeWeedleVenom.Step.AIM:NativeWeedleVenom.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeWeedleVenom.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeWeedleVenom.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeWeedleVenom.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeWeedleVenom.State.OFF||r.state()==NativeWeedleVenom.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler turtwigRazor(MinecraftServer s,class_3218 w,class_3222 a,NativeTurtwigRazorLeaf c){
        if(c==null)throw new IllegalArgumentException("missing F061 reserved Guardian Razor Leaf");
        return bind(Skill.GUARDIAN_RAZOR_LEAF,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeTurtwigRazorLeaf.Step.AIM:NativeTurtwigRazorLeaf.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeTurtwigRazorLeaf.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeTurtwigRazorLeaf.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeTurtwigRazorLeaf.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeTurtwigRazorLeaf.State.OFF||r.state()==NativeTurtwigRazorLeaf.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler supportFieldStrike(MinecraftServer s,class_3218 w,class_3222 a,NativeSupportBondFieldStrike c,Skill skill){
        if(c==null||NativeSupportFieldActionWitness.Ability.of(skill)==null)throw new IllegalArgumentException("missing exact support root field strike");
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;var r=c.cast(cue,p,t);
            if(p==Phase.START&&r==NativeSupportBondFieldStrike.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r==NativeSupportBondFieldStrike.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r==NativeSupportBondFieldStrike.State.CONSUMED)return Effect.CONSUMED;
            return r==NativeSupportBondFieldStrike.State.OFF||r==NativeSupportBondFieldStrike.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler correctedAbraTeleport(MinecraftServer s,class_3218 w,class_3222 a,NativeCorrectedAbraTeleport c){
        if(c==null)throw new IllegalArgumentException("missing F007 V2 Teleport");
        return bind(Skill.CORRECTED_ABRA_TELEPORT,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,p==Phase.START?NativeCorrectedAbraTeleport.Step.AIM:NativeCorrectedAbraTeleport.Step.FINISH,t);
            if(p==Phase.START&&r==NativeCorrectedAbraTeleport.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r==NativeCorrectedAbraTeleport.State.MOVED)return Effect.APPLIED;
            return r==NativeCorrectedAbraTeleport.State.OFF||r==NativeCorrectedAbraTeleport.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler correctedPidgeyQuick(MinecraftServer s,class_3218 w,class_3222 a,NativeCorrectedPidgeyQuickAttack c){
        if(c==null)throw new IllegalArgumentException("missing F004 V2 Quick Attack");
        return bind(Skill.CORRECTED_PIDGEY_QUICK_ATTACK,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,p==Phase.START?NativeCorrectedPidgeyQuickAttack.Step.AIM:NativeCorrectedPidgeyQuickAttack.Step.FINISH,t);
            if(p==Phase.START&&r==NativeCorrectedPidgeyQuickAttack.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&(r==NativeCorrectedPidgeyQuickAttack.State.HIT||r==NativeCorrectedPidgeyQuickAttack.State.MOVED))return Effect.APPLIED;
            return r==NativeCorrectedPidgeyQuickAttack.State.OFF||r==NativeCorrectedPidgeyQuickAttack.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler correctedHoothootDream(MinecraftServer s,class_3218 w,class_3222 a,NativeCorrectedHoothootDreamEater c){
        if(c==null)throw new IllegalArgumentException("missing F013 V2 Dream Eater");
        return bind(Skill.CORRECTED_HOOTHOOT_DREAM_EATER,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,p==Phase.START?NativeCorrectedHoothootDreamEater.Step.AIM:NativeCorrectedHoothootDreamEater.Step.FINISH,t);
            if(p==Phase.START&&r==NativeCorrectedHoothootDreamEater.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r==NativeCorrectedHoothootDreamEater.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r==NativeCorrectedHoothootDreamEater.State.CONSUMED)return Effect.CONSUMED;
            return r==NativeCorrectedHoothootDreamEater.State.OFF||r==NativeCorrectedHoothootDreamEater.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler correctedAronBrace(MinecraftServer s,class_3218 w,class_3222 a,NativeCorrectedAronIronBrace c){
        if(c==null)throw new IllegalArgumentException("missing corrected F033 Iron Brace");
        return bind(Skill.CORRECTED_ARON_IRON_BRACE,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,p==Phase.START?NativeCorrectedAronIronBrace.Step.START:NativeCorrectedAronIronBrace.Step.FINISH,t);
            if(p==Phase.START&&r==NativeCorrectedAronIronBrace.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r==NativeCorrectedAronIronBrace.State.ARMED)return Effect.APPLIED;
            return r==NativeCorrectedAronIronBrace.State.OFF||r==NativeCorrectedAronIronBrace.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler correctedThreadGuard(MinecraftServer s,class_3218 w,class_3222 a,NativeCorrectedSewaddleThreadGuard c){
        if(c==null)throw new IllegalArgumentException("missing selected F055 Thread Guard");
        return bind(Skill.CORRECTED_THREAD_GUARD,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,p==Phase.START?NativeCorrectedSewaddleThreadGuard.Step.AIM:NativeCorrectedSewaddleThreadGuard.Step.FINISH,t);
            if(p==Phase.START&&r==NativeCorrectedSewaddleThreadGuard.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r==NativeCorrectedSewaddleThreadGuard.State.ARMED)return Effect.APPLIED;
            return r==NativeCorrectedSewaddleThreadGuard.State.OFF||r==NativeCorrectedSewaddleThreadGuard.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler correctedDuskull(MinecraftServer s,class_3218 w,class_3222 a,NativeCorrectedDuskullGaze c,NativeCorrectedDuskullGaze.Ability ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing exact selected Duskull controller");
        var skill=switch(ability){case GAZE->Skill.CORRECTED_DUSKULL_GAZE;case GRAVE->Skill.CORRECTED_DUSKULL_GRAVE;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,ability,p==Phase.START?NativeCorrectedDuskullGaze.Step.AIM:NativeCorrectedDuskullGaze.Step.FINISH,t);
            if(p==Phase.START&&r==NativeCorrectedDuskullGaze.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&(r==NativeCorrectedDuskullGaze.State.HIT||r==NativeCorrectedDuskullGaze.State.ARMED))return Effect.APPLIED;
            if(p==Phase.FINISH&&r==NativeCorrectedDuskullGaze.State.CONSUMED)return Effect.CONSUMED;
            return r==NativeCorrectedDuskullGaze.State.OFF||r==NativeCorrectedDuskullGaze.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler correctedTurtwigRazor(MinecraftServer s,class_3218 w,class_3222 a,NativeCorrectedTurtwigRazorLeaf c){
        if(c==null)throw new IllegalArgumentException("missing F061 selected Guardian Razor Leaf");
        return bind(Skill.CORRECTED_TURTWIG_RAZOR_LEAF,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeCorrectedTurtwigRazorLeaf.Step.AIM:NativeCorrectedTurtwigRazorLeaf.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeCorrectedTurtwigRazorLeaf.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeCorrectedTurtwigRazorLeaf.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeCorrectedTurtwigRazorLeaf.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeCorrectedTurtwigRazorLeaf.State.OFF||r.state()==NativeCorrectedTurtwigRazorLeaf.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler taillowTwin(MinecraftServer s,class_3218 w,class_3222 a,NativeTaillowTwinCut c){
        if(c==null)throw new IllegalArgumentException("missing F060 actual Twin Tail");
        return bind(Skill.TWIN_TAIL_CUT,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH&&p!=Phase.PULSE)return Effect.REFUSED;
            var phase=p==Phase.START?NativeTaillowTwinCut.Step.AIM:p==Phase.FINISH?NativeTaillowTwinCut.Step.FIRST:NativeTaillowTwinCut.Step.SECOND;
            var r=c.cast(cue,t,phase);
            if(p==Phase.START&&r.state()==NativeTaillowTwinCut.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeTaillowTwinCut.State.FIRST&&c.due(cue)==t+5)return Effect.MORE_PULSES;
            if(p==Phase.PULSE&&r.state()==NativeTaillowTwinCut.State.HIT)return Effect.APPLIED;
            if(p==Phase.PULSE&&r.state()==NativeTaillowTwinCut.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeTaillowTwinCut.State.OFF||r.state()==NativeTaillowTwinCut.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler piplupRanged(MinecraftServer s,class_3218 w,class_3222 a,NativePiplupRanged c,NativePiplupRanged.Skill ability){
        if(c==null||ability==null||s==null||w==null||a==null||!s.method_18854()||!c.boundTo(s,w,a))throw new IllegalArgumentException("missing F017 exact native ranged controller");
        var skill=switch(ability){case BUBBLE->Skill.PIPLUP_BUBBLE;case PECK->Skill.PIPLUP_PECK;case BREAKER->Skill.PIPLUP_BREAKER;case BRINE->Skill.PIPLUP_BRINE;};
        return new BoundHandler(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativePiplupRanged.Step.AIM:NativePiplupRanged.Step.FINISH,ability).name(),"HIT"),c::revoke,c,c::advance);
    }
    static Handler litwickField(MinecraftServer s,class_3218 w,class_3222 a,NativeLitwickField c,NativeLitwickField.Skill ability){
        if(c==null||ability==null||s==null||w==null||a==null||!s.method_18854()||!c.boundTo(s,w,a))throw new IllegalArgumentException("missing F014 exact native spell controller");
        var skill=switch(ability){case EMBER->Skill.LITWICK_EMBER;case WISP->Skill.LITWICK_WISP;case HEX->Skill.LITWICK_HEX;case SNUFF->Skill.LITWICK_SNUFF;};
        return new BoundHandler(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var result=c.cast(cue,t,p==Phase.START?NativeLitwickField.Step.AIM:NativeLitwickField.Step.FINISH,ability);
            if(ability==NativeLitwickField.Skill.WISP)return p!=Phase.START?Effect.REFUSED:result==NativeLitwickField.State.HIT?Effect.APPLIED:result==NativeLitwickField.State.CONSUMED?Effect.NO_CHANGE:result==NativeLitwickField.State.REFUSED?Effect.REFUSED:Effect.UNKNOWN;
            return southernState(p,result.name(),"HIT");
        },c::revoke,c,c::advance);
    }
    static Handler zoruaMirage(MinecraftServer s,class_3218 w,class_3222 a,NativeZoruaMirage c,NativeZoruaMirage.Skill ability){
        if(c==null||ability==null||s==null||w==null||a==null||!s.method_18854()||!c.boundTo(s,w,a))throw new IllegalArgumentException("missing F031 exact native controller");
        var skill=switch(ability){case FALSE_TRAIL->Skill.ZORUA_TRAIL;case WRONG_SIDE->Skill.ZORUA_WRONG_SIDE;case NIGHT_SLASH->Skill.ZORUA_NIGHT_SLASH;case SHADOW_SWIPE->Skill.ZORUA_SHADOW_SWIPE;case REVERSAL->Skill.ZORUA_REVERSAL;};
        return new BoundHandler(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeZoruaMirage.Step.AIM:NativeZoruaMirage.Step.FINISH,ability).name().replace("ARMED","CONSUMED"),"HIT"),c::revoke,c,c::advance);
    }
    static Handler swinubScentline(MinecraftServer s,class_3218 w,class_3222 a,NativeSwinubScentline c,NativeSwinubScentline.Skill ability){
        if(c==null||ability==null||s==null||w==null||a==null||!s.method_18854()||!c.boundTo(s,w,a))throw new IllegalArgumentException("missing F028 exact native controller");
        var skill=switch(ability){case SCENT->Skill.SWINUB_SCENT;case PROBE->Skill.SWINUB_PROBE;case POWDER->Skill.SWINUB_POWDER;case SPEAR->Skill.SWINUB_SPEAR;case TRAIL->Skill.SWINUB_TRAIL;};
        return new BoundHandler(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeSwinubScentline.Step.AIM:NativeSwinubScentline.Step.FINISH,ability).name().replace("ARMED","CONSUMED"),"HIT"),c::revoke,c,c::advance);
    }
    static Handler starlyFlockline(MinecraftServer s,class_3218 w,class_3222 a,NativeStarlyFlockline c,NativeStarlyFlockline.Skill ability){
        if(c==null||ability==null||s==null||w==null||a==null||!s.method_18854()||!c.boundTo(s,w,a))throw new IllegalArgumentException("missing F027 exact native controller");
        var skill=switch(ability){case GUST->Skill.STARLY_GUST;case DIVE->Skill.STARLY_DIVE;case RHYTHM->Skill.STARLY_RHYTHM;case CROSSFIRE->Skill.STARLY_CROSSFIRE;case HORIZON->Skill.STARLY_HORIZON;};
        return new BoundHandler(skill,s,w,a,c::boundTo,(cue,p,t)->p!=Phase.START&&p!=Phase.FINISH?Effect.REFUSED:southernState(p,c.cast(cue,t,p==Phase.START?NativeStarlyFlockline.Step.AIM:NativeStarlyFlockline.Step.FINISH,ability).name().replace("ARMED","CONSUMED"),"HIT"),c::revoke,c,c::advance);
    }
    static Handler spearowRead(MinecraftServer s,class_3218 w,class_3222 a,NativeSpearowRead c,NativeSpearowRead.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F059 actual Read");
        var skill=switch(ability){case PECK->Skill.SCREE_PECK;case WAKE->Skill.FEATHER_WAKE;case TALON->Skill.TALON_HALT;case SWEEP->Skill.TERRITORY_SWEEP;case RECLAIM->Skill.RECLAIM_SHOT;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeSpearowRead.Step.AIM:NativeSpearowRead.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeSpearowRead.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeSpearowRead.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&(r.state()==NativeSpearowRead.State.CONSUMED||r.state()==NativeSpearowRead.State.ARMED))return Effect.CONSUMED;
            return r.state()==NativeSpearowRead.State.OFF||r.state()==NativeSpearowRead.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler solosisPressure(MinecraftServer s,class_3218 w,class_3222 a,NativeSolosisPressure c,NativeSolosisPressure.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F058 actual Pressure");
        var skill=switch(ability){case PSYSHOCK->Skill.PSYSHOCK;case SPLIT->Skill.CELL_SPLIT;case VISCOUS->Skill.VISCOUS_LENS;case COLLAPSE->Skill.PRESSURE_COLLAPSE;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeSolosisPressure.Step.AIM:NativeSolosisPressure.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeSolosisPressure.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeSolosisPressure.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeSolosisPressure.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeSolosisPressure.State.OFF||r.state()==NativeSolosisPressure.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler shroomishBed(MinecraftServer s,class_3218 w,class_3222 a,NativeShroomishSporeBed c){
        if(c==null)throw new IllegalArgumentException("missing F057 actual Spore Bed");
        return bind(Skill.SPORE_BED,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeShroomishSporeBed.Step.AIM:NativeShroomishSporeBed.Step.FINISH);
            if(p==Phase.START&&r==NativeShroomishSporeBed.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r==NativeShroomishSporeBed.State.PLACED)return Effect.CONSUMED;
            return r==NativeShroomishSporeBed.State.OFF||r==NativeShroomishSporeBed.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler shroomishStun(MinecraftServer s,class_3218 w,class_3222 a,NativeShroomishStunSpore c){
        if(c==null)throw new IllegalArgumentException("missing F057 actual Stun Spore");
        return bind(Skill.STUN_SPORE,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeShroomishStunSpore.Step.AIM:NativeShroomishStunSpore.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeShroomishStunSpore.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeShroomishStunSpore.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeShroomishStunSpore.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeShroomishStunSpore.State.OFF||r.state()==NativeShroomishStunSpore.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler shinxPursuit(MinecraftServer s,class_3218 w,class_3222 a,NativeShinxPursuit c,NativeShinxPursuit.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F056 actual pursuit");
        var skill=switch(ability){case SIGNAL->Skill.SIGNAL_FLASH;case RAKE->Skill.SPARK_RAKE;case PURSUIT->Skill.PURSUIT_CURRENT;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeShinxPursuit.Step.AIM:NativeShinxPursuit.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeShinxPursuit.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeShinxPursuit.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeShinxPursuit.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeShinxPursuit.State.OFF||r.state()==NativeShinxPursuit.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler scytherCut(MinecraftServer s,class_3218 w,class_3222 a,NativeScytherCut c,NativeScytherCut.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F054 actual cut");
        var skill=switch(ability){case CROSS->Skill.CROSS_CUT;case COUNTER->Skill.COUNTER_CUT;case CARVE->Skill.CARVE_ARC;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH||ability==NativeScytherCut.Skill.CROSS&&p!=Phase.START)return Effect.REFUSED;
            var phase=ability==NativeScytherCut.Skill.CROSS?NativeScytherCut.Step.INSTANT:p==Phase.START?NativeScytherCut.Step.AIM:NativeScytherCut.Step.FINISH;
            var r=c.cast(cue,t,phase,ability);
            if(phase==NativeScytherCut.Step.AIM&&r.state()==NativeScytherCut.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(phase!=NativeScytherCut.Step.AIM&&r.state()==NativeScytherCut.State.HIT)return Effect.APPLIED;
            if(phase!=NativeScytherCut.Step.AIM&&r.state()==NativeScytherCut.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeScytherCut.State.OFF||r.state()==NativeScytherCut.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler rowletQuill(MinecraftServer s,class_3218 w,class_3222 a,NativeRowletQuill c,NativeRowletQuill.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F053 actual quill");
        var skill=switch(ability){case STAKE->Skill.FEATHER_STAKE;case DART->Skill.ROWLET_LEAF_DART;case FAN->Skill.FAN_OF_LEAVES;case RETURN->Skill.RETURN_QUILL;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var phase=p==Phase.START?NativeRowletQuill.Step.AIM:NativeRowletQuill.Step.FINISH;
            var r=c.cast(cue,t,phase,ability);
            if(phase==NativeRowletQuill.Step.AIM&&r.state()==NativeRowletQuill.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(phase==NativeRowletQuill.Step.FINISH&&r.state()==NativeRowletQuill.State.HIT)return Effect.APPLIED;
            if(phase==NativeRowletQuill.Step.FINISH&&(r.state()==NativeRowletQuill.State.CONSUMED||r.state()==NativeRowletQuill.State.PLACED))return Effect.CONSUMED;
            return r.state()==NativeRowletQuill.State.OFF||r.state()==NativeRowletQuill.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler rookideeStrike(MinecraftServer s,class_3218 w,class_3222 a,NativeRookideeStrike c,NativeRookideeStrike.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F052 actual strike");
        var skill=switch(ability){case PECK->Skill.ROOKIDEE_PECK;case RUSH->Skill.FEATHER_RUSH;case TRIP->Skill.POWER_TRIP;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH||ability==NativeRookideeStrike.Skill.PECK&&p!=Phase.START)return Effect.REFUSED;
            var phase=ability==NativeRookideeStrike.Skill.PECK?NativeRookideeStrike.Step.INSTANT:p==Phase.START?NativeRookideeStrike.Step.AIM:NativeRookideeStrike.Step.FINISH;
            var r=c.cast(cue,t,phase,ability);
            if(phase==NativeRookideeStrike.Step.AIM&&r.state()==NativeRookideeStrike.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(phase!=NativeRookideeStrike.Step.AIM&&r.state()==NativeRookideeStrike.State.HIT)return Effect.APPLIED;
            if(phase!=NativeRookideeStrike.Step.AIM&&r.state()==NativeRookideeStrike.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeRookideeStrike.State.OFF||r.state()==NativeRookideeStrike.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler rioluStrike(MinecraftServer s,class_3218 w,class_3222 a,NativeRioluStrike c,NativeRioluStrike.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F051 actual strike");
        var skill=switch(ability){case PALM->Skill.RIOLU_FORCE_PALM;case WAVE->Skill.VACUUM_WAVE;case HAMMER->Skill.AURA_HAMMER;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeRioluStrike.Step.AIM:NativeRioluStrike.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeRioluStrike.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeRioluStrike.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeRioluStrike.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeRioluStrike.State.OFF||r.state()==NativeRioluStrike.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler pichuStatic(MinecraftServer s,class_3218 w,class_3222 a,NativePichuStatic c,NativePichuStatic.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F050 actual static skill");
        var skill=switch(ability){case SPARK->Skill.SPARK_SHOT;case NUZZLE->Skill.PICHU_NUZZLE;case SHORTOUT->Skill.SHORTOUT;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativePichuStatic.Step.AIM:NativePichuStatic.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativePichuStatic.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativePichuStatic.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativePichuStatic.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativePichuStatic.State.OFF||r.state()==NativePichuStatic.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler oddishPowder(MinecraftServer s,class_3218 w,class_3222 a,NativeOddishPowder c,NativeOddishPowder.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F049 actual powder skill");
        var skill=switch(ability){case POWDER->Skill.NIGHT_POWDER;case ABSORB->Skill.ODDISH_ABSORB;case ACID->Skill.ACID_VEIL;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeOddishPowder.Step.AIM:NativeOddishPowder.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeOddishPowder.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeOddishPowder.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&(r.state()==NativeOddishPowder.State.ARMED||r.state()==NativeOddishPowder.State.CONSUMED))return Effect.CONSUMED;
            return r.state()==NativeOddishPowder.State.OFF||r.state()==NativeOddishPowder.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler mareepCotton(MinecraftServer s,class_3218 w,class_3222 a,NativeMareepCottonSpore c){
        if(c==null)throw new IllegalArgumentException("missing F048 Cotton Spore");
        return bind(Skill.COTTON_SPORE,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeMareepCottonSpore.Step.AIM:NativeMareepCottonSpore.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeMareepCottonSpore.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeMareepCottonSpore.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeMareepCottonSpore.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeMareepCottonSpore.State.OFF||r.state()==NativeMareepCottonSpore.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler mareepWool(MinecraftServer s,class_3218 w,class_3222 a,NativeMareepWoolDressing c){
        if(c==null)throw new IllegalArgumentException("missing F048 Wool Dressing");
        return bind(Skill.WOOL_DRESSING,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeMareepWoolDressing.Step.AIM:NativeMareepWoolDressing.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeMareepWoolDressing.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeMareepWoolDressing.State.HEALED)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeMareepWoolDressing.State.EMPTY)return Effect.CONSUMED;
            return r.state()==NativeMareepWoolDressing.State.OFF||r.state()==NativeMareepWoolDressing.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler magnemitePolar(MinecraftServer s,class_3218 w,class_3222 a,NativeMagnemitePolarBridge c,NativeMagnemitePolarBridge.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F047 native pole/bridge");
        var skill=switch(ability){case PIN->Skill.POLAR_PIN;case SHOCK->Skill.MAGNEMITE_THUNDER_SHOCK;case BRIDGE->Skill.FLUX_BRIDGE;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeMagnemitePolarBridge.Step.AIM:NativeMagnemitePolarBridge.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeMagnemitePolarBridge.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeMagnemitePolarBridge.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&(r.state()==NativeMagnemitePolarBridge.State.PLACED||r.state()==NativeMagnemitePolarBridge.State.CONSUMED||r.state()==NativeMagnemitePolarBridge.State.MISS))return Effect.CONSUMED;
            return r.state()==NativeMagnemitePolarBridge.State.OFF||r.state()==NativeMagnemitePolarBridge.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler machopCombat(MinecraftServer s,class_3218 w,class_3222 a,NativeMachopFocusKick c,NativeMachopFocusKick.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F046 direct Focus/Kick/Breaker");
        var skill=switch(ability){case FOCUS->Skill.MACHOP_FOCUS;case KICK->Skill.MACHOP_LOW_KICK;case BREAKER->Skill.GUARDBREAKER;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeMachopFocusKick.Step.AIM:NativeMachopFocusKick.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeMachopFocusKick.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeMachopFocusKick.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeMachopFocusKick.State.CLOSED_POLICY&&ability==NativeMachopFocusKick.Skill.BREAKER)return Effect.CLOSED_POLICY;
            if(p==Phase.FINISH&&(r.state()==NativeMachopFocusKick.State.FOCUSED||r.state()==NativeMachopFocusKick.State.MISS))return Effect.CONSUMED;
            return r.state()==NativeMachopFocusKick.State.OFF||r.state()==NativeMachopFocusKick.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler lotadLily(MinecraftServer s,class_3218 w,class_3222 a,NativeLotadLilyReturn c,NativeLotadLilyReturn.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F045 direct Lily/Rill/Return");
        var skill=switch(ability){case LILY->Skill.LILY_FLOAT;case RILL->Skill.LEAF_RILL;case RETURN->Skill.POND_RETURN;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeLotadLilyReturn.Step.AIM:NativeLotadLilyReturn.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeLotadLilyReturn.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeLotadLilyReturn.State.HEALED)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeLotadLilyReturn.State.CLOSED_POLICY&&ability==NativeLotadLilyReturn.Skill.RILL)return Effect.CLOSED_POLICY;
            if(p==Phase.FINISH&&(r.state()==NativeLotadLilyReturn.State.ARMED||r.state()==NativeLotadLilyReturn.State.EMPTY))return Effect.CONSUMED;
            return r.state()==NativeLotadLilyReturn.State.OFF||r.state()==NativeLotadLilyReturn.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler joltikThread(MinecraftServer s,class_3218 w,class_3222 a,NativeJoltikClingThread c,NativeJoltikClingThread.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F044 actual thread");
        var skill=ability==NativeJoltikClingThread.Skill.THREAD?Skill.CLING_THREAD:Skill.VOLT_TAP;
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeJoltikClingThread.Step.AIM:NativeJoltikClingThread.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeJoltikClingThread.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeJoltikClingThread.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&(r.state()==NativeJoltikClingThread.State.ANCHORED||r.state()==NativeJoltikClingThread.State.MISS))return Effect.CONSUMED;
            return r.state()==NativeJoltikClingThread.State.OFF||r.state()==NativeJoltikClingThread.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler gastlyFog(MinecraftServer s,class_3218 w,class_3222 a,NativeGastlyFogLens c,NativeGastlyFogLens.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F043 actual Fog Lens path");
        var skill=switch(ability){case LENS->Skill.FOG_LENS;case SHADE->Skill.GASTLY_NIGHT_SHADE;case FOLD->Skill.FOGFOLD;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeGastlyFogLens.Step.AIM:NativeGastlyFogLens.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeGastlyFogLens.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeGastlyFogLens.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&(r.state()==NativeGastlyFogLens.State.MISS||r.state()==NativeGastlyFogLens.State.ARMED||r.state()==NativeGastlyFogLens.State.CONSUMED))return Effect.CONSUMED;
            return r.state()==NativeGastlyFogLens.State.OFF||r.state()==NativeGastlyFogLens.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler fletchlingDirect(MinecraftServer s,class_3218 w,class_3222 a,NativeFletchlingDirect c,NativeFletchlingDirect.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F042 actual direct technique");
        var skill=ability==NativeFletchlingDirect.Skill.PECK?Skill.GALE_PECK:Skill.CLOSING_PASS;
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeFletchlingDirect.Step.AIM:NativeFletchlingDirect.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeFletchlingDirect.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeFletchlingDirect.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeFletchlingDirect.State.MISS)return Effect.CONSUMED;
            return r.state()==NativeFletchlingDirect.State.OFF||r.state()==NativeFletchlingDirect.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler fletchlingRally(MinecraftServer s,class_3218 w,class_3222 a,NativeFletchlingRallyChirp c){
        if(c==null)throw new IllegalArgumentException("missing F042 Rally Chirp");
        return bind(Skill.RALLY_CHIRP,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeFletchlingRallyChirp.Step.AIM:NativeFletchlingRallyChirp.Step.FINISH);
            if(p==Phase.START&&r==NativeFletchlingRallyChirp.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r==NativeFletchlingRallyChirp.State.APPLIED)return Effect.APPLIED;
            return r==NativeFletchlingRallyChirp.State.OFF||r==NativeFletchlingRallyChirp.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler dreepyLane(MinecraftServer s,class_3218 w,class_3222 a,NativeDreepyDriftline c,NativeDreepyDriftline.Technique ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F040 actual lane");
        var skill=ability==NativeDreepyDriftline.Technique.DRIFTLINE?Skill.DRIFTLINE:Skill.RETURN_LANE;
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeDreepyDriftline.Step.AIM:NativeDreepyDriftline.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeDreepyDriftline.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&(r.state()==NativeDreepyDriftline.State.MARKED||r.state()==NativeDreepyDriftline.State.RETURNED||r.state()==NativeDreepyDriftline.State.FALLBACK))
                return r.hits()>0?Effect.APPLIED:Effect.CONSUMED;
            return r.state()==NativeDreepyDriftline.State.OFF||r.state()==NativeDreepyDriftline.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler croagunkDirect(MinecraftServer s,class_3218 w,class_3222 a,NativeCroagunkDirectTechniques c,NativeCroagunkDirectTechniques.Technique ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F039 direct technique");
        var skill=ability==NativeCroagunkDirectTechniques.Technique.DRAIN?Skill.DRAIN_PUNCH:Skill.LOW_SWEEP;
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeCroagunkDirectTechniques.Step.AIM:NativeCroagunkDirectTechniques.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeCroagunkDirectTechniques.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeCroagunkDirectTechniques.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeCroagunkDirectTechniques.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeCroagunkDirectTechniques.State.OFF||r.state()==NativeCroagunkDirectTechniques.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler pressureVent(MinecraftServer s,class_3218 w,class_3222 a,NativeCroagunkPressureVent c){
        if(c==null)throw new IllegalArgumentException("missing Pressure Vent controller");
        return bind(Skill.PRESSURE_VENT,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.action(cue,t,p==Phase.START?CroagunkPressureVent.Step.AIM:CroagunkPressureVent.Step.VENT);
            if(p==Phase.START&&r.state()==CroagunkPressureVent.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==CroagunkPressureVent.State.CONSUMED)return r.targets()>0?Effect.APPLIED:Effect.CONSUMED;
            return r.state()==CroagunkPressureVent.State.OFF||r.state()==CroagunkPressureVent.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler sootheWind(MinecraftServer s,class_3218 w,class_3222 a,NativeChikoritaSootheWind c){
        if(c==null)throw new IllegalArgumentException("missing Soothe Wind controller");
        return bind(Skill.SOOTHE_WIND,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH&&p!=Phase.PULSE)return Effect.REFUSED;
            if(p==Phase.START){
                var r=c.cast(cue,t,ChikoritaSootheWind.Step.START,-1);
                return r.state()==ChikoritaSootheWind.State.WINDUP&&c.due(cue)==cue.due()?Effect.STARTED:
                    r.state()==ChikoritaSootheWind.State.UNKNOWN||r.state()==ChikoritaSootheWind.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
            }
            int ordinal=p==Phase.FINISH?0:1;
            var r=c.cast(cue,t,ChikoritaSootheWind.Step.PULSE,ordinal);
            if((r.state()==ChikoritaSootheWind.State.PULSED||r.state()==ChikoritaSootheWind.State.EMPTY)&&r.ordinal()==ordinal){
                if(ordinal==0)return c.due(cue)==t+20?Effect.MORE_PULSES:Effect.UNKNOWN;
                return r.state()==ChikoritaSootheWind.State.PULSED?Effect.APPLIED:Effect.NO_CHANGE;
            }
            return r.state()==ChikoritaSootheWind.State.UNKNOWN||r.state()==ChikoritaSootheWind.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler caterpieThread(MinecraftServer s,class_3218 w,class_3222 a,NativeCaterpieThreadLine c,CaterpieThreadLine.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing Caterpie Thread controller");
        var skill=ability==CaterpieThreadLine.Skill.STRING?Skill.STRING_SHOT:Skill.THREAD_REEL;
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?CaterpieThreadLine.Step.AIM:CaterpieThreadLine.Step.FINISH,ability);
            if(p==Phase.START&&r.status()==CaterpieThreadLine.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.status()==CaterpieThreadLine.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.status()==CaterpieThreadLine.State.MISS)return Effect.NO_CHANGE;
            return r.status()==CaterpieThreadLine.State.OFF||r.status()==CaterpieThreadLine.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler seedHarvest(MinecraftServer s,class_3218 w,class_3222 a,NativeBulbasaurSeedHarvest c,BulbasaurSeedHarvest.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing Bulbasaur seed controller");
        var skill=ability==BulbasaurSeedHarvest.Skill.SEED_SHOT?Skill.SEED_SHOT:Skill.HARVEST;
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?BulbasaurSeedHarvest.Step.AIM:BulbasaurSeedHarvest.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==BulbasaurSeedHarvest.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==BulbasaurSeedHarvest.State.SETTLED)return r.targets()>0?Effect.APPLIED:Effect.NO_CHANGE;
            if(p==Phase.FINISH&&r.state()==BulbasaurSeedHarvest.State.EMPTY)return Effect.NO_CHANGE;
            if(p==Phase.FINISH&&r.state()==BulbasaurSeedHarvest.State.BLOCKED_OVERGROW)return Effect.CLOSED_POLICY;
            return r.state()==BulbasaurSeedHarvest.State.UNKNOWN||r.state()==BulbasaurSeedHarvest.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler dewbudMend(MinecraftServer s,class_3218 w,class_3222 a,NativeBudewDewbudMend c){
        if(c==null)throw new IllegalArgumentException("missing Dewbud Mend controller");
        return bind(Skill.DEWBUD_MEND,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?BudewDewbudMend.Step.AIM:BudewDewbudMend.Step.FINISH);
            if(p==Phase.START&&r.state()==BudewDewbudMend.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==BudewDewbudMend.State.HEALED)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==BudewDewbudMend.State.EMPTY)return Effect.NO_CHANGE;
            return r.state()==BudewDewbudMend.State.OFF||r.state()==BudewDewbudMend.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler polarity(MinecraftServer s,class_3218 w,class_3222 a,NativeBeldumPolarity c,BeldumPolarity.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing Beldum polarity controller");
        var skill=switch(ability){case POSITIVE->Skill.POSITIVE_CHARGE;case NEGATIVE->Skill.NEGATIVE_CHARGE;case BREAK->Skill.FIELD_BREAK;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?BeldumPolarity.Step.AIM:BeldumPolarity.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==BeldumPolarity.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==BeldumPolarity.State.SETTLED)return r.targets()>0?Effect.APPLIED:Effect.NO_CHANGE;
            if(p==Phase.FINISH&&r.state()==BeldumPolarity.State.EMPTY)return Effect.NO_CHANGE;
            return r.state()==BeldumPolarity.State.UNKNOWN||r.state()==BeldumPolarity.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler supersonic(MinecraftServer s,class_3218 w,class_3222 a,NativeZubatSupersonic c){
        if(c==null)throw new IllegalArgumentException("missing Supersonic controller");
        return bind(Skill.SUPERSONIC,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH&&p!=Phase.DELIVERY)return Effect.REFUSED;
            var r=c.action(cue,t,p==Phase.START?ZubatSupersonic.Phase.SEND_AIM:p==Phase.FINISH?ZubatSupersonic.Phase.SEND:ZubatSupersonic.Phase.RETURN);
            if(p==Phase.START&&r.status()==ZubatSupersonic.Status.WINDUP&&c.pendingDue(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.status()==ZubatSupersonic.Status.SENT&&r.due()==cue.due()+13&&c.returnDue(cue)==r.due())return Effect.HIT_WITH_RETURN;
            if(p==Phase.DELIVERY&&r.status()==ZubatSupersonic.Status.ECHO)return Effect.MARKED;
            if(r.status()==ZubatSupersonic.Status.MISS||p==Phase.DELIVERY&&r.status()==ZubatSupersonic.Status.EMPTY)return Effect.NO_CHANGE;
            return r.status()==ZubatSupersonic.Status.OFF||r.status()==ZubatSupersonic.Status.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler echoLock(MinecraftServer s,class_3218 w,class_3222 a,NativeZubatSupersonic c){
        if(c==null)throw new IllegalArgumentException("missing Echo Lock controller");
        return bind(Skill.ECHO_LOCK,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.action(cue,t,p==Phase.START?ZubatSupersonic.Phase.LOCK_AIM:ZubatSupersonic.Phase.LOCK);
            if(p==Phase.START&&r.status()==ZubatSupersonic.Status.WINDUP&&c.pendingDue(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.status()==ZubatSupersonic.Status.LOCKED)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.status()==ZubatSupersonic.Status.MISS)return Effect.NO_CHANGE;
            return r.status()==ZubatSupersonic.Status.OFF||r.status()==ZubatSupersonic.Status.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler iceBeam(MinecraftServer s,class_3218 w,class_3222 a,NativeVanilliteIceBeam c,VanilliteIceBeam.Variant variant){
        if(c==null||variant==null)throw new IllegalArgumentException("missing Ice Beam controller/variant");
        var skill=variant==VanilliteIceBeam.Variant.BASE?Skill.ICE_BEAM:Skill.ICE_BEAM_NOZZLE;
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            if(c.previewVariant(t)!=variant)return Effect.REFUSED;
            var r=c.action(cue,t,p==Phase.START?VanilliteIceBeam.Step.AIM:VanilliteIceBeam.Step.FIRE);
            if(p==Phase.START&&r.state()==VanilliteIceBeam.State.AIMING){
                if(r.variant()!=variant||c.due(cue)!=cue.due()){c.revoke();return Effect.UNKNOWN;}
                return Effect.STARTED;
            }
            if(p==Phase.FINISH&&r.state()==VanilliteIceBeam.State.FIRED)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==VanilliteIceBeam.State.MISS)return Effect.NO_CHANGE;
            return r.state()==VanilliteIceBeam.State.OFF||r.state()==VanilliteIceBeam.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler wish(MinecraftServer s,class_3218 w,class_3222 a,NativeTogepiWish c){
        if(c==null)throw new IllegalArgumentException("missing Wish");
        return bind(Skill.WISH,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH&&p!=Phase.DELIVERY)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?TogepiWish.Step.AIM:p==Phase.FINISH?TogepiWish.Step.FINISH:TogepiWish.Step.RESOLVE);
            if(p==Phase.START&&r.state()==TogepiWish.State.WINDUP)return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==TogepiWish.State.PENDING&&r.due()==c.pendingDeliveryTick(cue))return Effect.DELAYED;
            if(p==Phase.DELIVERY&&r.state()==TogepiWish.State.HEALED)return Effect.APPLIED;
            if(p==Phase.DELIVERY&&r.state()==TogepiWish.State.EMPTY)return Effect.NO_CHANGE;
            return r.state()==TogepiWish.State.OFF||r.state()==TogepiWish.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler snowHollow(MinecraftServer s,class_3218 w,class_3222 a,NativeSnoruntSnowHollow c){
        if(c==null)throw new IllegalArgumentException("missing Snow Hollow");
        return bind(Skill.SNOW_HOLLOW,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?SnoruntSnowHollow.Step.AIM:SnoruntSnowHollow.Step.FINISH).state();
            if(p==Phase.START&&r==SnoruntSnowHollow.Status.AIMING)return Effect.STARTED;
            if(p==Phase.FINISH&&r==SnoruntSnowHollow.Status.PLACED)return Effect.APPLIED;
            return r==SnoruntSnowHollow.Status.OFF||r==SnoruntSnowHollow.Status.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler silkLine(MinecraftServer s,class_3218 w,class_3222 a,NativeSnomSilkLine c){
        if(c==null)throw new IllegalArgumentException("missing Silk Line");
        return bind(Skill.SILK_LINE,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.invoke(cue,t,p==Phase.START?SnomSilkLine.Step.AIM:SnomSilkLine.Step.FINISH).status();
            if(p==Phase.START&&r==SnomSilkLine.Status.AIMING)return Effect.STARTED;
            if(p==Phase.FINISH&&r==SnomSilkLine.Status.LAID)return Effect.APPLIED;
            return r==SnomSilkLine.Status.OFF||r==SnomSilkLine.Status.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler spikeVolley(MinecraftServer s,class_3218 w,class_3222 a,NativeShellderSpikeVolley c){
        if(c==null)throw new IllegalArgumentException("missing Spike Volley");
        return bind(Skill.SPIKE_VOLLEY,s,w,a,c::boundTo,(cue,p,t)->{
            if(p==Phase.START){
                var r=c.aim(cue,t);
                return r.status()==ShellderSpikeVolley.Status.AIMING?Effect.STARTED:
                    r.status()==ShellderSpikeVolley.Status.OFF||r.status()==ShellderSpikeVolley.Status.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
            }
            int elapsed=t-cue.due();
            if(elapsed<0||elapsed%ShellderSpikeVolley.INTERVAL!=0)return Effect.REFUSED;
            int ordinal=elapsed/ShellderSpikeVolley.INTERVAL;
            if(ordinal>3||p==Phase.FINISH&&ordinal!=0||p==Phase.PULSE&&ordinal==0)return Effect.REFUSED;
            var r=c.impact(cue,t,ordinal);
            if(r.status()==ShellderSpikeVolley.Status.HIT&&r.ordinal()==ordinal)
                return ordinal<2||ordinal==2&&r.fourthArmed()?Effect.MORE_PULSES:Effect.APPLIED;
            return r.status()==ShellderSpikeVolley.Status.OFF||r.status()==ShellderSpikeVolley.Status.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler shadowOut(MinecraftServer s,class_3218 w,class_3222 a,NativeSneaselShadowOut c){
        if(c==null)throw new IllegalArgumentException("missing Shadow Out");
        return bind(Skill.SHADOW_OUT,s,w,a,c::boundTo,(cue,p,t)->{
            var direction=cue.request().direction()==Direction.LEFT?TideSlidePolicy.Input.LEFT:
                cue.request().direction()==Direction.RIGHT?TideSlidePolicy.Input.RIGHT:null;
            if(direction==null)return Effect.REFUSED;
            var result=p==Phase.START?c.begin(cue,t,direction):c.finish(cue,t);
            if(p==Phase.START&&result==SneaselShadowOut.State.WINDUP)return Effect.STARTED;
            if(p==Phase.FINISH&&result==SneaselShadowOut.State.MOVED)return Effect.APPLIED; // native issuance only, passive escape waits for acknowledgement
            return result==SneaselShadowOut.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler ironBrace(MinecraftServer s,class_3218 w,class_3222 a,NativeAronIronBrace c){
        if(c==null)throw new IllegalArgumentException("missing Iron Brace");
        return bind(Skill.IRON_BRACE,s,w,a,c::boundTo,(cue,p,t)->{
            var result=c.cast(cue,t,p==Phase.START?AronIronBrace.Step.START:AronIronBrace.Step.FINISH).state();
            if(p==Phase.START&&result==AronIronBrace.State.WINDUP)return Effect.STARTED;
            if(p==Phase.FINISH&&result==AronIronBrace.State.ARMED)return Effect.APPLIED;
            return result==AronIronBrace.State.UNKNOWN||result==AronIronBrace.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::abandon);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;
    private final NativeRootBondEligibility ownership;private final Authority authority;private final PrivateCombatInputScheduler scheduler;
    private final NativeEarnedTalentLedger profiles;private final NativeRootBondEligibility.PrivateAdmission admitted;
    private final Object gateIdentity=new Object();
    private CorrectedRootBondEligibility corrected;private CorrectedRootBondEligibility.Verified correctedLast;
    private boolean busy,retired;private Scope dispatchScope,backgroundScope;
    private static final class Background{final BoundHandler handler;int last=-1;boolean ready;Background(BoundHandler h){handler=h;}}
    private final java.util.ArrayList<Background> background=new java.util.ArrayList<>();
    private ClassAuthority classAuthority;private NativeStage33PriestAid classAid;private NativeStage33ClassStrike classStrike;private NativeStage33GuardianAction classGuardian;private ClassSkill retainedClassSkill;private ClassScope retainedClass;private ClassCue classPending,classDispatch;
    private Phase classPhase;private int classLast=-1,classDispatchTick=-1;private boolean classStarted,classReady;
    private PrivateNativeCombatInputGate(MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility o,Authority h,NativeEarnedTalentLedger profiles,NativeRootBondEligibility.PrivateAdmission admitted){
        server=s;world=w;actor=a;ownership=o;authority=h;this.profiles=profiles;this.admitted=admitted;scheduler=new PrivateCombatInputScheduler(s!=null);
    }
    static PrivateNativeCombatInputGate candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 a,
            NativeRootBondEligibility.PrivateAdmission admission,Authority authority,Path roots)throws IOException{
        if(!on)return new PrivateNativeCombatInputGate(null,null,null,null,null,NativeEarnedTalentLedger.candidateProfileOnly(false,null,null,null,null),null);
        if(s==null||w==null||a==null||admission==null||authority==null||roots==null||!s.method_18854()||w.method_8503()!=s||a.method_37908()!=w)
            throw new IllegalArgumentException("exact private native gate scope");
        return new PrivateNativeCombatInputGate(s,w,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admission),authority,NativeEarnedTalentLedger.candidateProfileOnly(true,s,w,a,admission),admission);
    }
    static PrivateNativeCombatInputGate correctedCandidateOnly(MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility.PrivateAdmission admission,Authority authority,CorrectedRootBondEligibility.Authority bond,Path roots)throws IOException{
      if(s==null||w==null||a==null||admission==null||authority==null||bond==null||roots==null||!s.method_18854()||w.method_8503()!=s||a.method_37908()!=w)throw new IOException("exact corrected native combat gate scope");
      var owned=NativeRootBondEligibility.candidateOnly(true,s,roots,admission);var gate=new PrivateNativeCombatInputGate(s,w,a,owned,authority,NativeEarnedTalentLedger.candidateProfileOnly(false,null,null,null,null),admission);gate.corrected=new CorrectedRootBondEligibility(s,w,a,owned,RootBondPolicy.readExact(roots),bond);return gate;
    }
    private CorrectedNativeCombatValueAuthority values;
    boolean fieldV2(int t){return corrected!=null&&live(t)&&values!=null&&values.fieldV2();}
    boolean bindBase(CorrectedCombatBaseCurve base,int t){if(corrected==null||!live(t)||values!=null||base==null)return false;values=new CorrectedNativeCombatValueAuthority(this,base);return true;}
    boolean retainedBase(CorrectedNativeCombatValueAuthority candidate){return candidate!=null&&values==candidate&&!retired;}
    /** Actual typed source callers may use these exact gear-neutral B/H witnesses during a dispatched phase only. */
    CorrectedNativeCombatValueAuthority.Witness bondBase(Object cue,Skill skill,Phase phase,int t){
        if(values==null||!dispatchWitness(cue,skill,phase,t))return null;var b=selectedBond(t);var c=classScope(t);
        return b!=null&&c!=null&&b.role()==CorrectedRootBondEligibility.role(c.talents.role())&&b.profileSha().equals(c.talents.nativeProfileSha())&&b.profileRevision()==c.talents.profileRevision()?values.current(cue,c.talents,b.specimen(),b.family(),t):null;
    }
    CorrectedNativeCombatValueAuthority.Witness classBase(Object cue,ClassSkill skill,Phase phase,int t){
        if(values==null||!classDispatchWitness(cue,skill,phase,t))return null;var c=classScope(t);return c==null?null:values.current(cue,c.talents,null,null,t);
    }
    void retireBase(Object cue){if(values!=null)values.retire(cue);}
    Scope selectedScopeRead(int t){if(corrected==null||!live(t))return null;var a=authority.current(server,world,actor,t);var v=selectedBond(t);return a!=null&&v!=null&&v.matches(a,t)&&authority.exclusiveGate(a,gateIdentity,t)?a:null;}
    RootBondPolicy.Read selectionOwned(UUID specimen,int t){return corrected==null||!live(t)?null:ownership.correctedOwned(world,actor,t,specimen);}
    CorrectedSignatureAffinityWitness currentSignatureAffinity(int t){return corrected!=null&&live(t)&&!busy?CorrectedSignatureAffinityWitness.observe(corrected,world,actor,t):null;}
    CorrectedRootBondEligibility.Verified selectedBond(int t){return corrected==null||!live(t)?null:corrected.exact(t);}
    int due(Cue cue,Phase phase){return cue==null||phase==null?-1:scheduler.expectedTick(cue,phase);}
    boolean hasClassAt(int t){return live(t)&&retainedClassSkill!=null&&classScope(t)!=null;}
    Request previewBond(Object event,int t){if(event==null||!live(t)||busy)return null;busy=true;try{var s=scope(t);if(s==null)return null;var r=authority.accepted(s,event,t);return r!=null&&r.nativeAcceptedEvent()==event&&r.valid(s)&&s.same(scope(t))&&authority.previewAccepted(s,r,t)?r:null;}catch(RuntimeException|LinkageError ex){return null;}finally{busy=false;}}
    ClassRequest previewClass(Object event,int t){if(event==null||!live(t)||busy)return null;busy=true;try{var s=classScope(t);if(s==null)return null;var r=classAuthority.accepted(s,event,t);return r!=null&&r.valid()&&r.nativeEvent()==event&&(classGuardian!=null?r.skill().guardian!=null:r.skill()==retainedClassSkill)&&s.same(classScope(t))&&classAuthority.previewAccepted(s,r,t)?r:null;}catch(RuntimeException|LinkageError ex){return null;}finally{busy=false;}}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&server.method_3860()&&server.method_3828()&&server.method_43500()
        &&!server.method_3724()&&actor.method_37908()==world&&!actor.method_31481()&&actor.method_5805()
        &&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private Scope scope(int t){
        if(!live(t))return null;var a=authority.current(server,world,actor,t);
        if(a==null||!a.valid()||a.server()!=server||a.world()!=world||a.actor()!=actor||a.connection()!=actor.field_13987
            ||!a.account().equals(actor.method_5667()))return null;
        if(corrected!=null){var exact=corrected.exact(t);if(a.role()==Role.GUARDIAN_RESERVED||exact==null||!exact.matches(a,t))return null;
          if(correctedLast!=null&&!correctedLast.sameLoadout(exact)){scheduler.advance(t,null);retireBackground();correctedLast=exact;return null;}
          correctedLast=exact;return authority.exclusiveGate(a,gateIdentity,t)&&a.same(authority.current(server,world,actor,t))&&live(t)?a:null;}
        if(a.role()==Role.GUARDIAN||retainedClass!=null&&retainedClass.talents.correctedSelected())return null;
        var root=ownership.observe(world,actor,t,a.specimen());
        if(root.decision().reason()!=Reason.BASE_ELIGIBLE||!a.family().equals(root.decision().family())||root.ownership()==null
            ||root.ownership().session()!=a.session())return null;
        // Every selectable-role input now uses the actual stable earned native profile revision, not a caller-minted token.
        // Provisional Guardian has separate independently verified profile authority and no selectable legacy class alias.
        if(a.role()!=Role.GUARDIAN_RESERVED){
            var profile=profiles.current(t);
            if(profile==null||a.profile()!=profile||profile.session()!=a.session()||profile.profile().role()!=root.role())return null;
        }
        boolean role=switch(a.role()){
            case WARRIOR -> root.role()==PlayerClass.WARRIOR;
            case HUNTER -> root.role()==PlayerClass.HUNTER;
            case ROGUE -> root.role()==PlayerClass.ROGUE;
            case MAGE -> root.role()==PlayerClass.MAGE;
            case PRIEST -> root.role()==PlayerClass.PRIEST;
            case GUARDIAN_RESERVED -> "F033".equals(a.family())&&authority.reservedGuardian(a,t);
            case GUARDIAN -> false;
        };
        if(a.role()==Role.GUARDIAN_RESERVED&&retainedClass!=null&&retainedClass.talents.correctedSelected())return null;
        if(!role||!authority.exclusiveGate(a,gateIdentity,t)||!a.same(authority.current(server,world,actor,t))
            ||a.role()==Role.GUARDIAN_RESERVED&&!authority.reservedGuardian(a,t)||!live(t))return null;
        return a;
    }
    /** Opaque gate reference for the external exclusive admission owner; not an authority itself. */
    Object identity(){return gateIdentity;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
    /** The same authenticated native earned revision that selectable-role scope providers must return. */
    NativeEarnedTalentLedger.Revision profileRevision(int tick){return live(tick)?profiles.current(tick):null;}
    private ClassScope classScope(int t){
        if(!live(t)||classAuthority==null||retainedClassSkill==null)return null;var s=classAuthority.current(server,world,actor,t);
        if(s==null||s.talents==null||s.talents.role()!=retainedClassSkill.role||!s.talents.account().equals(actor.method_5667())||!s.talents.current(server,world,actor,s.session,s.life,s.profile,s.room,t)||!classAuthority.exclusiveGate(s,gateIdentity,t))return null;
        if(s.talents.correctedSelected()){if(admitted==null||admitted.current(server,world,actor,t)!=s.session||!s.same(classAuthority.current(server,world,actor,t)))return null;return s;}
        var profile=profiles.current(t);
        if(profile==null||s.profile!=profile||profile.session()!=s.session||profile.profile().role().ordinal()+1!=retainedClassSkill.role||profile.profile().level()!=s.talents.level()||profile.profile().xp()!=s.talents.xp()||!s.same(classAuthority.current(server,world,actor,t)))return null;
        return s;
    }
    boolean retainClassAid(ClassAuthority h,NativeStage33PriestAid aid,int t){
        if(!live(t)||busy||h==null||aid==null||!aid.boundTo(server,world,actor)||classAid!=null||classStrike!=null||classGuardian!=null)return false;
        busy=true;try{classAuthority=h;retainedClassSkill=ClassSkill.PRIEST_AID;var s=classScope(t);if(s==null){classAuthority=null;retainedClassSkill=null;return false;}
            classAid=aid;retainedClass=s;classLast=-1;classReady=false;return true;
        }catch(RuntimeException|LinkageError ex){retireClass();return false;}finally{busy=false;}
    }
    boolean retainClassStrike(ClassAuthority h,NativeStage33ClassStrike strike,ClassSkill skill,int t){
        if(!live(t)||busy||h==null||strike==null||skill==null||skill.strike==null||!strike.boundTo(server,world,actor)||classAid!=null||classStrike!=null||classGuardian!=null)return false;
        busy=true;try{classAuthority=h;retainedClassSkill=skill;var s=classScope(t);if(s==null){classAuthority=null;retainedClassSkill=null;return false;}
            classStrike=strike;retainedClass=s;classLast=-1;classReady=false;return true;
        }catch(RuntimeException|LinkageError ex){retireClass();return false;}finally{busy=false;}
    }
    boolean retainClassGuardian(ClassAuthority h,NativeStage33GuardianAction guardian,int t){
        if(!live(t)||busy||h==null||guardian==null||!guardian.boundTo(server,world,actor)||classAid!=null||classStrike!=null||classGuardian!=null)return false;
        busy=true;try{classAuthority=h;retainedClassSkill=ClassSkill.GUARDIAN_BRACE;var s=classScope(t);if(s==null||!s.talents.correctedSelected()){classAuthority=null;retainedClassSkill=null;return false;}classGuardian=guardian;retainedClass=s;classLast=-1;classReady=false;return true;}
        catch(RuntimeException|LinkageError ex){retireClass();return false;}finally{busy=false;}}
    boolean classGuardObserved(NativeStage33ClassGuardDebit.Hit hit,int t){
        if(!live(t)||busy||hit==null||retainedClassSkill!=ClassSkill.WARRIOR_FRONT_GUARD||classStrike==null)return false;
        busy=true;try{return advanceClass(t)&&classStrike.observeGuard(hit,t);}catch(RuntimeException|LinkageError ex){retireClass();return false;}finally{busy=false;}
    }
    NativeStage33ClassStrike.HunterHit takeNativeHunterHit(ClassCue cue,int t){
        if(!live(t)||busy||cue==null||cue.request.skill!=ClassSkill.HUNTER_AIM||classStrike==null||retainedClassSkill!=ClassSkill.HUNTER_AIM)return null;
        return classStrike.takeNativeHunterHit(cue,t);
    }
    private boolean classRecovery(int t){return classAid!=null&&classAid.recovering(t)||classStrike!=null&&classStrike.recovering(t)||classGuardian!=null&&classGuardian.recovering(t);}
    private void retireClass(){
        var aid=classAid;var strike=classStrike;var guardian=classGuardian;classAid=null;classStrike=null;classGuardian=null;classAuthority=null;retainedClassSkill=null;retainedClass=null;classPending=null;classDispatch=null;classPhase=null;classStarted=false;classReady=false;classLast=-1;
        if(aid!=null)aid.revoke();if(strike!=null)strike.revoke();if(guardian!=null)guardian.revoke();
    }
    private boolean advanceClass(int t){
        if(classAid==null&&classStrike==null&&classGuardian==null)return false;var s=classScope(t);
        if(s==null||retainedClass==null||!retainedClass.same(s)||classAid!=null&&!classAid.boundTo(server,world,actor)||classStrike!=null&&!classStrike.boundTo(server,world,actor)||classGuardian!=null&&!classGuardian.boundTo(server,world,actor)||classLast>=0&&(t<classLast||t>classLast+1)||classPending!=null&&t>(classStarted?classPending.due:classPending.start)){retireClass();return false;}
        if(t==classLast)return classReady;classLast=t;classReady=classAid!=null?classAid.advance(t):classGuardian!=null?classGuardian.advance(t):classStrike.advance(t);return classReady;
    }
    ClassStage stageClassAid(Object nativeEvent,int t){return stageClassSkill(nativeEvent,t);}
    ClassStage stageClassSkill(Object nativeEvent,int t){
        if(!live(t))return new ClassStage(State.OFF,null);if(busy)return new ClassStage(State.BUSY,null);if(nativeEvent==null)return new ClassStage(State.INVALID,null);
        busy=true;try{if(!advanceClass(t))return new ClassStage(State.STALE,null);if(classPending!=null||classRecovery(t))return new ClassStage(State.BUSY,null);
            var s=classScope(t);var r=s==null?null:classAuthority.accepted(s,nativeEvent,t);
            if(r==null||!r.valid()||r.nativeEvent!=nativeEvent||(classGuardian!=null?r.skill.guardian==null:r.skill!=retainedClassSkill)||!s.same(classScope(t))||!classAuthority.previewAccepted(s,r,t))return new ClassStage(State.INVALID,null);
            int windup=classAid!=null?NativeStage33PriestAid.CAST:classGuardian!=null?r.skill.guardian.cast:classStrike.previewWindup(retainedClassSkill.strike,t);if(windup<3)return new ClassStage(State.STALE,null);
            State reserved=scheduler.reserveClassAction(r.id,r.nativeEvent,t);if(reserved!=State.STAGED)return new ClassStage(reserved,null);
            classPending=new ClassCue(s,r,t,windup);classStarted=false;return new ClassStage(State.STAGED,classPending);
        }catch(RuntimeException|LinkageError ex){retireClass();return new ClassStage(State.UNKNOWN,null);}finally{busy=false;}
    }
    State dispatchClassAid(ClassCue cue,Phase p,int t){return dispatchClassSkill(cue,p,t);}
    State dispatchClassSkill(ClassCue cue,Phase p,int t){
        if(!live(t))return State.OFF;if(busy)return State.BUSY;if(cue==null||p==null||p!=Phase.START&&p!=Phase.FINISH)return State.INVALID;
        if(cue!=classPending)return State.REPLAY;busy=true;
        try{if(!advanceClass(t)||cue!=classPending)return State.STALE;var s=classScope(t);
            if(s==null||!cue.scope.same(s)){retireClass();return State.STALE;}
            if(p==Phase.START&&(classStarted||t!=cue.start)||p==Phase.FINISH&&!classStarted)return State.REPLAY;
            if(p==Phase.FINISH&&t<cue.due)return State.WAIT;
            if(p==Phase.FINISH&&t!=cue.due){retireClass();return State.EXPIRED;}
            var r=classAuthority.accepted(s,cue.request.nativeEvent,t);
            if(r==null||!r.same(cue.request)||!classAuthority.stillAccepted(s,r,p,t)||!s.same(classScope(t))){retireClass();return State.STALE;}
            classDispatch=cue;classPhase=p;classDispatchTick=t;
            String nativeResult=classAid!=null?classAid.cast(cue,t,p==Phase.START?NativeStage33PriestAid.Step.AIM:NativeStage33PriestAid.Step.FINISH).state().name():classGuardian!=null?classGuardian.cast(cue,cue.request.skill.guardian,p==Phase.START?NativeStage33GuardianAction.Step.AIM:NativeStage33GuardianAction.Step.FINISH,t).name():classStrike.cast(cue,retainedClassSkill.strike,t,p==Phase.START?NativeStage33ClassStrike.Step.AIM:NativeStage33ClassStrike.Step.FINISH).state().name();
            if(p==Phase.START&&"WINDUP".equals(nativeResult)&&(classAid!=null?classAid.due(cue):classGuardian!=null?classGuardian.due(cue):classStrike.due(cue))==cue.due){classStarted=true;return State.STARTED;}
            if(p==Phase.FINISH&&("HEALED".equals(nativeResult)||"HIT".equals(nativeResult)||"GUARDED".equals(nativeResult)||"FOCUSED".equals(nativeResult)||"CONSUMED".equals(nativeResult))){classPending=null;classStarted=false;return "CONSUMED".equals(nativeResult)?State.CONSUMED:State.APPLIED;}
            if("REFUSED".equals(nativeResult)){classPending=null;classStarted=false;return State.REFUSED;}
            retireClass();return State.UNKNOWN;
        }catch(RuntimeException|LinkageError ex){retireClass();return State.UNKNOWN;}finally{classDispatch=null;classPhase=null;classDispatchTick=-1;busy=false;}
    }
    boolean classDispatchWitness(Object cue,ClassSkill skill,Phase phase,int tick){
        return busy&&live(tick)&&classDispatch!=null&&classDispatch==cue&&classDispatch.request.skill==skill&&classPhase==phase&&classDispatchTick==tick&&classAuthority!=null&&classDispatch.scope.same(classScope(tick));
    }
    /** Host retains only concrete typed controller families, never packet-supplied generic tick callbacks. */
    boolean retainSouthernBackground(Handler h,int t){
        if(!live(t)||busy||!(h instanceof BoundHandler b)||!(b.skill.southern()||b.controller instanceof NativeStarlyFlockline||b.controller instanceof NativeSwinubScentline||b.controller instanceof NativeZoruaMirage||b.controller instanceof NativeLitwickField||b.controller instanceof NativePiplupRanged)||b.tick==null||!b.bound(server,world,actor))return false;
        busy=true;try{var scope=scope(t);if(scope==null||!b.skill.family.equals(scope.family())||b.skill.role!=scope.role())return false;
            if(backgroundScope!=null&&!backgroundScope.same(scope))retireBackground();backgroundScope=scope;
            for(var old:background)if(old.handler.controller==b.controller)return old.handler.skill.family.equals(b.skill.family)&&old.handler.bound(server,world,actor);
            if(background.size()>=16)return false;background.add(new Background(b));return true;
        }catch(RuntimeException|LinkageError ex){close();return false;}finally{busy=false;}}
    private void retireBackground(){
        for(var b:background)try{b.handler.cancel();}catch(RuntimeException|LinkageError ex){retired=true;}
        background.clear();backgroundScope=null;
    }
    private boolean advanceBackground(Scope s,int t){
        if(background.isEmpty())return true;
        if(s==null||backgroundScope==null||!backgroundScope.same(s)){retireBackground();return false;}
        for(var b:background){
            if(!b.handler.bound(server,world,actor)||b.last>=0&&(t<b.last||t>b.last+1)){retireBackground();return false;}
            if(b.last==t)continue;b.last=t;b.ready=b.handler.tick.run(t);
            if(!b.handler.bound(server,world,actor)||!live(t)||!s.same(scope(t))){retireBackground();return false;}
        }
        return !retired;
    }
    private boolean backgroundReady(BoundHandler h,int t){
        if(h.tick==null)return !h.skill.background(); // delayed marker/effects cannot escape their tick owner
        for(var b:background)if(b.handler.controller==h.controller)return b.last==t&&b.ready&&b.handler.bound(server,world,actor);
        return false;
    }
    Stage stage(Object nativeEvent,Handler handler,int t){
        if(!live(t))return new Stage(State.OFF,null);
        if(busy)return new Stage(State.BUSY,null);
        if(nativeEvent==null||!(handler instanceof BoundHandler bound)||!bound.bound(server,world,actor))return new Stage(State.INVALID,null);
        busy=true;
        try{
            if(classPending!=null){advanceClass(t);if(classPending!=null)return new Stage(State.BUSY,null);}if(classRecovery(t))return new Stage(State.BUSY,null);
            var s=scope(t);if(s==null){scheduler.advance(t,null);retireBackground();return new Stage(State.STALE,null);}
            if((bound.skill.southern()||bound.controller instanceof NativeStarlyFlockline||bound.controller instanceof NativeSwinubScentline||bound.controller instanceof NativeZoruaMirage||bound.controller instanceof NativeLitwickField||bound.controller instanceof NativePiplupRanged)&&(!advanceBackground(s,t)||!backgroundReady(bound,t)))return new Stage(State.STALE,null);
            var r=authority.accepted(s,nativeEvent,t);
            if(r==null||r.nativeAcceptedEvent()!=nativeEvent||!r.valid(s)||!s.same(scope(t))||!authority.previewAccepted(s,r,t))
                return new Stage(State.INVALID,null);
            return scheduler.stage(s,r,bound,t);
        }catch(RuntimeException|LinkageError uncertain){close();return new Stage(State.OFF,null);}
        finally{busy=false;}
    }
    State dispatch(Cue cue,Phase phase,int t){
        if(server==null||!server.method_18854())return State.OFF;
        if(busy)return State.BUSY;
        if(!live(t)){if(!retired)close();return State.OFF;}
        if(cue==null||phase==null)return State.INVALID;if(classPending!=null)return State.BUSY;
        busy=true;
        try{
            var s=scope(t);
            if(s==null){scheduler.advance(t,null);retireBackground();return State.STALE;}
            if((cue.request().skill().southern()||cue.handler() instanceof BoundHandler north&&(north.controller instanceof NativeStarlyFlockline||north.controller instanceof NativeSwinubScentline||north.controller instanceof NativeZoruaMirage||north.controller instanceof NativeLitwickField||north.controller instanceof NativePiplupRanged))&&(!advanceBackground(s,t)||!(cue.handler() instanceof BoundHandler b)||!backgroundReady(b,t))){scheduler.invalidate(cue,t);return State.STALE;}
            // Early completion never reaches a native handler or independent accepted completion callback.
            int expected=scheduler.expectedTick(cue,phase);
            if(phase!=Phase.START&&expected>=0&&t<expected)return scheduler.dispatch(cue,s,cue.request(),phase,t);
            var r=authority.accepted(s,cue.request().nativeAcceptedEvent(),t);
            if(r==null||!r.valid(s)||!r.same(cue.request())||!s.same(scope(t))||!authority.stillAccepted(s,r,phase,t)){
                scheduler.invalidate(cue,t);scheduler.advance(t,s);return State.STALE;
            }
            dispatchScope=s;
            return scheduler.dispatch(cue,s,r,phase,t);
        }catch(RuntimeException|LinkageError uncertain){close();return State.UNKNOWN;}
        finally{dispatchScope=null;busy=false;}
    }
    /** Root-specific accepted-input authority may inspect this exact currently executing minted cue.
     * It is not evidence of a completed ability, nor an authentication grant. */
    boolean dispatchWitness(Object cue,Skill skill,Phase phase,int tick){
        return busy&&live(tick)&&dispatchScope!=null&&dispatchScope.connection()==actor.field_13987
            &&authority.exclusiveGate(dispatchScope,gateIdentity,tick)&&scheduler.dispatchWitness(cue,skill,phase,tick,dispatchScope);
    }
    /** For existing original direct-attack handlers: same native event, not an invented replacement cue. */
    boolean dispatchEventWitness(Object nativeEvent,Skill skill,Phase phase,int tick){
        return busy&&live(tick)&&dispatchScope!=null&&dispatchScope.connection()==actor.field_13987
            &&authority.exclusiveGate(dispatchScope,gateIdentity,tick)&&scheduler.dispatchEventWitness(nativeEvent,skill,phase,tick,dispatchScope);
    }
    void advance(int t){
        if(server==null||!server.method_18854()||busy)return;
        if(!live(t)){close();return;}
        busy=true;try{if(values!=null)values.prune(t);var s=scope(t);scheduler.advance(t,s);advanceBackground(s,t);if(classAid!=null||classStrike!=null||classGuardian!=null)advanceClass(t);}catch(RuntimeException|LinkageError uncertain){close();}finally{busy=false;}
    }
    void close(){if(server!=null&&server.method_18854()){retired=true;correctedLast=null;dispatchScope=null;if(values!=null)values.close();scheduler.close();retireBackground();retireClass();profiles.revoke();}}
}
