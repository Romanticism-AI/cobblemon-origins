package origins.nativeproof;
import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.events.CobblemonEvents;
import com.cobblemon.mod.common.api.events.battles.*;
import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.*;
import com.cobblemon.mod.common.battles.ai.RandomBattleAI;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import java.util.*;
import java.util.function.Consumer;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Isolated stock PvW using vanilla fixture player. No authentication, reward,
 * native selected admission permit, or production mounting. */
@SuppressWarnings("removal")
public final class OriginsGuardianBattleContinuityGameTest implements FabricGameTest{
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=6000)
 public void moraineNonlethalThenLethal(class_4516 ctx){
  var w=ctx.method_35943();var base=ctx.method_36052(new class_2338(2,3,2));
  int x=base.method_10263(),y=base.method_10264(),z=base.method_10260();
  var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:smooth_basalt")).orElseThrow().method_9564();
  for(int a=x-5;a<=x+5;a++)for(int b=z-5;b<=z+5;b++)w.method_8652(new class_2338(a,y-1,b),floor,3);
  var t=new GuardianSelectedSpecimenFactory.Target("cobblemon:swinub",2,"oblivious",List.of(new GuardianLoadoutSpec.MoveSpec("tackle",35),new GuardianLoadoutSpec.MoveSpec("odorsleuth",40)),true,x,y,z);
  var e=GuardianSelectedSpecimenFactory.build(w,t);ctx.method_46226(e!=null&&w.method_18768(e)&&GuardianSelectedNativeGuard.marked(e),"exact stock selected alpha absent");
  var poll=new Runnable[1];
  for(int i=9;i<6000;i++){int due=i;ctx.method_35951(due,()->{if(poll[0]!=null&&ctx.method_36045()>=due)poll[0].run();});}
  ctx.method_35951(8,()->{
  ctx.method_46226(GuardianSelectedSpecimenFactory.confirmGroundContact(w,t,e)&&e.getPokemon().getEntity()==e,"native original association before stock battle");
  var p=ctx.method_51891();p.method_5814(x+.5,y,z+4.5);
  ctx.method_46226(w.method_8503().method_3760().method_14602(p.method_5667())==p,"vanilla fixture player absent from actual registry");
  var props=new PokemonProperties();props.setSpecies("cobblemon:squirtle");props.setLevel(6);props.setNature("serious");props.setMoves(List.of("tackle"));var ivs=new com.cobblemon.mod.common.pokemon.IVs();var evs=new com.cobblemon.mod.common.pokemon.EVs();for(var stat:GuardianSelectedSpecimenFactory.PERMANENT){ivs.set(stat,15);evs.set(stat,0);}props.setIvs(ivs);props.setEvs(evs);var mon=props.create(p);var store=Cobblemon.INSTANCE.getStorage().getParty(p);
  ctx.method_46226(store.add(mon)&&mon.getOwnerUUID().equals(p.method_5667()),"fixture lead absent from actual party");
  var actor=new PlayerBattleActor(p.method_5667(),List.of(BattlePokemon.Companion.playerOwned(mon)));
  var wildActor=new PokemonBattleActor(e.getPokemon().getUuid(),new BattlePokemon(e.getPokemon(),e.getPokemon(),new ArrayList<>(),new ArrayList<>()),32f,new RandomBattleAI());
  var human=new BattleSide(actor);var wild=new BattleSide(wildActor);
  var format=BattleFormat.Companion.getGEN_9_SINGLES();
  List<ObservableSubscription<?>> subs=new ArrayList<>();ctx.method_46226(GuardianMultiHpBoundary.transformed(),"actual guardian HP mixins missing");
  var phase=new ArrayList<String>();var held=new PokemonBattle[1];var evidence=new GuardianSoloDamageEvidence[1];var before=new GuardianSoloDamageEvidence.Contribution[1];var after=new GuardianSoloDamageEvidence.Contribution[1];var won=new boolean[1];var choice=new int[1];var loops=new int[1];
  subs.add(CobblemonEvents.BATTLE_STARTED_POST.subscribe((Consumer<BattleStartedEvent.Post>)a->{var b=a.getBattle();if(b.getSide1()!=human||b.getSide2()!=wild)return;held[0]=b;evidence[0]=GuardianSoloDamageEvidence.attach(b,human,wild);if(evidence[0]==null)throw new IllegalStateException("native solo evidence attach refused");phase.add("started:"+(BattleRegistry.getBattle(b.getBattleId())==b));System.out.println("ORIGINS_GUARDIAN_BATTLE STARTED "+b.isPvW()+" "+phase);}));
  subs.add(CobblemonEvents.BATTLE_ENDED.subscribe((Consumer<BattleEndedEvent>)a->{var b=a.getBattle();if(b!=held[0])return;phase.add("ended:"+(BattleRegistry.getBattle(b.getBattleId())==b));if(a.getWasVictory()){ctx.method_46226(evidence[0].contribution(b.getBattleId(),p.method_5667(),mon.getUuid(),e.getPokemon().getUuid()).isEmpty(),"preclose final contribution privilege");
    ctx.method_46226(evidence[0].endedContribution(b.getBattleId(),UUID.randomUUID(),mon.getUuid(),e.getPokemon().getUuid()).isEmpty(),"foreign preclose contribution privilege");
    before[0]=evidence[0].endedContribution(b.getBattleId(),p.method_5667(),mon.getUuid(),e.getPokemon().getUuid()).orElse(null);ctx.method_46226(evidence[0].endedContribution(b.getBattleId(),p.method_5667(),mon.getUuid(),e.getPokemon().getUuid()).isEmpty(),"duplicate preclose contribution privilege");System.out.println("ORIGINS_GUARDIAN_BATTLE PRECLOSE "+before[0]);}System.out.println("ORIGINS_GUARDIAN_BATTLE ENDED "+phase+" victory="+a.getWasVictory()+" stopped="+a.getWasStopped());}));
  subs.add(CobblemonEvents.BATTLE_VICTORY.subscribe((Consumer<BattleVictoryEvent>)a->{var b=a.getBattle();if(b!=held[0])return;phase.add("victory:"+(BattleRegistry.getBattle(b.getBattleId())==b));ctx.method_46226(evidence[0].contribution(b.getBattleId(),p.method_5667(),mon.getUuid(),UUID.randomUUID()).isEmpty(),"foreign postclose contribution privilege");after[0]=evidence[0].contribution(b.getBattleId(),p.method_5667(),mon.getUuid(),e.getPokemon().getUuid()).orElse(null);System.out.println("ORIGINS_GUARDIAN_BATTLE POSTCLOSE "+after[0]);won[0]=a.getWinners().equals(List.of(actor))&&a.getLosers().equals(List.of(wildActor))&&!a.getWasWildCapture();System.out.println("ORIGINS_GUARDIAN_BATTLE VICTORY "+phase+" exact="+won[0]);}));
  System.out.println("ORIGINS_GUARDIAN_BATTLE BEFORE actor="+(actor.getEntity()==p)+" wild="+(wildActor.getEntity()==e)+" direct="+(e.getPokemon().getEntity()==e));
  var start=BattleRegistry.startBattle(format,human,wild,true);
  ctx.method_46226(start instanceof SuccessfulBattleStart ok&&held[0]==ok.getBattle()&&held[0].isPvW(),"stock PvW did not start: "+start.getClass());
  var b=held[0];ctx.method_46226(actor.getEntity()==p&&wildActor.getEntity()==e,"stock battle entity exact association changed: actor="+(actor.getEntity()==p)+" wild="+(wildActor.getEntity()==e)+" direct="+(e.getPokemon().getEntity()==e));
  class Poll implements Runnable{
   public void run(){
    try{
     // Vanilla GameTest advances ticks uncapped while stock Cobblemon
     // DispatchWaiting uses real time. Pace this isolated fixture only.
     try{Thread.sleep(8);}catch(InterruptedException interrupted){Thread.currentThread().interrupt();throw new IllegalStateException(interrupted);}
     if(won[0]){
      ctx.method_46226(b.getEnded()&&BattleRegistry.getBattle(b.getBattleId())==null&&wildActor.getPokemon().getHealth()==0&&wildActor.getPokemon().getFaintedAt()!=null&&choice[0]>0,"stock victory lacks terminal native identity/outcome");
      ctx.method_46226(before[0]!=null&&before[0].equals(after[0])&&before[0].total()>0&&before[0].hits().size()>=2&&before[0].hits().stream().anyMatch(h->h.after()>0)&&before[0].hits().getLast().after()==0,"native direct stock HP evidence missing or changed");
      var hits=before[0].hits();ctx.method_46226(hits.getFirst().before()==14&&before[0].total()==14&&hits.stream().allMatch(h->h.move().equals("tackle")&&h.before()>h.after()),"nonlethal/terminal exact stock HP mismatch");
      for(int i=1;i<hits.size();i++)ctx.method_46226(hits.get(i-1).after()==hits.get(i).before()&&hits.get(i-1).turn()<hits.get(i).turn(),"stock HP chain mismatch");
      System.out.println("ORIGINS_GUARDIAN_BATTLE NEGATIVE premature/foreign/duplicate denied");
      System.out.println("ORIGINS_GUARDIAN_BATTLE COMPLETE "+phase+" choices="+choice[0]+" turns="+b.getTurn()+" faint="+wildActor.getPokemon().getFaintedAt());
      poll[0]=null;cleanup();ctx.method_36036();return;
     }
     if(b.getEnded())throw new IllegalStateException("stock fixture ended without exact victory "+phase+" battle log "+b.getBattleLog());
     var req=actor.getRequest();
     if(++loops[0]%200==0)System.out.println("ORIGINS_GUARDIAN_BATTLE POLL ticks="+loops[0]+" nativeTime="+b.getTime()+" turn="+b.getTurn()+" started="+b.getStarted()+" must="+actor.getMustChoose()+" request="+(req!=null)+" queued="+b.getDispatches().size());
     if(actor.getMustChoose()&&req!=null&&!req.getWait()&&req.getActive()!=null&&req.getActive().size()==1&&!actor.getActivePokemon().isEmpty()){
      var moves=req.getActive().getFirst();var active=actor.getActivePokemon().getFirst();var foe=wildActor.getActivePokemon().getFirst();var response=new MoveActionResponse("tackle",foe.getPNX(),null);
      if(response.isValid(active,moves,false)){actor.setActionResponses(List.of(response));choice[0]++;System.out.println("ORIGINS_GUARDIAN_BATTLE CHOICE "+choice[0]+" turn="+b.getTurn());}else if(loops[0]%200==0)System.out.println("ORIGINS_GUARDIAN_BATTLE INVALID_RESPONSE moves="+moves.getMoves().stream().map(m->m.getId()+":"+m.getPp()).toList()+" target="+foe.getPNX());
     }
    }catch(RuntimeException|AssertionError ex){cleanup();throw ex;}
   }
   void cleanup(){for(var sub:subs)sub.unsubscribe();if(evidence[0]!=null)evidence[0].close();if(!b.getEnded())b.stop();store.remove(mon);e.method_31472();w.method_8503().method_3760().method_14611(p);}
  }
  poll[0]=new Poll();
  });
 }
}
