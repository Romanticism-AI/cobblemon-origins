package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
public final class PrivateCombatInputSchedulerTest{
    private static void ok(boolean v){if(!v)throw new AssertionError();}
    private static Scope scope(Skill sk){return new Scope(new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),
        new Object(),new Object(),UUID.randomUUID(),UUID.randomUUID(),sk.family,sk.role,new Object());}
    private static Request req(Skill sk){return new Request(UUID.randomUUID(),new Object(),sk,sk==Skill.TIDE_SLIDE?Direction.LEFT:Direction.NONE);}
    private static final class Sink implements Handler{
        final Skill skill;int start,finish,cancel;Integer customWindup;Runnable reenter;Effect first,last=Effect.APPLIED;
        Sink(Skill s){skill=s;first=s.windup==0?Effect.APPLIED:Effect.STARTED;}
        public Skill skill(){return skill;}
        public int windup(Scope s,int t){return customWindup==null?skill.windup:customWindup;}
        public Effect execute(Cue c,Phase p,int t){if(p==Phase.START){start++;if(reenter!=null)reenter.run();return first;}finish++;return last;}
        public void cancel(){cancel++;}
    }
    public static void main(String[] ignored)throws Exception{
        int southern=0,backgrounds=0;
        for(var k:Skill.values())if(k.southern()){
            southern++;ok(k.windup>0&&k.role!=Role.GUARDIAN_RESERVED);
            var sc=scope(k);var rq=req(k);var sink=new Sink(k);var engine=new PrivateCombatInputScheduler(true);
            var wrong=new Scope(sc.server(),sc.world(),sc.actor(),sc.connection(),sc.session(),sc.life(),sc.profile(),sc.room(),sc.bond(),sc.account(),sc.specimen(),"F001",sc.role(),sc.affinity());
            ok(engine.stage(wrong,rq,sink,1).state()==State.INVALID);
            ok(engine.stage(sc,new Request(UUID.randomUUID(),new Object(),k,Direction.LEFT),sink,1).state()==State.INVALID);
            var cue=engine.stage(sc,rq,sink,2).cue();ok(cue!=null&&cue.due()==2+k.windup);
            ok(engine.dispatch(cue,sc,rq,Phase.START,2)==State.STARTED);
            sink.last=k.background()?Effect.ARMED_BACKGROUND:Effect.CONSUMED;
            if(k.background())backgrounds++;
            ok(engine.dispatch(cue,sc,rq,Phase.FINISH,cue.due()-1)==State.WAIT);
            ok(engine.dispatch(cue,sc,rq,Phase.FINISH,cue.due())==(k.background()?State.ARMED_BACKGROUND:State.CONSUMED));
            ok(engine.dispatch(cue,sc,rq,Phase.FINISH,cue.due())==State.REPLAY&&sink.finish==1);
        }
        ok(southern==81&&backgrounds==11);
        int north=0;
        for(var k:Skill.values())if(k.northernNative()){
            north++;var scope=scope(k);var request=req(k);var handler=new Sink(k);handler.last=Effect.CONSUMED;
            var engine=new PrivateCombatInputScheduler(true);var cue=engine.stage(scope,request,handler,1).cue();
            if(k.windup==0){handler.first=Effect.NO_CHANGE;ok(cue!=null&&engine.dispatch(cue,scope,request,Phase.START,1)==State.NO_CHANGE);continue;}
            ok(cue!=null&&engine.dispatch(cue,scope,request,Phase.START,1)==State.STARTED);
            ok(engine.dispatch(cue,scope,request,Phase.FINISH,cue.due())==State.CONSUMED);
            ok(engine.dispatch(cue,scope,request,Phase.FINISH,cue.due())==State.REPLAY&&handler.finish==1);
            ok(engine.stage(scope,req(k),new Sink(k),cue.due()+1).state()==State.STAGED);
        }
        ok(north==23);

        var scent=Skill.SOUTH_SCENT_SHOT;var scentScope=scope(scent);var scentRequest=req(scent);var scentSink=new Sink(scent);var scentEngine=new PrivateCombatInputScheduler(true);scentSink.customWindup=2;
        ok(scentEngine.stage(scentScope,scentRequest,scentSink,1).state()==State.INVALID);scentSink.customWindup=3;
        var shortScent=scentEngine.stage(scentScope,scentRequest,scentSink,1).cue();ok(shortScent!=null&&shortScent.due()==4&&scentEngine.dispatch(shortScent,scentScope,scentRequest,Phase.START,1)==State.STARTED&&scentEngine.dispatch(shortScent,scentScope,scentRequest,Phase.FINISH,3)==State.WAIT&&scentEngine.dispatch(shortScent,scentScope,scentRequest,Phase.FINISH,4)==State.APPLIED);
        var invalidShort=new Sink(Skill.SOUTH_CHOMP);invalidShort.customWindup=3;ok(new PrivateCombatInputScheduler(true).stage(scope(Skill.SOUTH_CHOMP),req(Skill.SOUTH_CHOMP),invalidShort,1).state()==State.INVALID);
        var falseArm=Skill.SOUTH_CHOMP;var falsescope=scope(falseArm);var falser=req(falseArm);var falseSink=new Sink(falseArm);var falseEngine=new PrivateCombatInputScheduler(true);
        var falseCue=falseEngine.stage(falsescope,falser,falseSink,1).cue();ok(falseEngine.dispatch(falseCue,falsescope,falser,Phase.START,1)==State.STARTED);
        falseSink.last=Effect.ARMED_BACKGROUND;ok(falseEngine.dispatch(falseCue,falsescope,falser,Phase.FINISH,falseCue.due())==State.UNKNOWN);
        var shared=new PrivateCombatInputScheduler(true);var qScope=scope(Skill.SOUTH_CHOMP);var bond=req(Skill.SOUTH_CHOMP);var bh=new Sink(Skill.SOUTH_CHOMP);
        var qCue=shared.stage(qScope,bond,bh,1).cue();ok(shared.reserveClassAction(UUID.randomUUID(),new Object(),1)==State.BUSY);
        ok(shared.dispatch(qCue,qScope,bond,Phase.START,1)==State.STARTED&&shared.reserveClassAction(UUID.randomUUID(),new Object(),2)==State.BUSY);
        ok(shared.dispatch(qCue,qScope,bond,Phase.FINISH,qCue.due())==State.APPLIED);
        var classId=UUID.randomUUID();var event=new Object();ok(shared.reserveClassAction(classId,event,7)==State.STAGED);
        ok(shared.reserveClassAction(classId,new Object(),7)==State.REPLAY&&shared.reserveClassAction(UUID.randomUUID(),event,7)==State.REPLAY);
        ok(shared.stage(qScope,new Request(classId,new Object(),Skill.SOUTH_CHOMP,Direction.NONE),bh,7).state()==State.REPLAY);
        ok(shared.stage(qScope,new Request(UUID.randomUUID(),event,Skill.SOUTH_CHOMP,Direction.NONE),bh,7).state()==State.REPLAY);
        var s=scope(Skill.TIDE_SLIDE);var r=req(Skill.TIDE_SLIDE);var h=new Sink(Skill.TIDE_SLIDE);var q=new PrivateCombatInputScheduler(true);
        ok(new PrivateCombatInputScheduler(false).stage(s,r,h,0).state()==State.OFF);
        var stage=q.stage(s,r,h,10);var c=stage.cue();ok(stage.state()==State.STAGED&&c.start()==10&&c.due()==17);
        ok(q.stage(s,req(Skill.TIDE_SLIDE),h,10).state()==State.BUSY);
        h.reenter=()->{ok(q.dispatchWitness(c,Skill.TIDE_SLIDE,Phase.START,10,s));ok(q.dispatch(c,s,r,Phase.START,10)==State.BUSY);};
        ok(q.dispatch(c,s,r,Phase.START,10)==State.STARTED&&h.start==1);
        ok(!q.dispatchWitness(c,Skill.TIDE_SLIDE,Phase.START,10,s));
        ok(q.dispatch(c,s,r,Phase.FINISH,16)==State.WAIT&&q.dispatch(c,s,r,Phase.FINISH,17)==State.APPLIED&&h.finish==1);
        ok(q.dispatch(c,s,r,Phase.FINISH,17)==State.REPLAY&&q.stage(s,r,h,17).state()==State.REPLAY);
        var r2=req(Skill.TIDE_SLIDE);var c2=q.stage(s,r2,h,20).cue();h.reenter=null;
        ok(q.dispatch(c2,s,r2,Phase.START,20)==State.STARTED&&q.dispatch(c2,s,r2,Phase.FINISH,28)==State.EXPIRED&&h.cancel==1);
        var r3=req(Skill.TIDE_SLIDE);var c3=q.stage(s,r3,h,30).cue();ok(q.dispatch(c3,s,r3,Phase.START,30)==State.STARTED);
        var changed=new Scope(s.server(),s.world(),s.actor(),s.connection(),s.session(),new Object(),s.profile(),s.room(),s.bond(),s.account(),s.specimen(),s.family(),s.role(),s.affinity());
        q.advance(31,changed);ok(h.cancel==2&&q.dispatch(c3,s,r3,Phase.FINISH,37)==State.REPLAY);
        var r4=req(Skill.TIDE_SLIDE);var c4=q.stage(s,r4,h,38).cue();ok(q.dispatch(c4,s,r4,Phase.START,38)==State.STARTED);
        ok(q.invalidate(c4,39)&&h.cancel==3&&q.dispatch(c4,s,r4,Phase.FINISH,39)==State.REPLAY);
        var warrior=scope(Skill.BRAVE_STANCE);var instant=req(Skill.BRAVE_STANCE);var ih=new Sink(Skill.BRAVE_STANCE);
        var ic=q.stage(warrior,instant,ih,40).cue();
        var other=new java.util.concurrent.atomic.AtomicBoolean(false);
        Thread.ofPlatform().start(()->other.set(q.dispatch(ic,warrior,instant,Phase.START,40)==State.OFF)).join();
        ok(other.get()&&q.dispatch(ic,warrior,instant,Phase.START,40)==State.APPLIED&&ih.start==1&&ih.finish==0);
        var wrong=new Request(UUID.randomUUID(),new Object(),Skill.BRAVE_STANCE,Direction.LEFT);
        ok(q.stage(warrior,wrong,ih,41).state()==State.INVALID);
        var unknown=req(Skill.BRAVE_STANCE);var uc=q.stage(warrior,unknown,ih,42).cue();ih.first=Effect.UNKNOWN;
        ok(q.dispatch(uc,warrior,unknown,Phase.START,42)==State.UNKNOWN&&ih.cancel==1&&q.stage(warrior,req(Skill.BRAVE_STANCE),ih,43).state()==State.OFF);
        var ext=new PrivateCombatInputScheduler(true);var rogue=scope(Skill.SUCKER_PUNCH);var attack=req(Skill.SUCKER_PUNCH);var rh=new Sink(Skill.SUCKER_PUNCH);
        var rc=ext.stage(rogue,attack,rh,1).cue();
        rh.reenter=()->{ok(ext.dispatchEventWitness(attack.nativeAcceptedEvent(),Skill.SUCKER_PUNCH,Phase.START,1,rogue));
            ok(!ext.dispatchEventWitness(rc,Skill.SUCKER_PUNCH,Phase.START,1,rogue));};
        ok(ext.dispatch(rc,rogue,attack,Phase.START,1)==State.APPLIED&&!ext.dispatchEventWitness(attack.nativeAcceptedEvent(),Skill.SUCKER_PUNCH,Phase.START,1,rogue));
        var priest=scope(Skill.RALTS_WARD);var ward=req(Skill.RALTS_WARD);var ph=new Sink(Skill.RALTS_WARD);ph.last=Effect.NO_CHANGE;
        var pc=ext.stage(priest,ward,ph,2).cue();ok(pc.due()==8&&ext.dispatch(pc,priest,ward,Phase.START,2)==State.STARTED);
        ok(ext.dispatch(pc,priest,ward,Phase.FINISH,8)==State.NO_CHANGE&&ph.cancel==0);
        ok(ext.stage(priest,new Request(UUID.randomUUID(),new Object(),Skill.WICKLIGHT,Direction.NONE),new Sink(Skill.WICKLIGHT),9).state()==State.INVALID);
        var multi=new PrivateCombatInputScheduler(true);var sh=scope(Skill.SPIKE_VOLLEY);var vol=req(Skill.SPIKE_VOLLEY);
        int[] calls={0},cancelled={0};Handler volley=new Handler(){
            public Skill skill(){return Skill.SPIKE_VOLLEY;}
            public Effect execute(Cue cue,Phase phase,int t){calls[0]++;
                return phase==Phase.START?Effect.STARTED:calls[0]<5?Effect.MORE_PULSES:Effect.APPLIED;}
            public void cancel(){cancelled[0]++;}
        };
        var vc=multi.stage(sh,vol,volley,10).cue();ok(vc.due()==17&&multi.dispatch(vc,sh,vol,Phase.START,10)==State.STARTED);
        ok(multi.dispatch(vc,sh,vol,Phase.FINISH,17)==State.PULSING&&multi.expectedTick(vc,Phase.PULSE)==20);
        ok(multi.dispatch(vc,sh,vol,Phase.PULSE,19)==State.WAIT&&calls[0]==2);
        ok(multi.dispatch(vc,sh,vol,Phase.PULSE,20)==State.PULSING&&multi.dispatch(vc,sh,vol,Phase.PULSE,23)==State.PULSING
            &&multi.dispatch(vc,sh,vol,Phase.PULSE,26)==State.APPLIED&&calls[0]==5&&cancelled[0]==0);
        ok(multi.dispatch(vc,sh,vol,Phase.PULSE,26)==State.REPLAY);
        var late=req(Skill.SPIKE_VOLLEY);var lc=multi.stage(sh,late,volley,30).cue();ok(multi.dispatch(lc,sh,late,Phase.START,30)==State.STARTED);
        ok(multi.dispatch(lc,sh,late,Phase.FINISH,38)==State.EXPIRED&&cancelled[0]==1);
        var delayed=new PrivateCombatInputScheduler(true);var wishScope=scope(Skill.WISH);var wish=req(Skill.WISH);var wh=new Sink(Skill.WISH);wh.last=Effect.DELAYED;
        var wc=delayed.stage(wishScope,wish,wh,40).cue();ok(wc.due()==48&&delayed.dispatch(wc,wishScope,wish,Phase.START,40)==State.STARTED);
        ok(delayed.dispatch(wc,wishScope,wish,Phase.FINISH,48)==State.DELAYED&&wh.finish==1&&wh.cancel==0);
        ok(delayed.dispatch(wc,wishScope,wish,Phase.FINISH,48)==State.REPLAY);
        ok(delayed.stage(wishScope,req(Skill.WISH),wh,49).state()==State.BUSY);
        ok(delayed.expectedTick(wc,Phase.DELIVERY)==88&&delayed.dispatch(wc,wishScope,wish,Phase.DELIVERY,87)==State.WAIT);
        wh.last=Effect.APPLIED;
        ok(delayed.dispatch(wc,wishScope,wish,Phase.DELIVERY,88)==State.APPLIED&&wh.finish==2&&wh.cancel==0);
        ok(delayed.dispatch(wc,wishScope,wish,Phase.DELIVERY,88)==State.REPLAY);
        var second=req(Skill.WISH);var dc=delayed.stage(wishScope,second,wh,90).cue();
        wh.last=Effect.DELAYED;
        ok(delayed.dispatch(dc,wishScope,second,Phase.START,90)==State.STARTED&&delayed.dispatch(dc,wishScope,second,Phase.FINISH,98)==State.DELAYED);
        delayed.advance(139,wishScope);ok(wh.cancel==1&&delayed.dispatch(dc,wishScope,second,Phase.DELIVERY,139)==State.REPLAY);
        var third=req(Skill.WISH);var tc=delayed.stage(wishScope,third,wh,140).cue();
        ok(delayed.dispatch(tc,wishScope,third,Phase.START,140)==State.STARTED&&delayed.dispatch(tc,wishScope,third,Phase.FINISH,148)==State.DELAYED);
        delayed.close();ok(wh.cancel==2&&delayed.dispatch(tc,wishScope,third,Phase.DELIVERY,188)==State.OFF);
        var sonar=new PrivateCombatInputScheduler(true);var z=scope(Skill.SUPERSONIC);var sr=req(Skill.SUPERSONIC);var send=new Sink(Skill.SUPERSONIC);send.last=Effect.HIT_WITH_RETURN;
        var sc=sonar.stage(z,sr,send,100).cue();ok(sonar.dispatch(sc,z,sr,Phase.START,100)==State.STARTED&&sonar.dispatch(sc,z,sr,Phase.FINISH,104)==State.HIT_WITH_RETURN);
        ok(sonar.expectedTick(sc,Phase.DELIVERY)==117&&sonar.stage(z,req(Skill.SUPERSONIC),send,105).state()==State.BUSY);
        var er=req(Skill.ECHO_LOCK);var lock=new Sink(Skill.ECHO_LOCK);var ec=sonar.stage(z,er,lock,109).cue();
        ok(ec.due()==117&&sonar.dispatch(ec,z,er,Phase.START,109)==State.STARTED&&sonar.dispatch(ec,z,er,Phase.FINISH,117)==State.WAIT);
        send.last=Effect.MARKED;ok(sonar.dispatch(sc,z,sr,Phase.DELIVERY,117)==State.MARKED&&sonar.dispatch(ec,z,er,Phase.FINISH,117)==State.APPLIED);
        ok(sonar.dispatch(sc,z,sr,Phase.DELIVERY,117)==State.REPLAY&&lock.finish==1&&send.finish==2);
        var plants=new PrivateCombatInputScheduler(true);var bulba=scope(Skill.HARVEST);var hr=req(Skill.HARVEST);var harvest=new Sink(Skill.HARVEST);harvest.last=Effect.CLOSED_POLICY;
        var hc=plants.stage(bulba,hr,harvest,150).cue();ok(plants.dispatch(hc,bulba,hr,Phase.START,150)==State.STARTED);
        ok(plants.dispatch(hc,bulba,hr,Phase.FINISH,161)==State.CLOSED_POLICY&&harvest.cancel==0);
        ok(plants.stage(bulba,req(Skill.SEED_SHOT),new Sink(Skill.SEED_SHOT),162).state()==State.STAGED);
        var breeze=new PrivateCombatInputScheduler(true);var ch=scope(Skill.SOOTHE_WIND);var wind=req(Skill.SOOTHE_WIND);var sw=new Sink(Skill.SOOTHE_WIND);sw.last=Effect.MORE_PULSES;
        var wc2=breeze.stage(ch,wind,sw,200).cue();ok(breeze.dispatch(wc2,ch,wind,Phase.START,200)==State.STARTED&&breeze.dispatch(wc2,ch,wind,Phase.FINISH,207)==State.PULSING);
        ok(breeze.expectedTick(wc2,Phase.PULSE)==227&&breeze.dispatch(wc2,ch,wind,Phase.PULSE,226)==State.WAIT);
        sw.last=Effect.APPLIED;ok(breeze.dispatch(wc2,ch,wind,Phase.PULSE,227)==State.APPLIED&&breeze.dispatch(wc2,ch,wind,Phase.PULSE,227)==State.REPLAY);
        var twin=new PrivateCombatInputScheduler(true);var twinScope=scope(Skill.TWIN_TAIL_CUT);var twinReq=req(Skill.TWIN_TAIL_CUT);var twinHandler=new Sink(Skill.TWIN_TAIL_CUT);twinHandler.last=Effect.MORE_PULSES;
        var twinCue=twin.stage(twinScope,twinReq,twinHandler,250).cue();ok(twin.dispatch(twinCue,twinScope,twinReq,Phase.START,250)==State.STARTED&&twin.dispatch(twinCue,twinScope,twinReq,Phase.FINISH,257)==State.PULSING&&twin.expectedTick(twinCue,Phase.PULSE)==262&&twin.dispatch(twinCue,twinScope,twinReq,Phase.PULSE,261)==State.WAIT);
        twinHandler.last=Effect.CONSUMED;ok(twin.dispatch(twinCue,twinScope,twinReq,Phase.PULSE,262)==State.CONSUMED&&twinHandler.cancel==0&&twin.dispatch(twinCue,twinScope,twinReq,Phase.PULSE,262)==State.REPLAY);
        var ventGate=new PrivateCombatInputScheduler(true);var croa=scope(Skill.PRESSURE_VENT);var vent=req(Skill.PRESSURE_VENT);var vh=new Sink(Skill.PRESSURE_VENT);vh.last=Effect.CONSUMED;
        var vcue=ventGate.stage(croa,vent,vh,300).cue();ok(ventGate.dispatch(vcue,croa,vent,Phase.START,300)==State.STARTED
            &&ventGate.dispatch(vcue,croa,vent,Phase.FINISH,309)==State.CONSUMED&&vh.cancel==0);
        for(var skill:new Skill[]{Skill.DRAIN_PUNCH,Skill.LOW_SWEEP,Skill.DRIFTLINE,Skill.RETURN_LANE,Skill.GALE_PECK,Skill.CLOSING_PASS,
                Skill.FOG_LENS,Skill.GASTLY_NIGHT_SHADE,Skill.FOGFOLD,Skill.CLING_THREAD,Skill.VOLT_TAP,Skill.LILY_FLOAT,Skill.LEAF_RILL,
                Skill.POND_RETURN,Skill.MACHOP_FOCUS,Skill.MACHOP_LOW_KICK,Skill.GUARDBREAKER,Skill.POLAR_PIN,Skill.MAGNEMITE_THUNDER_SHOCK,Skill.FLUX_BRIDGE,Skill.COTTON_SPORE,Skill.WOOL_DRESSING,Skill.NIGHT_POWDER,Skill.ODDISH_ABSORB,Skill.ACID_VEIL,Skill.SPARK_SHOT,Skill.PICHU_NUZZLE,Skill.SHORTOUT,Skill.RIOLU_FORCE_PALM,Skill.VACUUM_WAVE,Skill.AURA_HAMMER,Skill.FEATHER_RUSH,Skill.POWER_TRIP,Skill.FEATHER_STAKE,Skill.ROWLET_LEAF_DART,Skill.FAN_OF_LEAVES,Skill.RETURN_QUILL,Skill.COUNTER_CUT,Skill.CARVE_ARC,Skill.SIGNAL_FLASH,Skill.SPARK_RAKE,Skill.PURSUIT_CURRENT,Skill.STUN_SPORE,Skill.SPORE_BED,Skill.PSYSHOCK,Skill.CELL_SPLIT,Skill.VISCOUS_LENS,Skill.PRESSURE_COLLAPSE,Skill.SCREE_PECK,Skill.FEATHER_WAKE,Skill.TALON_HALT,Skill.TERRITORY_SWEEP,Skill.RECLAIM_SHOT,Skill.GUARDIAN_RAZOR_LEAF,Skill.WEEDLE_POISON_STING,Skill.VENOM_SILK_SLASH,Skill.SPLIT_DOSE,Skill.PINPOINT_VENOM,Skill.DRAGON_CLAW,Skill.ROCK_FURROW,Skill.NOTCHED_CLEAVE,Skill.CLIFF_RAM_STRIKE,Skill.CHARMANDER_EMBER_BASE,Skill.CHARMANDER_EMBER_HOT,Skill.CHARMANDER_FIRELINE_BASE,Skill.CHARMANDER_FIRELINE_HOT,Skill.CHARMANDER_HEAT_VENT,Skill.CHARMANDER_TAILFLARE,Skill.CYNDAQUIL_EMBER_QUILLS,Skill.DEINO_PROBE_BASE,Skill.DEINO_PROBE_READ,Skill.DEINO_CLAMP_BASE,Skill.DEINO_CLAMP_READ,Skill.GUARDIAN_RUBBLE_FAN,Skill.EKANS_NEEDLE_FANG,Skill.EKANS_CONSTRICT,Skill.EKANS_VENOM_TURN,Skill.FUECOCO_SPARK_SYLLABLE,Skill.ANSWERING_ARC,Skill.SCALDING_REST,Skill.FURNACE_CHORUS}){
            var gate=new PrivateCombatInputScheduler(true);var view=scope(skill);var request=req(skill);var handler=new Sink(skill);handler.last=Effect.CONSUMED;
            var cast=gate.stage(view,request,handler,400).cue();ok(gate.dispatch(cast,view,request,Phase.START,400)==State.STARTED
                &&gate.dispatch(cast,view,request,Phase.FINISH,400+skill.windup)==State.CONSUMED&&handler.cancel==0);
            ok(gate.stage(view,req(skill),new Sink(skill),401+skill.windup).state()==State.STAGED);
        }
        var rook=new PrivateCombatInputScheduler(true);var rookScope=scope(Skill.ROOKIDEE_PECK);var peck=req(Skill.ROOKIDEE_PECK);var peckHandler=new Sink(Skill.ROOKIDEE_PECK);peckHandler.first=Effect.CONSUMED;
        var peckCue=rook.stage(rookScope,peck,peckHandler,480).cue();ok(rook.dispatch(peckCue,rookScope,peck,Phase.START,480)==State.CONSUMED&&peckHandler.cancel==0&&rook.dispatch(peckCue,rookScope,peck,Phase.START,480)==State.REPLAY);
        var mantis=new PrivateCombatInputScheduler(true);var cutScope=scope(Skill.CROSS_CUT);var cut=req(Skill.CROSS_CUT);var cutHandler=new Sink(Skill.CROSS_CUT);cutHandler.first=Effect.CONSUMED;
        var cutCue=mantis.stage(cutScope,cut,cutHandler,490).cue();ok(mantis.dispatch(cutCue,cutScope,cut,Phase.START,490)==State.CONSUMED&&cutHandler.cancel==0&&mantis.dispatch(cutCue,cutScope,cut,Phase.START,490)==State.REPLAY);
        for(var skill:new Skill[]{Skill.LEAF_RILL,Skill.GUARDBREAKER}){
            var gate=new PrivateCombatInputScheduler(true);var view=scope(skill);var request=req(skill);var handler=new Sink(skill);handler.last=Effect.CLOSED_POLICY;
            var cast=gate.stage(view,request,handler,500).cue();ok(gate.dispatch(cast,view,request,Phase.START,500)==State.STARTED
                &&gate.dispatch(cast,view,request,Phase.FINISH,500+skill.windup)==State.CLOSED_POLICY&&handler.cancel==0);
        }
        System.out.println("PASS private input scheduler exact role/root/payload, once-only start/due, exclusivity, reentry, expiry, session replacement and thread fences");
    }
}
