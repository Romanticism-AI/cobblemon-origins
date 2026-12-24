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
 * players and canonical Moraine pair. Natural post-victory loaded absence,
 * exact idle cleanup if necessary, two genuine saves. No selected admission/reward authority. */
@SuppressWarnings("removal")
public final class OriginsGuardianVictoryAbsenceGameTest implements FabricGameTest{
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
 public void morainePairVictoryAbsence(class_4516 ctx){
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
   subs.add(CobblemonEvents.BATTLE_STARTED_POST.subscribe((Consumer<BattleStartedEvent.Post>)event->{var b=event.getBattle();if(b.getSide1()!=human||b.getSide2()!=wild)return;held[0]=b;phase.add("started:"+(BattleRegistry.getBattle(b.getBattleId())==b));System.out.println("ORIGINS_GUARDIAN_VICTORY_ABSENCE STARTED "+b.isPvW()+" "+phase);}));
   subs.add(CobblemonEvents.BATTLE_FAINTED.subscribe((Consumer<BattleFaintedEvent>)event->{if(event.getBattle()!=held[0])return;var mon=event.getKilled();if(mon==guard.getPokemon()||mon==helper.getPokemon()){faints.add(mon.getOriginalPokemon().getUuid());System.out.println("ORIGINS_GUARDIAN_VICTORY_ABSENCE FAINT "+mon.getOriginalPokemon().getUuid()+" hp="+mon.getHealth()+" marker="+mon.getFaintedAt());}}));
   subs.add(CobblemonEvents.BATTLE_ENDED.subscribe((Consumer<BattleEndedEvent>)event->{var b=event.getBattle();if(b!=held[0])return;phase.add("ended:"+(BattleRegistry.getBattle(b.getBattleId())==b));ended[0]=event.getWasVictory()&&!event.getWasCapture()&&!event.getWasFled()&&!event.getWasForfeit()&&!event.getWasStopped()&&new HashSet<>(b.getWinners()).equals(Set.of(first,second))&&new HashSet<>(b.getLosers()).equals(Set.of(guard,helper));System.out.println("ORIGINS_GUARDIAN_VICTORY_ABSENCE ENDED "+phase+" exact="+ended[0]);}));
   subs.add(CobblemonEvents.BATTLE_VICTORY.subscribe((Consumer<BattleVictoryEvent>)event->{var b=event.getBattle();if(b!=held[0])return;phase.add("victory:"+(BattleRegistry.getBattle(b.getBattleId())==b));won[0]=new HashSet<>(event.getWinners()).equals(Set.of(first,second))&&new HashSet<>(event.getLosers()).equals(Set.of(guard,helper))&&!event.getWasWildCapture();System.out.println("ORIGINS_GUARDIAN_VICTORY_ABSENCE VICTORY "+phase+" exact="+won[0]);}));
   System.out.println("ORIGINS_GUARDIAN_VICTORY_ABSENCE IDENTITIES first="+p.method_5667()+" second="+q.method_5667()+" firstLead="+a.getUuid()+" secondLead="+d.getUuid()+" guardianEntity="+g.method_5667()+" guardianPokemon="+g.getPokemon().getUuid()+" supportEntity="+h.method_5667()+" supportPokemon="+h.getPokemon().getUuid());
   var sentinels=new ArrayList<class_1531>();for(int sx:new int[]{-3,3})for(int sz:new int[]{-3,3}){var witness=new class_1531(w,sx+.5,y+1,sz+.5);witness.method_5875(true);ctx.method_46226(w.method_18768(witness),"unrelated native saved victory witness");sentinels.add(witness);}
   var originals=List.of(new GuardianSelectedIdleAbsence.Original(g,g.method_5667(),g.getPokemon().getUuid()),new GuardianSelectedIdleAbsence.Original(h,h.method_5667(),h.getPokemon().getUuid()));var ids=GuardianSelectedIdleAbsence.identities(originals);
   ctx.method_46226(ids!=null&&!GuardianSelectedIdleAbsence.absent(w,ids)&&w.method_8503().method_3723(false,true,true),"initial exact native save of original victory opponents");
   var start=BattleRegistry.startBattle(format,human,wild,true);
   ctx.method_46226(start instanceof SuccessfulBattleStart success&&success.getBattle()==held[0]&&held[0].isPvW()&&first.getEntity()==p&&second.getEntity()==q&&guard.getEntity()==g&&helper.getEntity()==h,"actual stock exact ordered duo did not start");
   var battle=held[0];
   class Poll implements Runnable{
    public void run(){
     try{
      try{Thread.sleep(8);}catch(InterruptedException interrupted){Thread.currentThread().interrupt();throw new IllegalStateException(interrupted);}
      if(won[0]){
       ctx.method_46226(ended[0]&&battle.getEnded()&&BattleRegistry.getBattle(battle.getBattleId())==null&&choices[0]>0&&choices[1]>0&&guard.getPokemon().getHealth()==0&&helper.getPokemon().getHealth()==0&&guard.getPokemon().getFaintedAt()!=null&&helper.getPokemon().getFaintedAt()!=null&&!guard.getPokemon().getFaintedAt().equals(helper.getPokemon().getFaintedAt())&&faints.equals(Set.of(g.getPokemon().getUuid(),h.getPokemon().getUuid())),"exact stock duo terminal identity not proven");
       System.out.println("ORIGINS_GUARDIAN_VICTORY_ABSENCE COMPLETE "+phase+" choices="+Arrays.toString(choices)+" turns="+battle.getTurn()+" faints="+guard.getPokemon().getFaintedAt()+","+helper.getPokemon().getFaintedAt()+" battle="+battle.getBattleId());
       // Observe 60 genuine native ticks after stock victory before any
       // explicit selected cleanup; do not infer a faint means entity absence.
       poll[0]=null;long victory=w.method_8510();int observedAt=(int)ctx.method_36045()+60;
       ctx.method_35951(observedAt,()->{
        boolean natural=GuardianSelectedIdleAbsence.absent(w,ids);
        ctx.method_46226(w.method_8510()>=victory+60&&battle.getEnded()&&BattleRegistry.getBattle(battle.getBattleId())==null,"stock victory observation window");
        System.out.println("ORIGINS_GUARDIAN_VICTORY_ABSENCE NATURAL tick="+w.method_8510()+" victory="+victory+" absent="+natural+" guardianLoaded="+(w.method_14190(g.method_5667())!=null)+" supportLoaded="+(w.method_14190(h.method_5667())!=null));
        // Exact idle selected objects only, no synthetic native success or
        // original actor/authentication proof; this is a mock stock fixture.
        if(!natural)ctx.method_46226(GuardianSelectedIdleAbsence.remove(w,originals),"actual exact idle post-victory specimen cleanup");
        ctx.method_46226(GuardianSelectedIdleAbsence.absent(w,ids)&&GuardianSelectedIdleAbsence.flush(w,ids)&&sentinels.stream().allMatch(e->w.method_14190(e.method_5667())==e),"genuine native victory absence force save");
        long firstSave=w.method_8510();System.out.println("ORIGINS_GUARDIAN_VICTORY_ABSENCE SAVED tick="+firstSave+" ids="+ids.stream().map(UUID::toString).sorted().toList()+" exact=true");
        ctx.method_35951((int)ctx.method_36045()+12,()->{
         ctx.method_46226(w.method_8510()>firstSave&&GuardianSelectedIdleAbsence.absent(w,ids)&&w.method_8503().method_3723(false,true,true),"later exact native save retained post-victory absence");
         System.out.println("ORIGINS_GUARDIAN_VICTORY_ABSENCE LATER_SAVED tick="+w.method_8510()+" originalFlush="+firstSave+" exact=true");
         cleanup();ctx.method_36036();
        });
       });return;
      }
      if(battle.getEnded())throw new IllegalStateException("stock fixture duo ended without victory "+phase+" "+battle.getBattleLog());
      choose(first,0,"watergun","withdraw",guard);choose(second,1,"tackle","defensecurl",helper);
      if(++loops[0]%400==0)System.out.println("ORIGINS_GUARDIAN_VICTORY_ABSENCE POLL nativeTime="+battle.getTime()+" turn="+battle.getTurn()+" queued="+battle.getDispatches().size());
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
     if(response.isValid(active,moves,false)){who.setActionResponses(List.of(response));if(assignedAlive)choices[seat]++;System.out.println("ORIGINS_GUARDIAN_VICTORY_ABSENCE CHOICE seat="+seat+" turn="+battle.getTurn()+" target="+(assignedAlive?pnx:"self")+" move="+name);}
    }
    void cleanup(){for(var s:subs)s.unsubscribe();if(!battle.getEnded())battle.stop();ap.remove(a);dp.remove(d);g.method_31472();h.method_31472();pm.method_14611(p);pm.method_14611(q);}
   }
   poll[0]=new Poll();
  });
 }
}
