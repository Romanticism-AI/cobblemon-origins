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
public final class OriginsGuardianPressureCueGameTest implements FabricGameTest{
 private static void fixedLead(PokemonProperties p,String first,String second){
  p.setNature("serious");p.setMoves(List.of(first,second));
  var ivs=new com.cobblemon.mod.common.pokemon.IVs();var evs=new com.cobblemon.mod.common.pokemon.EVs();
  for(var stat:GuardianSelectedSpecimenFactory.PERMANENT){ivs.set(stat,15);evs.set(stat,0);}p.setIvs(ivs);p.setEvs(evs);
 }
 private static boolean legalLead(com.cobblemon.mod.common.pokemon.Pokemon p,List<String> names){
  var learned=p.getForm().getMoves().getLevelUpMovesUpTo(p.getLevel());
  if(p.getLevel()<1||p.getLevel()>10||!names.stream().allMatch(m->learned.contains(com.cobblemon.mod.common.api.moves.Moves.getByName(m))))return false;
  // Fixture initializes only exact released, legitimately learned moves.
  p.getMoveSet().clear();for(int i=0;i<names.size();i++)p.getMoveSet().setMove(i,com.cobblemon.mod.common.api.moves.Moves.getByName(names.get(i)).create());
  return p.getMoveSet().getMoves().stream().map(com.cobblemon.mod.common.api.moves.Move::getName).toList().equals(names);
 }
 private static int lastAuthoredTurn(GuardianSelectedChoiceAI ai){
  try{var f=GuardianSelectedChoiceAI.class.getDeclaredField("fence");if(!f.trySetAccessible())return -1;var q=f.get(ai);var t=q.getClass().getDeclaredField("lastTurn");return t.trySetAccessible()?t.getInt(q):-1;}catch(ReflectiveOperationException x){return -1;}
 }
 private static Map<Integer,String> stockMoves(PokemonBattle b,String id){
  var out=new TreeMap<Integer,String>();int turn=0;
  for(String frame:List.copyOf(b.getShowdownMessages()))for(String line:frame.split("\n")){
   if(line.startsWith("|turn|"))turn=Integer.parseInt(line.substring(6).trim());
   else if(line.startsWith("|move|")){var row=line.split("\\|",-1);if(row.length>=4&&row[2].startsWith(id)&&turn>0)out.putIfAbsent(turn,row[3].toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9]",""));}
  }
  return out;
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=12000)
 public void moraineNativePressureCue(class_4516 ctx){
  var w=ctx.method_35943();var base=ctx.method_36052(new class_2338(2,3,2));
  int x=base.method_10263(),y=base.method_10264(),z=base.method_10260();
  var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:smooth_basalt")).orElseThrow().method_9564();
  for(int a=x-5;a<=x+10;a++)for(int b=z-5;b<=z+8;b++)w.method_8652(new class_2338(a,y-1,b),floor,3);
  var gt=new GuardianSelectedSpecimenFactory.Target("cobblemon:swinub",5,"oblivious",List.of(new GuardianLoadoutSpec.MoveSpec("tackle",35),new GuardianLoadoutSpec.MoveSpec("powdersnow",25),new GuardianLoadoutSpec.MoveSpec("odorsleuth",40)),true,x,y,z);
  var st=new GuardianSelectedSpecimenFactory.Target("cobblemon:snorunt",2,"innerfocus",List.of(new GuardianLoadoutSpec.MoveSpec("astonish",15)),false,x+5,y,z);
  var g=GuardianSelectedSpecimenFactory.build(w,gt);var h=GuardianSelectedSpecimenFactory.build(w,st);ctx.method_46226(g!=null&&h!=null&&g!=h&&w.method_18768(g)&&w.method_18768(h)&&GuardianSelectedNativeGuard.marked(g)&&GuardianSelectedNativeGuard.marked(h),"exact selected pair absent");
  var poll=new Runnable[1];
  for(int i=9;i<12000;i++){int due=i;ctx.method_35951(due,()->{if(poll[0]!=null&&ctx.method_36045()>=due)poll[0].run();});}
  ctx.method_35951(8,()->{
   ctx.method_46226(GuardianSelectedSpecimenFactory.confirmGroundContact(w,gt,g)&&GuardianSelectedSpecimenFactory.confirmGroundContact(w,st,h),"exact grounded selected pair absent");
   var p=ctx.method_51891();p.method_5814(x+.5,y,z+4.5);var q=ctx.method_51891();q.method_5814(x+5.5,y,z+4.5);
   var pm=w.method_8503().method_3760();ctx.method_46226(!p.method_5667().equals(q.method_5667())&&pm.method_14602(p.method_5667())==p&&pm.method_14602(q.method_5667())==q,"two independent fixture players not retained");
   var pp=new PokemonProperties();pp.setSpecies("cobblemon:squirtle");pp.setLevel(6);fixedLead(pp,"tackle","withdraw");pp.setNature("bold");pp.getIvs().set(com.cobblemon.mod.common.api.pokemon.stats.Stats.ATTACK,0);var a=pp.create(p);
   var qp=new PokemonProperties();qp.setSpecies("cobblemon:geodude");qp.setLevel(10);fixedLead(qp,"tackle","defensecurl");var d=qp.create(q);
   ctx.method_46226(legalLead(a,List.of("tackle","withdraw"))&&legalLead(d,List.of("tackle","defensecurl")),"exact fixture native level-up move legality");
   var ap=Cobblemon.INSTANCE.getStorage().getParty(p);var dp=Cobblemon.INSTANCE.getStorage().getParty(q);
   ctx.method_46226(ap.add(a)&&dp.add(d)&&p.method_5667().equals(a.getOwnerUUID())&&q.method_5667().equals(d.getOwnerUUID()),"two exact original lead parties absent");
   var first=new PlayerBattleActor(p.method_5667(),List.of(BattlePokemon.Companion.playerOwned(a)));var second=new PlayerBattleActor(q.method_5667(),List.of(BattlePokemon.Companion.playerOwned(d)));
   var held=new PokemonBattle[1];var draft=GuardianStage33LowerRealmPairReview.MORAINE;
   var bossProfile=new GuardianSelectedNativeScope.Profile(draft.guardian().species(),draft.guardian().level(),draft.guardian().ability(),draft.guardian().moves(),draft.guardian().seat(),draft.basic(),draft.signature(),draft.opening(),1,4,3,true);
   var helperProfile=new GuardianSelectedNativeScope.Profile(draft.support().species(),draft.support().level(),draft.support().ability(),draft.support().moves(),draft.support().seat(),draft.help(),draft.help(),null,0,1,1,false);
   // Explicit test-only actual stock battle/actor custody, not production permission.
   GuardianSelectedChoiceAI.Guard exact=(battle,actor)->battle==held[0]&&!battle.getEnded()&&BattleRegistry.getBattle(battle.getBattleId())==battle&&actor.getBattle()==battle&&(actor.getEntity()==g||actor.getEntity()==h)&&actor.getPokemon().getOriginalPokemon()==(actor.getEntity()==g?g.getPokemon():h.getPokemon());
   var observedCues=new ArrayList<GuardianSelectedChoiceAI.Cue>();var threshold=new int[2];var helperCues=new ArrayList<GuardianSelectedChoiceAI.Cue>();
   var bossAI=new GuardianSelectedChoiceAI(bossProfile,exact,(b,actor,c)->{
    ctx.method_46226(exact.active(b,actor)&&actor.getEntity()==g&&c.turn()==b.getTurn()+1,"cue not exact native logical turn and original actor");
    observedCues.add(c);if(c.phase().equals("pressure")){threshold[0]=actor.getPokemon().getHealth();threshold[1]=actor.getPokemon().getMaxHealth();}
    System.out.println("ORIGINS_GUARDIAN_DUO CUE "+c);
   });var helperAI=new GuardianSelectedChoiceAI(helperProfile,exact,(b,actor,c)->helperCues.add(c));
   var guard=new PokemonBattleActor(g.getPokemon().getUuid(),new BattlePokemon(g.getPokemon(),g.getPokemon(),new ArrayList<>(),new ArrayList<>()),32f,bossAI);
   var helper=new PokemonBattleActor(h.getPokemon().getUuid(),new BattlePokemon(h.getPokemon(),h.getPokemon(),new ArrayList<>(),new ArrayList<>()),32f,helperAI);
   var human=new BattleSide(first,second);var wild=new BattleSide(guard,helper);var format=BattleFormat.Companion.getGEN_9_MULTI();
   ctx.method_46226(format.getBattleType().getActorsPerSide()==2&&format.getBattleType().getSlotsPerActor()==1,"stock multi format not exact");
   List<ObservableSubscription<?>> subs=new ArrayList<>();var ended=new boolean[1];var won=new boolean[1];var choices=new int[2];var phase=new ArrayList<String>();var loops=new int[1];
   var faints=new HashSet<UUID>();var bossTurns=new TreeSet<Integer>();var helperTurns=new TreeSet<Integer>();
   subs.add(CobblemonEvents.BATTLE_STARTED_POST.subscribe((Consumer<BattleStartedEvent.Post>)event->{var b=event.getBattle();if(b.getSide1()!=human||b.getSide2()!=wild)return;held[0]=b;ctx.method_46226(bossAI.bind(b,guard)&&helperAI.bind(b,helper),"actual authored stock AI bind failed");phase.add("started:"+(BattleRegistry.getBattle(b.getBattleId())==b));System.out.println("ORIGINS_GUARDIAN_DUO STARTED "+b.isPvW()+" "+phase);}));
   subs.add(CobblemonEvents.BATTLE_FAINTED.subscribe((Consumer<BattleFaintedEvent>)event->{if(event.getBattle()!=held[0])return;var mon=event.getKilled();if(mon==guard.getPokemon()||mon==helper.getPokemon()){faints.add(mon.getOriginalPokemon().getUuid());System.out.println("ORIGINS_GUARDIAN_DUO FAINT "+mon.getOriginalPokemon().getUuid()+" hp="+mon.getHealth()+" marker="+mon.getFaintedAt());}}));
   subs.add(CobblemonEvents.BATTLE_ENDED.subscribe((Consumer<BattleEndedEvent>)event->{var b=event.getBattle();if(b!=held[0])return;phase.add("ended:"+(BattleRegistry.getBattle(b.getBattleId())==b));ended[0]=event.getWasVictory()&&!event.getWasCapture()&&!event.getWasFled()&&!event.getWasForfeit()&&!event.getWasStopped()&&new HashSet<>(b.getWinners()).equals(Set.of(first,second))&&new HashSet<>(b.getLosers()).equals(Set.of(guard,helper));System.out.println("ORIGINS_GUARDIAN_DUO ENDED "+phase+" exact="+ended[0]);}));
   subs.add(CobblemonEvents.BATTLE_VICTORY.subscribe((Consumer<BattleVictoryEvent>)event->{var b=event.getBattle();if(b!=held[0])return;phase.add("victory:"+(BattleRegistry.getBattle(b.getBattleId())==b));won[0]=new HashSet<>(event.getWinners()).equals(Set.of(first,second))&&new HashSet<>(event.getLosers()).equals(Set.of(guard,helper))&&!event.getWasWildCapture();System.out.println("ORIGINS_GUARDIAN_DUO VICTORY "+phase+" exact="+won[0]);}));
   System.out.println("ORIGINS_GUARDIAN_DUO IDENTITIES first="+p.method_5667()+" second="+q.method_5667()+" firstLead="+a.getUuid()+" secondLead="+d.getUuid()+" guardianEntity="+g.method_5667()+" guardianPokemon="+g.getPokemon().getUuid()+" supportEntity="+h.method_5667()+" supportPokemon="+h.getPokemon().getUuid());
   var start=BattleRegistry.startBattle(format,human,wild,true);
   ctx.method_46226(start instanceof SuccessfulBattleStart success&&success.getBattle()==held[0]&&held[0].isPvW()&&first.getEntity()==p&&second.getEntity()==q&&guard.getEntity()==g&&helper.getEntity()==h,"actual stock exact ordered duo did not start");
   var battle=held[0];
   class Poll implements Runnable{
    public void run(){
     try{
      try{Thread.sleep(8);}catch(InterruptedException interrupted){Thread.currentThread().interrupt();throw new IllegalStateException(interrupted);}
      bossTurns.add(lastAuthoredTurn(bossAI));helperTurns.add(lastAuthoredTurn(helperAI));
      var pressure=observedCues.stream().filter(c->c.phase().equals("pressure")).findFirst().orElse(null);
      if(pressure!=null&&battle.getTurn()>=((pressure.turn()+2)/3)*3+1){
       ctx.method_46226(!battle.getEnded()&&BattleRegistry.getBattle(battle.getBattleId())==battle,"cue fixture battle not actually active");
       var bossActions=stockMoves(battle,guard.getShowdownId());var supportActions=stockMoves(battle,helper.getShowdownId());
       int signatureTurn=((pressure.turn()+2)/3)*3;
       ctx.method_46226(threshold[0]>0&&threshold[1]==20&&100L*threshold[0]<=35L*threshold[1]&&observedCues.stream().filter(c->c.phase().equals("pressure")).count()==1&&bossTurns.contains(pressure.turn())&&bossTurns.contains(signatureTurn)&&"powdersnow".equals(bossActions.get(signatureTurn))&&helperCues.isEmpty(),"actual pressure threshold/cadence not observed: "+Arrays.toString(threshold)+" pressure="+pressure+" raw="+bossActions+" cues="+observedCues);
       System.out.println("ORIGINS_GUARDIAN_DUO PRESSURE hp="+threshold[0]+"/"+threshold[1]+" turn="+pressure.turn()+" signatureTurn="+signatureTurn+" one cue="+pressure+" moves="+bossActions);
       System.out.println("ORIGINS_GUARDIAN_DUO COMPLETE active authored pressure proof; fixture stop only; no victory");
       poll[0]=null;cleanup();ctx.method_36036();return;
      }
      if(battle.getEnded())throw new IllegalStateException("stock fixture duo ended without victory "+phase+" "+battle.getBattleLog());
      choose(first,0,"tackle","withdraw",guard);choose(second,1,"tackle","defensecurl",helper);
      if(++loops[0]%400==0)System.out.println("ORIGINS_GUARDIAN_DUO POLL nativeTime="+battle.getTime()+" turn="+battle.getTurn()+" queued="+battle.getDispatches().size());
     }catch(RuntimeException|AssertionError failure){cleanup();throw failure;}
    }
    void choose(PlayerBattleActor who,int seat,String attack,String self,PokemonBattleActor target){
     var req=who.getRequest();if(!who.getMustChoose()||req==null||req.getWait()||req.getActive()==null||req.getActive().size()!=1||who.getActivePokemon().isEmpty())return;
     var active=who.getActivePokemon().getFirst();var moves=req.getActive().getFirst();
     var foe=target.getActivePokemon().isEmpty()?null:target.getActivePokemon().getFirst();
     boolean assignedAlive=target.getPokemon().getHealth()>0;
     if(assignedAlive&&(foe==null||!foe.isAlive()||!foe.hasPokemon()||foe.getPNX()==null))return;
     boolean attackNow=seat==0&&assignedAlive&&100L*target.getPokemon().getHealth()>35L*target.getPokemon().getMaxHealth();String name=attackNow?attack:self;String pnx=attackNow?foe.getPNX():null;
     var response=new MoveActionResponse(name,pnx,null);
     if(response.isValid(active,moves,false)){who.setActionResponses(List.of(response));if(attackNow)choices[seat]++;System.out.println("ORIGINS_GUARDIAN_DUO CHOICE seat="+seat+" turn="+battle.getTurn()+" target="+(attackNow?pnx:"self")+" move="+name);}
    }
    void cleanup(){bossAI.close();helperAI.close();for(var s:subs)s.unsubscribe();if(!battle.getEnded())battle.stop();ap.remove(a);dp.remove(d);g.method_31472();h.method_31472();pm.method_14611(p);pm.method_14611(q);}
   }
   poll[0]=new Poll();
  });
 }
}
