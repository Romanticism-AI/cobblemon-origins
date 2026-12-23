package origins.nativeproof;
import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.events.CobblemonEvents;
import com.cobblemon.mod.common.api.events.battles.BattleStartedEvent;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.*;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import java.util.*;
import java.util.function.Consumer;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Exact selected nine pair profiles, native stock Showdown four authored
 * choices on both opponents. Serial translated fixtures. No real auth,
 * original selected runtime permit, damage injection, reward, or clear grant. */
@SuppressWarnings("removal")
public final class OriginsGuardianRealmAiGameTest implements FabricGameTest {
 private record Pair(GuardianSelectedNativeScope.Profile boss,GuardianSelectedNativeScope.Profile help){}
 private static Pair review(String site){
  if(site.equals("reedglass")){
   var g=GuardianReedglassCurrentPairReview.GUARDIAN;var h=GuardianReedglassCurrentPairReview.SUPPORT;
   return new Pair(new GuardianSelectedNativeScope.Profile(g.species(),g.level(),g.ability(),g.moves(),g.seat(),"bubble","bubble","watersport",1,1,1,true),new GuardianSelectedNativeScope.Profile(h.species(),h.level(),h.ability(),h.moves(),h.seat(),"astonish","astonish",null,0,1,1,false));
  }
  if(Set.of("moraine","cinderline").contains(site)){
   var d=site.equals("moraine")?GuardianStage33LowerRealmPairReview.MORAINE:GuardianStage33LowerRealmPairReview.CINDERLINE;var g=d.guardian();var h=d.support();
   return new Pair(new GuardianSelectedNativeScope.Profile(g.species(),g.level(),g.ability(),g.moves(),g.seat(),d.basic(),d.signature(),d.opening(),1,4,3,true),new GuardianSelectedNativeScope.Profile(h.species(),h.level(),h.ability(),h.moves(),h.seat(),d.help(),d.help(),null,0,1,1,false));
  }
  var d=GuardianStage33LaterSelectionReview.DRAFTS.stream().filter(r->r.site().equals(site)).findFirst().orElseThrow();var g=d.guardian();var h=d.support();
  return new Pair(new GuardianSelectedNativeScope.Profile(g.species(),g.level(),g.ability(),g.moves(),g.seat(),d.basic(),d.signature(),d.opening(),d.openingTurn(),d.rhythm(),d.pressure(),true),new GuardianSelectedNativeScope.Profile(h.species(),h.level(),h.ability(),h.moves(),h.seat(),d.help(),d.help(),null,0,1,1,false));
 }
 private static GuardianSelectedSpecimenFactory.Target target(GuardianSelectedNativeScope.Profile p,int x,int y,int z){return new GuardianSelectedSpecimenFactory.Target(p.species(),p.level(),p.ability(),p.moves(),p.alpha(),x,y,z);}
 private static com.cobblemon.mod.common.pokemon.Pokemon lead(class_3222 p,String species,String move){
  var props=new PokemonProperties();props.setSpecies("cobblemon:"+species);props.setLevel(10);props.setNature("serious");props.setMoves(List.of(move));
  var ivs=new com.cobblemon.mod.common.pokemon.IVs();var evs=new com.cobblemon.mod.common.pokemon.EVs();for(var s:GuardianSelectedSpecimenFactory.PERMANENT){ivs.set(s,31);evs.set(s,0);}props.setIvs(ivs);props.setEvs(evs);var m=props.create(p);
  var t=com.cobblemon.mod.common.api.moves.Moves.getByName(move);if(t==null||!m.getForm().getMoves().getLevelUpMovesUpTo(m.getLevel()).contains(t))throw new IllegalStateException("non-native mock move "+species+"/"+move);
  m.getMoveSet().clear();m.getMoveSet().setMove(0,t.create());return m;
 }
 private static int fence(GuardianSelectedChoiceAI ai){try{var f=GuardianSelectedChoiceAI.class.getDeclaredField("fence");if(!f.trySetAccessible())return -1;var q=f.get(ai);var t=q.getClass().getDeclaredField("lastTurn");return t.trySetAccessible()?t.getInt(q):-1;}catch(ReflectiveOperationException x){return -1;}}
 private static Map<Integer,String> stockMoves(PokemonBattle b,String id){
  var out=new TreeMap<Integer,String>();int turn=0;
  for(String frame:List.copyOf(b.getShowdownMessages()))for(String line:frame.split("\n")){
   if(line.startsWith("|turn|"))turn=Integer.parseInt(line.substring(6).trim());
   else if(line.startsWith("|move|")){var row=line.split("\\|",-1);if(row.length>=4&&row[2].startsWith(id)&&turn>0)out.putIfAbsent(turn,row[3].toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9]",""));}
  }return out;
 }
 private static Map<Integer,String> expected(GuardianSelectedNativeScope.Profile p){var out=new TreeMap<Integer,String>();var legal=new HashSet<String>();for(var m:p.moves())legal.add(m.id());for(int turn=1;turn<=4;turn++)out.put(turn,GuardianSelectedChoiceAI.preferred(p,turn,20,20,legal));return out;}
 private static void run(class_4516 ctx,String site){
  var pair=review(site);var w=ctx.method_35943();var base=ctx.method_36052(new class_2338(2,3,2));int x=(base.method_10263()>>4)*16+5,y=base.method_10264(),z=(base.method_10260()>>4)*16+5;
  var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:smooth_basalt")).orElseThrow().method_9564();
  var air=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:air")).orElseThrow().method_9564();
  for(int a=x-4;a<=x+10;a++)for(int b=z-4;b<=z+8;b++){w.method_8652(new class_2338(a,y-1,b),floor,3);for(int h=y;h<y+5;h++)w.method_8652(new class_2338(a,h,b),air,3);}
  var gt=target(pair.boss(),x,y,z);var st=target(pair.help(),x+5,y,z);var g=GuardianSelectedSpecimenFactory.build(w,gt);var h=GuardianSelectedSpecimenFactory.build(w,st);
  ctx.method_46226(g!=null&&h!=null&&g!=h&&w.method_18768(g)&&w.method_18768(h)&&GuardianSelectedNativeGuard.marked(g)&&GuardianSelectedNativeGuard.marked(h),"exact selected native pair absent "+site);
  var poll=new Runnable[1];for(int i=9;i<5000;i++){int due=i;ctx.method_35951(due,()->{if(poll[0]!=null&&ctx.method_36045()>=due)poll[0].run();});}
  ctx.method_35951(8,()->{
   boolean ga=GuardianSelectedSpecimenFactory.confirmGroundContact(w,gt,g),ha=GuardianSelectedSpecimenFactory.confirmGroundContact(w,st,h),gs=GuardianSelectedSpecimenFactory.shape(gt,g.getPokemon()),hs=GuardianSelectedSpecimenFactory.shape(st,h.getPokemon());
   String diag=" exact ground="+ga+"/"+ha+" shape="+gs+"/"+hs+" native association="+(g.getPokemon().getEntity()==g)+"/"+(h.getPokemon().getEntity()==h)+" y="+g.method_23318()+"/"+h.method_23318()+" expected="+y;
   if(!(ga&&ha&&gs&&hs)){g.method_31472();h.method_31472();}
   ctx.method_46226(ga&&ha&&gs&&hs,"exact grounded/hover native profile missing "+site+diag);
   var p=ctx.method_51891();p.method_5814(x+.5,y,z+5.5);var q=ctx.method_51891();q.method_5814(x+5.5,y,z+5.5);
   String species=site.equals("reedglass")?"magikarp":Set.of("moraine","iceglass").contains(site)?"squirtle":"geodude",move=species.equals("magikarp")?"splash":species.equals("squirtle")?"withdraw":"defensecurl";
   var a=lead(p,species,move);var d=lead(q,species,move);var ap=Cobblemon.INSTANCE.getStorage().getParty(p);var dp=Cobblemon.INSTANCE.getStorage().getParty(q);var pm=w.method_8503().method_3760();
   ctx.method_46226(pm.method_14602(p.method_5667())==p&&pm.method_14602(q.method_5667())==q&&ap.add(a)&&dp.add(d)&&p.method_5667().equals(a.getOwnerUUID())&&q.method_5667().equals(d.getOwnerUUID()),"exact original stock mock party missing "+site);
   var first=new PlayerBattleActor(p.method_5667(),List.of(BattlePokemon.Companion.playerOwned(a)));var second=new PlayerBattleActor(q.method_5667(),List.of(BattlePokemon.Companion.playerOwned(d)));
   var held=new PokemonBattle[1];GuardianSelectedChoiceAI.Guard exact=(battle,actor)->battle==held[0]&&!battle.getEnded()&&BattleRegistry.getBattle(battle.getBattleId())==battle&&actor.getBattle()==battle&&(actor.getEntity()==g||actor.getEntity()==h)&&actor.getPokemon().getOriginalPokemon()==(actor.getEntity()==g?g.getPokemon():h.getPokemon());
   var cues=new ArrayList<GuardianSelectedChoiceAI.Cue>();var supportCues=new ArrayList<GuardianSelectedChoiceAI.Cue>();
   var bossAI=new GuardianSelectedChoiceAI(pair.boss(),exact,(battle,actor,c)->cues.add(c));var helperAI=new GuardianSelectedChoiceAI(pair.help(),exact,(battle,actor,c)->supportCues.add(c));
   var guard=new PokemonBattleActor(g.getPokemon().getUuid(),new BattlePokemon(g.getPokemon(),g.getPokemon(),new ArrayList<>(),new ArrayList<>()),32f,bossAI);
   var helper=new PokemonBattleActor(h.getPokemon().getUuid(),new BattlePokemon(h.getPokemon(),h.getPokemon(),new ArrayList<>(),new ArrayList<>()),32f,helperAI);
   var humans=new BattleSide(first,second);var wilds=new BattleSide(guard,helper);var std=BattleFormat.Companion.getGEN_9_MULTI();var format=std.copy(std.getMod(),std.getBattleType(),new HashSet<>(std.getRuleSet()),std.getGen(),std.getAdjustLevel());
   var sub=CobblemonEvents.BATTLE_STARTED_POST.subscribe((Consumer<BattleStartedEvent.Post>)event->{var b=event.getBattle();if(b.getSide1()!=humans||b.getSide2()!=wilds)return;held[0]=b;ctx.method_46226(bossAI.bind(b,guard)&&helperAI.bind(b,helper),"exact native AI bind refused "+site);});
   var start=BattleRegistry.startBattle(format,humans,wilds,true);ctx.method_46226(start instanceof SuccessfulBattleStart success&&success.getBattle()==held[0]&&held[0].isPvW()&&first.getEntity()==p&&second.getEntity()==q&&guard.getEntity()==g&&helper.getEntity()==h,"stock ordered pair start refused "+site);
   var battle=held[0];var gticks=new TreeSet<Integer>();var hticks=new TreeSet<Integer>();var expectedBoss=expected(pair.boss());var expectedHelp=expected(pair.help());
   class Poll implements Runnable{
    public void run(){
     try{
      try{Thread.sleep(8);}catch(InterruptedException interrupted){Thread.currentThread().interrupt();throw new IllegalStateException(interrupted);}
      gticks.add(fence(bossAI));hticks.add(fence(helperAI));
      if(battle.getTurn()>=5){
       var actualBoss=stockMoves(battle,guard.getShowdownId());var actualHelp=stockMoves(battle,helper.getShowdownId());
       boolean moves=expectedBoss.entrySet().stream().allMatch(e->Objects.equals(actualBoss.get(e.getKey()),e.getValue()))&&expectedHelp.entrySet().stream().allMatch(e->Objects.equals(actualHelp.get(e.getKey()),e.getValue()));
       ctx.method_46226(!battle.getEnded()&&moves&&gticks.containsAll(List.of(1,2,3,4))&&hticks.containsAll(List.of(1,2,3,4))&&supportCues.isEmpty(),"authored native pattern mismatch "+site+" expected="+expectedBoss+"/"+expectedHelp+" actual="+actualBoss+"/"+actualHelp+" fences="+gticks+"/"+hticks+" cues="+cues);
       ctx.method_46226(g.getPokemon().getCurrentHealth()==g.getPokemon().getMaxHealth()&&h.getPokemon().getCurrentHealth()==h.getPokemon().getMaxHealth(),"fixture unwittingly attacked selected originals "+site);
       System.out.println("ORIGINS_GUARDIAN_REALM_AI "+site+" boss="+actualBoss+" support="+actualHelp+" fences="+gticks+"/"+hticks+" cues="+cues+" nativeOriginals="+g.method_5667()+"/"+h.method_5667()+" exact=true");
       poll[0]=null;cleanup();ctx.method_36036();return;
      }
      if(battle.getEnded())throw new IllegalStateException("fixture ended before four actual authored turns "+site+" "+battle.getBattleLog());
      choose(first);choose(second);
     }catch(RuntimeException|AssertionError e){cleanup();throw e;}
    }
    void choose(PlayerBattleActor who){var req=who.getRequest();if(!who.getMustChoose()||req==null||req.getWait()||req.getActive()==null||req.getActive().size()!=1||who.getActivePokemon().isEmpty())return;var active=who.getActivePokemon().getFirst();var response=new MoveActionResponse(move,null,null);if(response.isValid(active,req.getActive().getFirst(),false))who.setActionResponses(List.of(response));}
    void cleanup(){sub.unsubscribe();bossAI.close();helperAI.close();if(!battle.getEnded())battle.stop();ap.remove(a);dp.remove(d);g.method_31472();h.method_31472();pm.method_14611(p);pm.method_14611(q);}
   }
   poll[0]=new Poll();
  });
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=5000,method_35933="01_whiteout") public void whiteout(class_4516 c){run(c,"whiteout");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=5000,method_35933="02_thunderhead") public void thunderhead(class_4516 c){run(c,"thunderhead");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=5000,method_35933="03_ashencrown") public void ashencrown(class_4516 c){run(c,"ashencrown");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=5000,method_35933="04_moraine") public void moraine(class_4516 c){run(c,"moraine");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=5000,method_35933="05_reedglass") public void reedglass(class_4516 c){run(c,"reedglass");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=5000,method_35933="06_cinderline") public void cinderline(class_4516 c){run(c,"cinderline");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=5000,method_35933="07_iceglass") public void iceglass(class_4516 c){run(c,"iceglass");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=5000,method_35933="08_fulgar") public void fulgar(class_4516 c){run(c,"fulgar");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=5000,method_35933="09_blackglass") public void blackglass(class_4516 c){run(c,"blackglass");}
}
