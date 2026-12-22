package origins.partybond.root;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
public final class PrivateNativeCombatInputGateTest{
    public static void main(String[] ignored)throws Exception{
        var c=PrivateNativeCombatInputGate.candidateOnly(false,null,null,null,null,null,null);
        if(c.stage(new Object(),null,0).state()!=State.OFF||c.dispatch(null,Phase.START,0)!=State.OFF
            ||c.dispatchWitness(new Object(),Skill.SHELL_GUARD,Phase.START,0)||c.profileRevision(0)!=null||c.retainSouthernBackground(null,0)||c.retainClassAid(null,null,0)||c.retainClassStrike(null,null,null,0)||c.retainClassGuardian(null,null,0)||c.classGuardObserved(null,0)||c.stageClassAid(null,0).state()!=State.OFF||c.dispatchClassAid(null,Phase.START,0)!=State.OFF||c.classDispatchWitness(new Object(),PrivateNativeCombatInputGate.ClassSkill.PRIEST_AID,Phase.START,0))throw new AssertionError();
        var mapped=new java.util.HashSet<Skill>();
        for(var k:NativeSouthernDirect.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeGibleArea.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeGrowlitheArea.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeHoundourPen.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeLarvitarBraceMaul.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeLarvitarScree.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeSouthernHealing.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeNumelPinArea.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativePetililWard.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativePonytaField.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeSandileCrossing.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeSouthernChargeArea.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeTrapinchPit.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeVulpixFire.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeParasPatch.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeDiglettArea.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeSouthernPaceStep.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeSouthernWeakenCast.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        for(var k:NativeSouthernDashStrike.Skill.values()){var sk=PrivateNativeCombatInputGate.southernRoute(k);if(sk==null||sk.windup!=k.cast||!mapped.add(sk))throw new AssertionError();}
        if(mapped.size()!=70)throw new AssertionError("native southern enum routes: "+mapped.size());
        try{PrivateNativeCombatInputGate.southernDirect(null,null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.southernParasPatch(null,null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.southernHappinyPatchUpTRIAGE(null,null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(Skill.SOUTH_CHOMP.windup!=5||Skill.SOUTH_CHOMP.role!=Role.ROGUE||Skill.SOUTH_FOXFIRE.windup!=12||!Skill.SOUTH_FOXFIRE.background()||Skill.SOUTH_BURROW_SLIP.background())throw new AssertionError();
        try{PrivateNativeCombatInputGate.shellGuard(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.tideSlide(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.braveStance(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.ironBrace(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.suckerPunch(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.wicklight(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.astonish(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.raltsWard(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(c.dispatchEventWitness(new Object(),Skill.SUCKER_PUNCH,Phase.START,0))throw new AssertionError();
        try{PrivateNativeCombatInputGate.divingRescue(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(Skill.DIVING_RESCUE.windup!=7||Skill.DIVING_RESCUE.role!=Role.PRIEST)throw new AssertionError();
        try{PrivateNativeCombatInputGate.shadowOut(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(Skill.SHADOW_OUT.windup!=4||Skill.SHADOW_OUT.role!=Role.ROGUE)throw new AssertionError();
        try{PrivateNativeCombatInputGate.spikeVolley(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(Skill.SPIKE_VOLLEY.windup!=7||Skill.SPIKE_VOLLEY.role!=Role.HUNTER)throw new AssertionError();
        try{PrivateNativeCombatInputGate.silkLine(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.snowHollow(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.wish(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(Skill.SILK_LINE.windup!=7||Skill.SILK_LINE.role!=Role.MAGE||Skill.SNOW_HOLLOW.windup!=8||Skill.SNOW_HOLLOW.role!=Role.MAGE
            ||Skill.WISH.windup!=8||Skill.WISH.role!=Role.PRIEST||c.dispatch(null,Phase.DELIVERY,0)!=State.OFF
            ||c.dispatchWitness(new Object(),Skill.WISH,Phase.DELIVERY,0))throw new AssertionError();
        try{PrivateNativeCombatInputGate.iceBeam(null,null,null,null,VanilliteIceBeam.Variant.BASE);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(Skill.ICE_BEAM.windup!=9||Skill.ICE_BEAM_NOZZLE.windup!=6||Skill.ICE_BEAM.role!=Role.MAGE||Skill.ICE_BEAM_NOZZLE.role!=Role.MAGE)throw new AssertionError();
        try{PrivateNativeCombatInputGate.supersonic(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.echoLock(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(Skill.SUPERSONIC.windup!=4||Skill.ECHO_LOCK.windup!=8||Skill.SUPERSONIC.role!=Role.HUNTER||Skill.ECHO_LOCK.role!=Role.HUNTER)throw new AssertionError();
        try{PrivateNativeCombatInputGate.polarity(null,null,null,null,BeldumPolarity.Skill.POSITIVE);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(Skill.POSITIVE_CHARGE.windup!=5||Skill.NEGATIVE_CHARGE.windup!=5||Skill.FIELD_BREAK.windup!=11
            ||Skill.POSITIVE_CHARGE.role!=Role.MAGE||Skill.NEGATIVE_CHARGE.role!=Role.MAGE||Skill.FIELD_BREAK.role!=Role.MAGE)throw new AssertionError();
        try{PrivateNativeCombatInputGate.dewbudMend(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(Skill.DEWBUD_MEND.windup!=5||Skill.DEWBUD_MEND.role!=Role.PRIEST)throw new AssertionError();
        try{PrivateNativeCombatInputGate.seedHarvest(null,null,null,null,BulbasaurSeedHarvest.Skill.SEED_SHOT);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(Skill.SEED_SHOT.windup!=5||Skill.HARVEST.windup!=11||Skill.SEED_SHOT.role!=Role.MAGE||Skill.HARVEST.role!=Role.MAGE)throw new AssertionError();
        try{PrivateNativeCombatInputGate.caterpieThread(null,null,null,null,CaterpieThreadLine.Skill.STRING);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(Skill.STRING_SHOT.windup!=5||Skill.THREAD_REEL.windup!=8||Skill.STRING_SHOT.role!=Role.HUNTER||Skill.THREAD_REEL.role!=Role.HUNTER)throw new AssertionError();
        try{PrivateNativeCombatInputGate.sootheWind(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(Skill.SOOTHE_WIND.windup!=7||Skill.SOOTHE_WIND.role!=Role.PRIEST)throw new AssertionError();
        try{PrivateNativeCombatInputGate.pressureVent(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(Skill.FUECOCO_SPARK_SYLLABLE.windup!=5||Skill.FUECOCO_SPARK_SYLLABLE.role!=Role.MAGE)throw new AssertionError();
        if(Skill.ANSWERING_ARC.windup!=8||Skill.ANSWERING_ARC.role!=Role.MAGE)throw new AssertionError();
        if(Skill.SCALDING_REST.windup!=6||Skill.SCALDING_REST.role!=Role.MAGE)throw new AssertionError();
        if(Skill.FURNACE_CHORUS.windup!=13||Skill.FURNACE_CHORUS.role!=Role.MAGE)throw new AssertionError();
        if(Skill.EKANS_NEEDLE_FANG.windup!=4||Skill.EKANS_NEEDLE_FANG.role!=Role.ROGUE)throw new AssertionError();
        if(Skill.EKANS_CONSTRICT.windup!=8||Skill.EKANS_CONSTRICT.role!=Role.ROGUE)throw new AssertionError();
        if(Skill.EKANS_VENOM_TURN.windup!=5||Skill.EKANS_VENOM_TURN.role!=Role.ROGUE)throw new AssertionError();
        if(Skill.GUARDIAN_RUBBLE_FAN.windup!=8||Skill.GUARDIAN_RUBBLE_FAN.role!=Role.GUARDIAN_RESERVED)throw new AssertionError();
        if(Skill.DEINO_PROBE_BASE.windup!=7||Skill.DEINO_PROBE_BASE.role!=Role.WARRIOR)throw new AssertionError();
        if(Skill.DEINO_PROBE_READ.windup!=4||Skill.DEINO_PROBE_READ.role!=Role.WARRIOR)throw new AssertionError();
        if(Skill.DEINO_CLAMP_BASE.windup!=11||Skill.DEINO_CLAMP_BASE.role!=Role.WARRIOR)throw new AssertionError();
        if(Skill.DEINO_CLAMP_READ.windup!=8||Skill.DEINO_CLAMP_READ.role!=Role.WARRIOR)throw new AssertionError();
        if(Skill.CYNDAQUIL_EMBER_QUILLS.windup!=3||Skill.CYNDAQUIL_EMBER_QUILLS.role!=Role.ROGUE)throw new AssertionError();
        if(Skill.CHERUBI_FRUIT_MEND.windup!=4||Skill.CHERUBI_FRUIT_MEND.role!=Role.PRIEST)throw new AssertionError();
        if(Skill.CHARMANDER_EMBER_BASE.windup!=5||Skill.CHARMANDER_EMBER_BASE.role!=Role.MAGE)throw new AssertionError();
        if(Skill.CHARMANDER_EMBER_HOT.windup!=8||Skill.CHARMANDER_EMBER_HOT.role!=Role.MAGE)throw new AssertionError();
        if(Skill.CHARMANDER_FIRELINE_BASE.windup!=7||Skill.CHARMANDER_FIRELINE_BASE.role!=Role.MAGE)throw new AssertionError();
        if(Skill.CHARMANDER_FIRELINE_HOT.windup!=10||Skill.CHARMANDER_FIRELINE_HOT.role!=Role.MAGE)throw new AssertionError();
        if(Skill.CHARMANDER_HEAT_VENT.windup!=4||Skill.CHARMANDER_HEAT_VENT.role!=Role.MAGE)throw new AssertionError();
        if(Skill.CHARMANDER_TAILFLARE.windup!=11||Skill.CHARMANDER_TAILFLARE.role!=Role.MAGE)throw new AssertionError();
        if(Skill.CLIFF_RAM_STRIKE.windup!=6||Skill.CLIFF_RAM_STRIKE.role!=Role.WARRIOR)throw new AssertionError();
        if(Skill.DRAGON_CLAW.windup!=5||Skill.ROCK_FURROW.windup!=7||Skill.NOTCHED_CLEAVE.windup!=11||Skill.DRAGON_CLAW.role!=Role.WARRIOR||Skill.ROCK_FURROW.role!=Role.WARRIOR||Skill.NOTCHED_CLEAVE.role!=Role.WARRIOR)throw new AssertionError();
        if(Skill.WEEDLE_POISON_STING.windup!=3||Skill.VENOM_SILK_SLASH.windup!=4||Skill.SPLIT_DOSE.windup!=5||Skill.PINPOINT_VENOM.windup!=7||Skill.WEEDLE_POISON_STING.role!=Role.ROGUE||Skill.VENOM_SILK_SLASH.role!=Role.ROGUE||Skill.SPLIT_DOSE.role!=Role.ROGUE||Skill.PINPOINT_VENOM.role!=Role.ROGUE)throw new AssertionError();
        if(Skill.GUARDIAN_RAZOR_LEAF.windup!=4||Skill.GUARDIAN_RAZOR_LEAF.role!=Role.GUARDIAN_RESERVED)throw new AssertionError();
        if(Skill.TWIN_TAIL_CUT.windup!=7||Skill.TWIN_TAIL_CUT.role!=Role.ROGUE)throw new AssertionError();
        if(Skill.SCREE_PECK.windup!=4||Skill.FEATHER_WAKE.windup!=5||Skill.TALON_HALT.windup!=2||Skill.TERRITORY_SWEEP.windup!=8||Skill.RECLAIM_SHOT.windup!=9||Skill.SCREE_PECK.role!=Role.HUNTER||Skill.FEATHER_WAKE.role!=Role.HUNTER||Skill.TALON_HALT.role!=Role.HUNTER||Skill.TERRITORY_SWEEP.role!=Role.HUNTER||Skill.RECLAIM_SHOT.role!=Role.HUNTER)throw new AssertionError();
        if(Skill.PSYSHOCK.windup!=5||Skill.CELL_SPLIT.windup!=6||Skill.VISCOUS_LENS.windup!=4||Skill.PRESSURE_COLLAPSE.windup!=9||Skill.PSYSHOCK.role!=Role.MAGE||Skill.CELL_SPLIT.role!=Role.MAGE||Skill.VISCOUS_LENS.role!=Role.MAGE||Skill.PRESSURE_COLLAPSE.role!=Role.MAGE)throw new AssertionError();
        if(Skill.STUN_SPORE.windup!=5||Skill.STUN_SPORE.role!=Role.PRIEST||Skill.SPORE_BED.windup!=6||Skill.SPORE_BED.role!=Role.PRIEST)throw new AssertionError();
        if(Skill.SIGNAL_FLASH.windup!=3||Skill.SPARK_RAKE.windup!=3||Skill.PURSUIT_CURRENT.windup!=7||Skill.SIGNAL_FLASH.role!=Role.ROGUE||Skill.SPARK_RAKE.role!=Role.ROGUE||Skill.PURSUIT_CURRENT.role!=Role.ROGUE)throw new AssertionError();
        if(Skill.CROSS_CUT.windup!=0||Skill.COUNTER_CUT.windup!=3||Skill.CARVE_ARC.windup!=10||Skill.CROSS_CUT.role!=Role.ROGUE||Skill.COUNTER_CUT.role!=Role.ROGUE||Skill.CARVE_ARC.role!=Role.ROGUE)throw new AssertionError();
        if(Skill.FEATHER_STAKE.windup!=6||Skill.ROWLET_LEAF_DART.windup!=5||Skill.FAN_OF_LEAVES.windup!=7||Skill.RETURN_QUILL.windup!=9||Skill.FEATHER_STAKE.role!=Role.HUNTER||Skill.ROWLET_LEAF_DART.role!=Role.HUNTER||Skill.FAN_OF_LEAVES.role!=Role.HUNTER||Skill.RETURN_QUILL.role!=Role.HUNTER)throw new AssertionError();
        if(Skill.ROOKIDEE_PECK.windup!=0||Skill.FEATHER_RUSH.windup!=9||Skill.POWER_TRIP.windup!=7||Skill.ROOKIDEE_PECK.role!=Role.WARRIOR||Skill.FEATHER_RUSH.role!=Role.WARRIOR||Skill.POWER_TRIP.role!=Role.WARRIOR)throw new AssertionError();
        if(Skill.RIOLU_FORCE_PALM.windup!=3||Skill.VACUUM_WAVE.windup!=5||Skill.AURA_HAMMER.windup!=8||Skill.RIOLU_FORCE_PALM.role!=Role.WARRIOR||Skill.VACUUM_WAVE.role!=Role.WARRIOR||Skill.AURA_HAMMER.role!=Role.WARRIOR)throw new AssertionError();
        if(Skill.SPARK_SHOT.windup!=4||Skill.PICHU_NUZZLE.windup!=3||Skill.SHORTOUT.windup!=8||Skill.SPARK_SHOT.role!=Role.MAGE||Skill.PICHU_NUZZLE.role!=Role.MAGE||Skill.SHORTOUT.role!=Role.MAGE)throw new AssertionError();
        if(Skill.NIGHT_POWDER.windup!=6||Skill.ODDISH_ABSORB.windup!=5||Skill.ACID_VEIL.windup!=7||Skill.NIGHT_POWDER.role!=Role.MAGE||Skill.ODDISH_ABSORB.role!=Role.MAGE||Skill.ACID_VEIL.role!=Role.MAGE)throw new AssertionError();
        if(Skill.COTTON_SPORE.windup!=6||Skill.WOOL_DRESSING.windup!=4||Skill.COTTON_SPORE.role!=Role.PRIEST||Skill.WOOL_DRESSING.role!=Role.PRIEST)throw new AssertionError();
        if(Skill.POLAR_PIN.windup!=5||Skill.MAGNEMITE_THUNDER_SHOCK.windup!=5||Skill.FLUX_BRIDGE.windup!=10||Skill.POLAR_PIN.role!=Role.MAGE||Skill.MAGNEMITE_THUNDER_SHOCK.role!=Role.MAGE||Skill.FLUX_BRIDGE.role!=Role.MAGE)throw new AssertionError();
        if(Skill.MACHOP_FOCUS.windup!=5||Skill.MACHOP_LOW_KICK.windup!=5||Skill.GUARDBREAKER.windup!=7||Skill.MACHOP_FOCUS.role!=Role.WARRIOR||Skill.MACHOP_LOW_KICK.role!=Role.WARRIOR||Skill.GUARDBREAKER.role!=Role.WARRIOR)throw new AssertionError();
        if(Skill.LILY_FLOAT.windup!=7||Skill.LEAF_RILL.windup!=6||Skill.POND_RETURN.windup!=8||Skill.LILY_FLOAT.role!=Role.PRIEST||Skill.LEAF_RILL.role!=Role.PRIEST||Skill.POND_RETURN.role!=Role.PRIEST)throw new AssertionError();
        if(Skill.CLING_THREAD.windup!=4||Skill.VOLT_TAP.windup!=6||Skill.CLING_THREAD.role!=Role.ROGUE||Skill.VOLT_TAP.role!=Role.ROGUE)throw new AssertionError();
        if(Skill.FOG_LENS.windup!=8||Skill.GASTLY_NIGHT_SHADE.windup!=6||Skill.FOGFOLD.windup!=11||Skill.FOG_LENS.role!=Role.MAGE||Skill.GASTLY_NIGHT_SHADE.role!=Role.MAGE||Skill.FOGFOLD.role!=Role.MAGE)throw new AssertionError();
        if(Skill.GALE_PECK.windup!=4||Skill.CLOSING_PASS.windup!=8||Skill.GALE_PECK.role!=Role.HUNTER||Skill.CLOSING_PASS.role!=Role.HUNTER)throw new AssertionError();
        if(Skill.RALLY_CHIRP.windup!=4||Skill.RALLY_CHIRP.role!=Role.HUNTER)throw new AssertionError();
        if(Skill.DRIFTLINE.windup!=7||Skill.RETURN_LANE.windup!=7||Skill.DRIFTLINE.role!=Role.HUNTER||Skill.RETURN_LANE.role!=Role.HUNTER)throw new AssertionError();
        if(Skill.PRESSURE_VENT.windup!=9||Skill.PRESSURE_VENT.role!=Role.WARRIOR||Skill.DRAIN_PUNCH.windup!=6||Skill.LOW_SWEEP.windup!=5||Skill.DRAIN_PUNCH.role!=Role.WARRIOR||Skill.LOW_SWEEP.role!=Role.WARRIOR)throw new AssertionError();
        System.out.println("PASS typed common native input gate OFF, unbound typed handlers and no caller input authority");
    }
}
