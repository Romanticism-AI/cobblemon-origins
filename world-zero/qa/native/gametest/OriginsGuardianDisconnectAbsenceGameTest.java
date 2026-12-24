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
/** Real stock two-actor/two-opponent Showdown using vanilla GameTest mock
 * players and canonical Moraine pair. No selected admission/reward authority. */
@SuppressWarnings("removal")
public final class OriginsGuardianDisconnectAbsenceGameTest implements FabricGameTest{
 private static void fixedLead(PokemonProperties p,String first,String second){
  p.setNature("serious");p.setMoves(List.of(first,second));
  var ivs=new com.cobblemon.mod.common.pokemon.IVs();var evs=new com.cobblemon.mod.common.pokemon.EVs();
  for(var stat:GuardianSelectedSpecimenFactory.PERMANENT){ivs.set(stat,15);evs.set(stat,0);}p.setIvs(ivs);p.setEvs(evs);
 }
 private static boolean legalLead(com.cobblemon.mod.common.pokemon.Pokemon p,List<String> names){
  var learned=p.getForm().getMoves().getLevelUpMovesUpTo(p.getLevel());
  if(p.getLevel()!=10||!names.stream().allMatch(m->learned.contains(com.cobblemon.mod.common.api.moves.Moves.getByName(m))))return false;
  // Fixture initializes only exact released, legitimately learned moves.
  p.getMoveSet().clear();for(int i=0;i<names.size();i++)p.getMoveSet().setMove(i,com.cobblemon.mod.common.api.moves.Moves.getByName(names.get(i)).create());
  return p.getMoveSet().getMoves().stream().map(com.cobblemon.mod.common.api.moves.Move::getName).toList().equals(names);
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=8000)
 public void morainePairDisconnectAbsence(class_4516 ctx){
  var w=ctx.method_35943();var base=ctx.method_36052(new class_2338(2,3,2));
  int x=base.method_10263(),y=base.method_10264(),z=base.method_10260();
  var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:smooth_basalt")).orElseThrow().method_9564();
  for(int a=x-5;a<=x+10;a++)for(int b=z-5;b<=z+8;b++)w.method_8652(new class_2338(a,y-1,b),floor,3);
  var gt=new GuardianSelectedSpecimenFactory.Target("cobblemon:swinub",5,"oblivious",List.of(new GuardianLoadoutSpec.MoveSpec("tackle",35),new GuardianLoadoutSpec.MoveSpec("powdersnow",25),new GuardianLoadoutSpec.MoveSpec("odorsleuth",40)),true,x,y,z);
  var st=new GuardianSelectedSpecimenFactory.Target("cobblemon:snorunt",2,"innerfocus",List.of(new GuardianLoadoutSpec.MoveSpec("astonish",15)),false,x+5,y,z);
  var g=GuardianSelectedSpecimenFactory.build(w,gt);var h=GuardianSelectedSpecimenFactory.build(w,st);ctx.method_46226(g!=null&&h!=null&&g!=h&&w.method_18768(g)&&w.method_18768(h)&&GuardianSelectedNativeGuard.marked(g)&&GuardianSelectedNativeGuard.marked(h),"exact selected pair absent");
  var poll=new Runnable[1];
  for(int i=9;i<8000;i++){int due=i;ctx.method_35951(due,()->{if(poll[0]!=null&&ctx.method_36045()>=due)poll[0].run();});}
  ctx.method_35951(8,()->{
   ctx.method_46226(GuardianSelectedSpecimenFactory.confirmGroundContact(w,gt,g)&&GuardianSelectedSpecimenFactory.confirmGroundContact(w,st,h),"exact grounded selected pair absent");
   var p=ctx.method_51891();p.method_5814(x+.5,y,z+4.5);var q=ctx.method_51891();q.method_5814(x+5.5,y,z+4.5);
   var pm=w.method_8503().method_3760();ctx.method_46226(!p.method_5667().equals(q.method_5667())&&pm.method_14602(p.method_5667())==p&&pm.method_14602(q.method_5667())==q,"two independent fixture players not retained");
   var pp=new PokemonProperties();pp.setSpecies("cobblemon:squirtle");pp.setLevel(10);fixedLead(pp,"watergun","withdraw");var a=pp.create(p);
   var qp=new PokemonProperties();qp.setSpecies("cobblemon:geodude");qp.setLevel(10);fixedLead(qp,"tackle","defensecurl");var d=qp.create(q);
   ctx.method_46226(legalLead(a,List.of("watergun","withdraw"))&&legalLead(d,List.of("tackle","defensecurl")),"exact fixture native level-up move legality");
   var ap=Cobblemon.INSTANCE.getStorage().getParty(p);var dp=Cobblemon.INSTANCE.getStorage().getParty(q);
   ctx.method_46226(ap.add(a)&&dp.add(d)&&p.method_5667().equals(a.getOwnerUUID())&&q.method_5667().equals(d.getOwnerUUID()),"two exact original lead parties absent");
   var first=new PlayerBattleActor(p.method_5667(),List.of(BattlePokemon.Companion.playerOwned(a)));var second=new PlayerBattleActor(q.method_5667(),List.of(BattlePokemon.Companion.playerOwned(d)));
   var guard=new PokemonBattleActor(g.getPokemon().getUuid(),new BattlePokemon(g.getPokemon(),g.getPokemon(),new ArrayList<>(),new ArrayList<>()),32f,new RandomBattleAI());
   var helper=new PokemonBattleActor(h.getPokemon().getUuid(),new BattlePokemon(h.getPokemon(),h.getPokemon(),new ArrayList<>(),new ArrayList<>()),32f,new RandomBattleAI());
   var human=new BattleSide(first,second);var wild=new BattleSide(guard,helper);var format=BattleFormat.Companion.getGEN_9_MULTI();
   ctx.method_46226(format.getBattleType().getActorsPerSide()==2&&format.getBattleType().getSlotsPerActor()==1,"stock multi format not exact");
   List<ObservableSubscription<?>> subs=new ArrayList<>();var held=new PokemonBattle[1];var ended=new boolean[1];var won=new boolean[1];var choices=new int[2];var phase=new ArrayList<String>();var loops=new int[1];
   var faints=new HashSet<UUID>();
   subs.add(CobblemonEvents.BATTLE_STARTED_POST.subscribe((Consumer<BattleStartedEvent.Post>)event->{var b=event.getBattle();if(b.getSide1()!=human||b.getSide2()!=wild)return;held[0]=b;phase.add("started:"+(BattleRegistry.getBattle(b.getBattleId())==b));System.out.println("ORIGINS_GUARDIAN_DISCONNECT_ABSENCE STARTED "+b.isPvW()+" "+phase);}));
   subs.add(CobblemonEvents.BATTLE_FAINTED.subscribe((Consumer<BattleFaintedEvent>)event->{if(event.getBattle()!=held[0])return;var mon=event.getKilled();if(mon==guard.getPokemon()||mon==helper.getPokemon()){faints.add(mon.getOriginalPokemon().getUuid());System.out.println("ORIGINS_GUARDIAN_DISCONNECT_ABSENCE FAINT "+mon.getOriginalPokemon().getUuid()+" hp="+mon.getHealth()+" marker="+mon.getFaintedAt());}}));
   subs.add(CobblemonEvents.BATTLE_ENDED.subscribe((Consumer<BattleEndedEvent>)event->{var b=event.getBattle();if(b!=held[0])return;phase.add("ended:"+(BattleRegistry.getBattle(b.getBattleId())==b));ended[0]=!event.getWasVictory()&&!event.getWasCapture()&&(event.getWasStopped()||event.getWasFled()||event.getWasForfeit());System.out.println("ORIGINS_GUARDIAN_DISCONNECT_ABSENCE ENDED "+phase+" exact="+ended[0]);}));
   subs.add(CobblemonEvents.BATTLE_VICTORY.subscribe((Consumer<BattleVictoryEvent>)event->{var b=event.getBattle();if(b!=held[0])return;phase.add("victory:"+(BattleRegistry.getBattle(b.getBattleId())==b));won[0]=new HashSet<>(event.getWinners()).equals(Set.of(first,second))&&new HashSet<>(event.getLosers()).equals(Set.of(guard,helper))&&!event.getWasWildCapture();System.out.println("ORIGINS_GUARDIAN_DISCONNECT_ABSENCE VICTORY "+phase+" exact="+won[0]);}));
   System.out.println("ORIGINS_GUARDIAN_DISCONNECT_ABSENCE IDENTITIES first="+p.method_5667()+" second="+q.method_5667()+" firstLead="+a.getUuid()+" secondLead="+d.getUuid()+" guardianEntity="+g.method_5667()+" guardianPokemon="+g.getPokemon().getUuid()+" supportEntity="+h.method_5667()+" supportPokemon="+h.getPokemon().getUuid());
   var interruption=GuardianSelectedInterruption.create(w,List.of(p,q));ctx.method_46226(interruption!=null&&interruption.originalsCurrent(),"exact original stock mock seats");
   // Preserve unrelated native ordinary entities in all four chunks
   // neighboring the test origin. Native empty region files are intentionally
   // refused by the production scanner, never normalized or silently dropped.
   var sentinels=new ArrayList<class_1531>();for(int sx:new int[]{-3,3})for(int sz:new int[]{-3,3}){var witness=new class_1531(w,sx+.5,y+1,sz+.5);witness.method_5875(true);ctx.method_46226(w.method_18768(witness),"unrelated native saved entity witness");sentinels.add(witness);}
   var originals=List.of(new GuardianSelectedIdleAbsence.Original(g,g.method_5667(),g.getPokemon().getUuid()),new GuardianSelectedIdleAbsence.Original(h,h.method_5667(),h.getPokemon().getUuid()));var ids=GuardianSelectedIdleAbsence.identities(originals);ctx.method_46226(ids!=null&&!GuardianSelectedIdleAbsence.absent(w,ids)&&w.method_8503().method_3723(false,true,true),"initial actual native save with loaded original specimens");
   var start=BattleRegistry.startBattle(format,human,wild,true);
   ctx.method_46226(start instanceof SuccessfulBattleStart success&&success.getBattle()==held[0]&&held[0].isPvW()&&first.getEntity()==p&&second.getEntity()==q&&guard.getEntity()==g&&helper.getEntity()==h,"actual stock exact ordered duo did not start");
   var battle=held[0];ctx.method_46226(interruption.bind(battle,human,wild),"same exact stock registered battle");var disconnected=new boolean[1];var stopCalled=new boolean[1];
   class Poll implements Runnable{
    public void run(){
     try{
      try{Thread.sleep(8);}catch(InterruptedException interrupted){Thread.currentThread().interrupt();throw new IllegalStateException(interrupted);}
      if(!disconnected[0]&&battle.getTurn()>=1&&first.getMustChoose()&&second.getMustChoose()){
       var foreign=ctx.method_51891();ctx.method_46226(!interruption.signal(foreign)&&interruption.originalsCurrent()&&!interruption.stop(),"foreign player must not stop exact battle");pm.method_14611(foreign);
       // Actual stock native player manager removal, not a simulated boolean.
       pm.method_14611(p);ctx.method_46226(pm.method_14602(p.method_5667())!=p&&!interruption.originalsCurrent()&&interruption.observe(),"native removed original must latch");
       stopCalled[0]=interruption.stop();ctx.method_46226(!interruption.stop()&&!interruption.signal(q),"no duplicate stop or resumption");
       disconnected[0]=true;
      }
      if(disconnected[0]&&battle.getEnded()&&BattleRegistry.getBattle(battle.getBattleId())==null){
       ctx.method_46226(!won[0]&&ended[0]&&faints.isEmpty()&&!interruption.originalsCurrent()&&interruption.observe()&&!interruption.stop(),"interrupted stock battle must not produce victory or faint proof");
       var foreignIds=List.of(new GuardianSelectedIdleAbsence.Original(g,g.method_5667(),h.getPokemon().getUuid()),originals.get(1));ctx.method_46226(!GuardianSelectedIdleAbsence.remove(w,foreignIds),"foreign exact identity refused");
       ctx.method_46226(GuardianSelectedIdleAbsence.remove(w,originals)&&GuardianSelectedIdleAbsence.absent(w,ids)&&GuardianSelectedIdleAbsence.flush(w,ids),"actual idle native original specimens removal+forced save");
       ctx.method_46226(sentinels.stream().allMatch(e->w.method_14190(e.method_5667())==e),"unrelated actual native witness retained");
       System.out.println("ORIGINS_GUARDIAN_DISCONNECT_ABSENCE WITNESSES "+sentinels.stream().map(e->e.method_5667().toString()).sorted().toList());
       System.out.println("ORIGINS_GUARDIAN_DISCONNECT_ABSENCE SAVED tick="+w.method_8510()+" ids="+ids.stream().map(UUID::toString).sorted().toList()+" exact=true");
       // Deliberately allow another real full native save before the
       // independent worker sees the earlier flush. Production must use the
       // later exact disk bytes, not pretend they were the first save.
       long flushTick=w.method_8510();int later=(int)ctx.method_36045()+12;
       poll[0]=null;
       ctx.method_35951(later,()->{
        ctx.method_46226(w.method_8510()>flushTick&&GuardianSelectedIdleAbsence.absent(w,ids)&&w.method_8503().method_3723(false,true,true),"later actual native save retained absence");
        System.out.println("ORIGINS_GUARDIAN_DISCONNECT_ABSENCE LATER_SAVED tick="+w.method_8510()+" originalFlush="+flushTick+" exact=true");
        System.out.println("ORIGINS_GUARDIAN_DISCONNECT_ABSENCE COMPLETE "+phase+" exactOriginalRemoved=true stockStopCalled="+stopCalled[0]+" terminalVictory=false noFaint=true irreversible=true");
        cleanup();ctx.method_36036();
       });return;
      }
      if(!disconnected[0]&&battle.getEnded())throw new IllegalStateException("stock battle ended before disconnect");
      if(++loops[0]%400==0)System.out.println("ORIGINS_GUARDIAN_DISCONNECT_ABSENCE POLL nativeTime="+battle.getTime()+" turn="+battle.getTurn()+" queued="+battle.getDispatches().size());
     }catch(RuntimeException|AssertionError failure){cleanup();throw failure;}
    }
    void choose(PlayerBattleActor who,int seat,String attack,String self,PokemonBattleActor target){
     var req=who.getRequest();if(!who.getMustChoose()||req==null||req.getWait()||req.getActive()==null||req.getActive().size()!=1||who.getActivePokemon().isEmpty())return;
     var active=who.getActivePokemon().getFirst();var moves=req.getActive().getFirst();
     var foe=target.getActivePokemon().isEmpty()?null:target.getActivePokemon().getFirst();
     boolean assignedAlive=target.getPokemon().getHealth()>0;
     if(assignedAlive&&(foe==null||!foe.isAlive()||!foe.hasPokemon()||foe.getPNX()==null))return;
     String name=assignedAlive?attack:self;String pnx=assignedAlive?foe.getPNX():null;
     var response=new MoveActionResponse(name,pnx,null);
     if(response.isValid(active,moves,false)){who.setActionResponses(List.of(response));if(assignedAlive)choices[seat]++;System.out.println("ORIGINS_GUARDIAN_DISCONNECT_ABSENCE CHOICE seat="+seat+" turn="+battle.getTurn()+" target="+(assignedAlive?pnx:"self")+" move="+name);}
    }
    void cleanup(){for(var s:subs)s.unsubscribe();if(!battle.getEnded())battle.stop();ap.remove(a);dp.remove(d);g.method_31472();h.method_31472();if(pm.method_14602(p.method_5667())==p)pm.method_14611(p);pm.method_14611(q);}
   }
   poll[0]=new Poll();
  });
 }
}
