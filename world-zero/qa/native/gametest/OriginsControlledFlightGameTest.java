package origins.nativeproof;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.entity.PoseType;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.properties.UncatchableProperty;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
import java.util.*;
/** Native stock Spearow flight/circuit readback in isolated translated geometry.
 * No authenticated admission, ordinary encounter, field defeat or capture. */
public final class OriginsControlledFlightGameTest implements FabricGameTest {
 private static CorrectedNativeFlightMotion.Route route(class_4516 ctx){return route(ctx,false,"rushwater-flats/bed-01");}
 private static CorrectedNativeFlightMotion.Route route(class_4516 ctx,boolean hover){return route(ctx,hover,"rushwater-flats/bed-01");}
 private static CorrectedNativeFlightMotion.Route route(class_4516 ctx,boolean hover,String slot){
  boolean sheltered=hover&&slot.equals("thunderhead-weatherhouse/f040-hover");boolean misdreavus=hover&&slot.equals("rimeveil-grotto/f015-hover");
  try(var in=OriginsControlledFlightGameTest.class.getResourceAsStream(misdreavus?"/origins-corrected-misdreavus-hover.json":sheltered?"/origins-corrected-dreepy-hover.json":hover?"/origins-corrected-beldum-hover.json":"/origins-corrected-flight-corridors.json")){
   if(in==null)throw new IllegalStateException("exact corridor source missing");
   var raw=in.readAllBytes();var r=misdreavus?CorrectedNativeFlightMotion.readExactMisdreavus(raw):sheltered?CorrectedNativeFlightMotion.readExactDreepy(raw):hover?CorrectedNativeFlightMotion.readExactHover(raw):CorrectedNativeFlightMotion.readExact(raw,slot);
   var p=r.points().getFirst();var o=ctx.method_36052(new class_2338(2,3,2));
   var translated=r.translateForGameTest(o.method_10263()-(int)Math.floor(p.x()),o.method_10264()-(int)Math.floor(p.y()),o.method_10260()-(int)Math.floor(p.z()));
   var w=ctx.method_35943();var air=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:air")).orElseThrow().method_9564();
   var cells=new HashSet<>(translated.air());cells.addAll(translated.clearance());for(var c:cells)w.method_8652(new class_2338(c.x(),c.y(),c.z()),air,3);
   for(var entry:translated.roof().entrySet()){var c=entry.getKey();var roof=class_7923.field_41175.method_17966(class_2960.method_60654(entry.getValue())).orElseThrow().method_9564();w.method_8652(new class_2338(c.x(),c.y(),c.z()),roof,3);}
   var b=translated.points().getFirst();var support=class_7923.field_41175.method_17966(class_2960.method_60654(translated.support())).orElseThrow().method_9564();
   w.method_8652(new class_2338((int)Math.floor(b.x()),(int)Math.floor(b.y())-translated.supportOffset(),(int)Math.floor(b.z())),support,3);
   return translated;
  }catch(java.io.IOException denied){throw new IllegalStateException("exact corridor unavailable",denied);}
 }
 private static PokemonEntity spawn(class_4516 ctx,CorrectedNativeFlightMotion.Route r){return spawn(ctx,r,false);}
 private static PokemonEntity spawn(class_4516 ctx,CorrectedNativeFlightMotion.Route r,boolean pending){
  var w=ctx.method_35943();var props=new PokemonProperties();props.setSpecies(r.species());props.setLevel(r.level());props.setAlpha(false);props.setShiny(false);props.setScaleModifier(1f);props.setOriginalTrainerType(OriginalTrainerType.NONE);
  props.setCustomProperties(List.of(UncatchableProperty.INSTANCE.uncatchable()));
  var e=props.createEntity(w,null);var p=r.points().getFirst();e.method_5977(true);e.method_5814(p.x(),p.y(),p.z());UncatchableProperty.INSTANCE.uncatchable().apply(e);if(pending){ctx.method_46226(e.method_5780(CorrectedNativeFlightMotion.PENDING_MARKER),"Actual pending guard marker missing");}
  ctx.method_46226(w.method_18768(e)&&w.method_14190(e.method_5667())==e&&e.canFly()&&!e.isBattling()&&e.isUncatchable(),"Exact native flight fixture insertion failed");return e;
 }
 private static CorrectedNativeFlightMotion.Point pos(PokemonEntity e){return new CorrectedNativeFlightMotion.Point(e.method_23317(),e.method_23318(),e.method_23321());}
 private static void denyStockDamage(class_4516 ctx,PokemonEntity e){
  float hp=e.method_6032();int pokemonHp=e.getPokemon().getCurrentHealth();
  var mock=ctx.method_36021(class_1934.field_9215);boolean accepted=e.method_5643(mock.method_48923().method_48802(mock),1f);
  ctx.method_46226(!accepted&&Float.compare(hp,e.method_6032())==0&&pokemonHp==e.getPokemon().getCurrentHealth(),"Marker-bearing original accepted unrelated native damage");
 }
 private static void denyUnrelatedMoves(class_4516 ctx,PokemonEntity e){
  var q=pos(e);e.method_5784(class_1313.field_6308,new class_243(3,0,0));e.method_5814(q.x()+3,q.y(),q.z());e.method_23327(q.x(),q.y()+3,q.z());
  for(int i=0;i<20;i++){var a=pos(e);e.method_23327(a.x()+1e-6,a.y(),a.z());}
  ctx.method_46226(pos(e).equals(q),"Marker-bearing original escaped by unrelated stock/native position write");
 }
 private static final class Host implements CorrectedNativeFlightMotion.Authority{
  final class_3218 world;final PokemonEntity entity;final CorrectedNativeFlightMotion.Route route;int moves,holds;
  Host(class_3218 w,PokemonEntity e,CorrectedNativeFlightMotion.Route r){world=w;entity=e;route=r;}
  public boolean current(class_3218 w,PokemonEntity e,CorrectedNativeFlightMotion.Route r,long tick){return w==world&&e==entity&&r==route&&w.method_8503().method_18854()&&w.method_8510()==tick&&w.method_14190(e.method_5667())==e&&!e.isBattling()&&e.isUncatchable();}
  public boolean moved(class_3218 w,PokemonEntity e,CorrectedNativeFlightMotion.Route r,CorrectedNativeFlightMotion.Point from,CorrectedNativeFlightMotion.Point to,long tick){if(!current(w,e,r,tick)||from.distance(to)>.35001||to.distance(pos(e))>1e-6)return false;moves++;return true;}
  public void held(class_3218 w,PokemonEntity e,CorrectedNativeFlightMotion.Route r,String cause,long tick){holds++;System.out.println("ORIGINS_FLIGHT_HELD "+cause);}
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=260)
 public void spearowControlledCircuitAndLanding(class_4516 ctx){
  var r=route(ctx);var w=ctx.method_35943();var e=spawn(ctx,r);var host=new Host(w,e,r);
  var m=new CorrectedNativeFlightMotion[1];var tick=new long[1];var initial=r.points().getFirst();
  var maxY=new double[]{initial.y()};var done=new boolean[]{false};var eId=e.method_5667();var pId=e.getPokemon().getUuid();
  ctx.method_35951(10,()->{
   // Stock native association establishes during spawn ticks. Only fixture
   // arrangement uses a position setter, before the controller begins.
   e.method_5814(initial.x(),initial.y(),initial.z());e.method_18799(class_243.field_1353);
   tick[0]=w.method_8510();m[0]=CorrectedNativeFlightMotion.detachedFixture(true,w,e,r,host,tick[0]);
   ctx.method_46226(CorrectedNativeFlightMotion.guardMounted()&&CorrectedNativeFlightMotion.marked(e)&&m[0]!=null&&e.isFlying()&&e.getCurrentPoseType()==PoseType.FLY&&e.method_5740(),"Actual native flight pose/no-gravity arm missing");
   denyUnrelatedMoves(ctx,e);
  });
  // Register all tasks before ticking; never mutate GameTest's scheduler map
  // while iterating scheduled actions.
  for(int i=1;i<=180;i++){int d=i;ctx.method_35951(10+i,()->{
   if(done[0]||m[0]==null)return;var motion=m[0];var result=motion.advance(tick[0]+d);maxY[0]=Math.max(maxY[0],e.method_23318());
   ctx.method_46226(result==CorrectedNativeFlightMotion.Result.ADVANCED||result==CorrectedNativeFlightMotion.Result.LANDED,"Native controlled circuit held unexpectedly at step "+d+" pos="+pos(e));
   ctx.method_46226(eId.equals(e.method_5667())&&pId.equals(e.getPokemon().getUuid())&&e.getPokemon().getOwnerUUID()==null&&!e.isBattling()&&!e.field_5960,"Native original custody or collision bypass changed");
   if(result==CorrectedNativeFlightMotion.Result.LANDED){done[0]=true;ctx.method_46226(pos(e).distance(initial)<1e-5&&maxY[0]>=initial.y()+3.99&&host.holds==0&&host.moves==motion.steps()&&host.moves>=90&&!e.isFlying()&&!e.method_5740()&&e.getCurrentPoseType()==PoseType.STAND,"Actual landing, vertical excursion or native pose readback failed");
    denyUnrelatedMoves(ctx,e);var saved=new class_2487();ctx.method_46226(e.method_5662(saved),"Native controlled marker save refused");
    var reloaded=class_1299.method_5892(saved,w).orElseThrow();ctx.method_46226(reloaded instanceof PokemonEntity,"Marker saved entity type changed");var orphan=(PokemonEntity)reloaded;
    ctx.method_46226(CorrectedNativeFlightMotion.marked(orphan)&&orphan.method_5667().equals(eId)&&orphan.getPokemon().getUuid().equals(pId)&&pos(orphan).distance(initial)<1e-5&&w.method_14190(eId)==e,"Detached native saved original identity/marker/position failed");denyUnrelatedMoves(ctx,orphan);
    motion.close();denyUnrelatedMoves(ctx,e);orphan.method_31472();
    System.out.println("ORIGINS_FLIGHT_CIRCUIT {\"species\":\"cobblemon:spearow\",\"level\":2,\"moves\":"+host.moves+",\"airCells\":"+r.air().size()+",\"rise\":"+(maxY[0]-initial.y())+",\"landed\":true,\"fixtureOnly\":true}");e.method_31472();ctx.method_36036();}
   else if(d==180)ctx.method_46226(false,"Native flight failed to land within bounded tick window");
  });}
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=60)
 public void spearowChangedCorridorFailsClosed(class_4516 ctx){
  var r=route(ctx);var w=ctx.method_35943();var e=spawn(ctx,r);var h=new Host(w,e,r);var initial=r.points().getFirst();var m=new CorrectedNativeFlightMotion[1];var tick=new long[1];
  ctx.method_35951(10,()->{
   e.method_5814(initial.x(),initial.y(),initial.z());e.method_18799(class_243.field_1353);
   tick[0]=w.method_8510();m[0]=CorrectedNativeFlightMotion.detachedFixture(true,w,e,r,h,tick[0]);ctx.method_46226(m[0]!=null,"Native flight fixture refused before obstruction");
   var obstacle=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:stone")).orElseThrow().method_9564();
   w.method_8652(new class_2338((int)Math.floor(initial.x()),(int)Math.floor(initial.y()+1),(int)Math.floor(initial.z())),obstacle,3);
  });
  ctx.method_35951(11,()->{
   if(m[0]==null)return;
   ctx.method_46226(m[0].advance(tick[0]+1)==CorrectedNativeFlightMotion.Result.HELD&&m[0].held()&&h.holds==1&&h.moves==0&&pos(e).distance(initial)<1e-5,"Changed real native corridor not refused without movement");
   ctx.method_46226(m[0].advance(tick[0]+1)==CorrectedNativeFlightMotion.Result.HELD&&h.moves==0,"Held native flight must never retry a displacement");m[0].close();e.method_31472();ctx.method_36036();
  });
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=260)
 public void beldumNonwalkingHoverNeverLands(class_4516 ctx){
  var r=route(ctx,true);var w=ctx.method_35943();var e=spawn(ctx,r);var host=new Host(w,e,r);
  var m=new CorrectedNativeFlightMotion[1];var tick=new long[1];var start=r.points().getFirst();var maxY=new double[]{start.y()};var done=new boolean[1];var eId=e.method_5667();var pId=e.getPokemon().getUuid();
  ctx.method_35951(10,()->{
   e.method_5814(start.x(),start.y(),start.z());e.method_18799(class_243.field_1353);tick[0]=w.method_8510();
   m[0]=CorrectedNativeFlightMotion.detachedFixture(true,w,e,r,host,tick[0]);
   ctx.method_46226(m[0]!=null&&r.hover()&&!e.getBehaviour().getMoving().getWalk().getCanWalk()&&e.isFlying()&&e.method_5740()&&CorrectedNativeFlightMotion.marked(e),"Native nonwalking Beldum hover arm refused");
   denyUnrelatedMoves(ctx,e);
  });
  for(int i=1;i<=150;i++){int d=i;ctx.method_35951(10+i,()->{
   if(done[0]||m[0]==null)return;var motion=m[0];var result=motion.advance(tick[0]+d);maxY[0]=Math.max(maxY[0],e.method_23318());
   ctx.method_46226(result==CorrectedNativeFlightMotion.Result.ADVANCED||result==CorrectedNativeFlightMotion.Result.HOVER_COMPLETE,"Native nonwalking hover held at "+d);
   ctx.method_46226(eId.equals(e.method_5667())&&pId.equals(e.getPokemon().getUuid())&&e.isFlying()&&e.method_5740()&&e.getCurrentPoseType()==PoseType.FLY&&!motion.landed()&&e.method_23318()>=start.y()-1e-6,"Nonwalking hover landed or original changed");
   if(result==CorrectedNativeFlightMotion.Result.HOVER_COMPLETE){done[0]=true;
    ctx.method_46226(motion.hoverComplete()&&pos(e).distance(start)<1e-5&&maxY[0]>=start.y()+.99&&host.holds==0&&host.moves==motion.steps()&&host.moves>=70,"Native Beldum hover did not complete");
    denyUnrelatedMoves(ctx,e);motion.close();denyUnrelatedMoves(ctx,e);
    System.out.println("ORIGINS_HOVER_CIRCUIT {\"species\":\"cobblemon:beldum\",\"level\":10,\"moves\":"+host.moves+",\"airCells\":"+r.air().size()+",\"belowClearance\":"+r.clearance().size()+",\"rise\":"+(maxY[0]-start.y())+",\"landed\":false,\"fixtureOnly\":true}");e.method_31472();ctx.method_36036();
   }else if(d==150)ctx.method_46226(false,"Native Beldum hover timed out");
  });}
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=260)
 public void rookideeControlledHighlandLanding(class_4516 ctx){
  var r=route(ctx,false,"thunderhead-scree-rookidee/bed-01");var w=ctx.method_35943();var e=spawn(ctx,r);var host=new Host(w,e,r);
  var m=new CorrectedNativeFlightMotion[1];var tick=new long[1];var start=r.points().getFirst();var maxY=new double[]{start.y()};var done=new boolean[1];var eid=e.method_5667();var pid=e.getPokemon().getUuid();
  ctx.method_35951(10,()->{
   e.method_5814(start.x(),start.y(),start.z());e.method_18799(class_243.field_1353);tick[0]=w.method_8510();
   m[0]=CorrectedNativeFlightMotion.detachedFixture(true,w,e,r,host,tick[0]);
   ctx.method_46226(m[0]!=null&&!r.hover()&&e.getBehaviour().getMoving().getWalk().getCanWalk()&&e.isFlying()&&e.method_5740(),"Native highland Rookidee flight arm refused");denyUnrelatedMoves(ctx,e);
  });
  for(int i=1;i<=150;i++){int d=i;ctx.method_35951(10+i,()->{
   if(done[0]||m[0]==null)return;var motion=m[0];var result=motion.advance(tick[0]+d);maxY[0]=Math.max(maxY[0],e.method_23318());
   ctx.method_46226(result==CorrectedNativeFlightMotion.Result.ADVANCED||result==CorrectedNativeFlightMotion.Result.LANDED,"Rookidee circuit held at "+d+" pos="+pos(e));
   ctx.method_46226(eid.equals(e.method_5667())&&pid.equals(e.getPokemon().getUuid())&&!e.isBattling()&&e.getPokemon().getOwnerUUID()==null,"Rookidee original changed");
   if(result==CorrectedNativeFlightMotion.Result.LANDED){done[0]=true;
    ctx.method_46226(motion.landed()&&pos(e).distance(start)<1e-5&&maxY[0]>=start.y()+3.99&&host.holds==0&&host.moves==motion.steps()&&host.moves>=90&&!e.isFlying()&&!e.method_5740()&&e.getCurrentPoseType()==PoseType.STAND,"Native highland Rookidee landing failed");
    denyUnrelatedMoves(ctx,e);motion.close();denyUnrelatedMoves(ctx,e);
    System.out.println("ORIGINS_ROOKIDEE_CIRCUIT {\"species\":\"cobblemon:rookidee\",\"level\":9,\"moves\":"+host.moves+",\"airCells\":"+r.air().size()+",\"rise\":"+(maxY[0]-start.y())+",\"landed\":true,\"fixtureOnly\":true}");e.method_31472();ctx.method_36036();
   }else if(d==150)ctx.method_46226(false,"Native highland Rookidee timed out");
  });}
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=260)
 public void dreepyShelteredHoverNeverLands(class_4516 ctx){
  var r=route(ctx,true,"thunderhead-weatherhouse/f040-hover");var w=ctx.method_35943();var e=spawn(ctx,r);var host=new Host(w,e,r);
  var m=new CorrectedNativeFlightMotion[1];var tick=new long[1];var start=r.points().getFirst();var maxY=new double[]{start.y()};var done=new boolean[1];var eId=e.method_5667();var pId=e.getPokemon().getUuid();
  ctx.method_35951(10,()->{
   e.method_5814(start.x(),start.y(),start.z());e.method_18799(class_243.field_1353);tick[0]=w.method_8510();
   m[0]=CorrectedNativeFlightMotion.detachedFixture(true,w,e,r,host,tick[0]);ctx.method_46226(m[0]!=null&&r.hover()&&!r.roof().isEmpty()&&!e.getBehaviour().getMoving().getWalk().getCanWalk()&&e.isFlying()&&e.method_5740(),"Native sheltered Dreepy hover arm refused");denyUnrelatedMoves(ctx,e);
  });
  for(int i=1;i<=150;i++){int d=i;ctx.method_35951(10+i,()->{
   if(done[0]||m[0]==null)return;var motion=m[0];var result=motion.advance(tick[0]+d);maxY[0]=Math.max(maxY[0],e.method_23318());
   ctx.method_46226(result==CorrectedNativeFlightMotion.Result.ADVANCED||result==CorrectedNativeFlightMotion.Result.HOVER_COMPLETE,"Native sheltered Dreepy held at "+d);
   ctx.method_46226(eId.equals(e.method_5667())&&pId.equals(e.getPokemon().getUuid())&&e.isFlying()&&e.method_5740()&&e.getCurrentPoseType()==PoseType.FLY&&!motion.landed()&&e.method_23318()>=start.y()-1e-6,"Dreepy landed or original changed");
   if(result==CorrectedNativeFlightMotion.Result.HOVER_COMPLETE){done[0]=true;ctx.method_46226(motion.hoverComplete()&&pos(e).distance(start)<1e-5&&maxY[0]>=start.y()+.99&&host.holds==0&&host.moves==motion.steps()&&host.moves==43,"Native Dreepy hover incomplete");
    denyUnrelatedMoves(ctx,e);motion.close();denyUnrelatedMoves(ctx,e);
    System.out.println("ORIGINS_DREEPY_CIRCUIT {\"species\":\"cobblemon:dreepy\",\"level\":10,\"moves\":"+host.moves+",\"airCells\":"+r.air().size()+",\"belowClearance\":"+r.clearance().size()+",\"roofCells\":"+r.roof().size()+",\"rise\":"+(maxY[0]-start.y())+",\"landed\":false,\"fixtureOnly\":true}");e.method_31472();ctx.method_36036();
   }else if(d==150)ctx.method_46226(false,"Native sheltered hover timed out");
  });}
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=80)
 public void dreepyChangedShelterFailsClosed(class_4516 ctx){
  var r=route(ctx,true,"thunderhead-weatherhouse/f040-hover");var w=ctx.method_35943();var e=spawn(ctx,r);var h=new Host(w,e,r);var start=r.points().getFirst();var m=new CorrectedNativeFlightMotion[1];var tick=new long[1];
  ctx.method_35951(10,()->{
   e.method_5814(start.x(),start.y(),start.z());e.method_18799(class_243.field_1353);tick[0]=w.method_8510();m[0]=CorrectedNativeFlightMotion.detachedFixture(true,w,e,r,h,tick[0]);
   ctx.method_46226(m[0]!=null,"Native sheltered hover initial arm refused");var c=r.roof().keySet().iterator().next();var air=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:air")).orElseThrow().method_9564();w.method_8652(new class_2338(c.x(),c.y(),c.z()),air,3);
  });
  ctx.method_35951(11,()->{if(m[0]==null)return;ctx.method_46226(m[0].advance(tick[0]+1)==CorrectedNativeFlightMotion.Result.HELD&&h.holds==1&&h.moves==0&&pos(e).distance(start)<1e-5&&m[0].advance(tick[0]+1)==CorrectedNativeFlightMotion.Result.HELD,"Native missing actual sheltered roof not held/no-retry");m[0].close();e.method_31472();ctx.method_36036();});
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=150)
 public void misdreavusGlacierCavityHoverNeverLands(class_4516 ctx){
  var r=route(ctx,true,"rimeveil-grotto/f015-hover");var w=ctx.method_35943();var e=spawn(ctx,r);var host=new Host(w,e,r);
  var m=new CorrectedNativeFlightMotion[1];var tick=new long[1];var start=r.points().getFirst();var maxY=new double[]{start.y()};var done=new boolean[1];var eid=e.method_5667();var pid=e.getPokemon().getUuid();
  ctx.method_35951(10,()->{
   e.method_5814(start.x(),start.y(),start.z());e.method_18799(class_243.field_1353);tick[0]=w.method_8510();
   m[0]=CorrectedNativeFlightMotion.detachedFixture(true,w,e,r,host,tick[0]);
   ctx.method_46226(m[0]!=null&&r.hover()&&r.roof().size()==6&&!e.getBehaviour().getMoving().getWalk().getCanWalk()&&e.isFlying()&&e.method_5740(),"Native single-mouth Misdreavus hover arm refused");denyUnrelatedMoves(ctx,e);
  });
  for(int i=1;i<=100;i++){int d=i;ctx.method_35951(10+i,()->{
   if(done[0]||m[0]==null)return;var motion=m[0];var result=motion.advance(tick[0]+d);maxY[0]=Math.max(maxY[0],e.method_23318());
   ctx.method_46226(result==CorrectedNativeFlightMotion.Result.ADVANCED||result==CorrectedNativeFlightMotion.Result.HOVER_COMPLETE,"Native glacier cavity Misdreavus held at "+d);
   ctx.method_46226(eid.equals(e.method_5667())&&pid.equals(e.getPokemon().getUuid())&&!e.isBattling()&&e.getPokemon().getOwnerUUID()==null&&e.isFlying()&&e.method_5740()&&e.getCurrentPoseType()==PoseType.FLY&&!motion.landed()&&e.method_23318()>=start.y()-1e-6,"Native Misdreavus landed or original changed");
   if(result==CorrectedNativeFlightMotion.Result.HOVER_COMPLETE){done[0]=true;
    ctx.method_46226(motion.hoverComplete()&&pos(e).distance(start)<1e-5&&maxY[0]>=start.y()+.49&&host.holds==0&&host.moves==motion.steps()&&host.moves==20,"Native fractional glacier cavity hover incomplete");
    denyUnrelatedMoves(ctx,e);motion.close();denyUnrelatedMoves(ctx,e);System.out.println("ORIGINS_MISDREAVUS_CIRCUIT {\"species\":\"cobblemon:misdreavus\",\"level\":9,\"moves\":"+host.moves+",\"airCells\":"+r.air().size()+",\"belowClearance\":"+r.clearance().size()+",\"roofCells\":"+r.roof().size()+",\"rise\":"+(maxY[0]-start.y())+",\"landed\":false,\"fixtureOnly\":true}");e.method_31472();ctx.method_36036();
   }else if(d==100)ctx.method_46226(false,"Native glacier cavity Misdreavus timed out");
  });}
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=150)
 public void spearowPendingNativeAssociationAndNoRearm(class_4516 ctx){
  var r=route(ctx);var w=ctx.method_35943();var e=spawn(ctx,r,true);var h=new Host(w,e,r);var start=r.points().getFirst();
  ctx.method_35951(2,()->{ctx.method_46226(CorrectedNativeFlightMotion.pending(e)&&pos(e).equals(start),"Native pending original drifted before association");denyUnrelatedMoves(ctx,e);denyStockDamage(ctx,e);});
  ctx.method_35951(10,()->{
   long t=w.method_8510();ctx.method_46226(e.getPokemon().getEntity()==e&&pos(e).equals(start)&&CorrectedNativeFlightMotion.pending(e),"Native association readiness moved pending original");
   ctx.method_46226(CorrectedNativeFlightMotion.handoffPending(false,w,e,r,h,t,true)==null&&CorrectedNativeFlightMotion.pending(e),"Unverified due consumed native pending marker");
   var motion=CorrectedNativeFlightMotion.handoffPending(true,w,e,r,h,t,true);
   ctx.method_46226(motion!=null&&!CorrectedNativeFlightMotion.pending(e)&&CorrectedNativeFlightMotion.marked(e)&&e.isFlying()&&e.method_5740(),"Native pending handoff failed at exact retained position");
   ctx.method_46226(CorrectedNativeFlightMotion.handoffPending(true,w,e,r,h,t,true)==null,"Native pending handoff could be replayed");
   denyStockDamage(ctx,e);motion.close();denyUnrelatedMoves(ctx,e);denyStockDamage(ctx,e);ctx.method_46226(CorrectedNativeFlightMotion.detachedFixture(true,w,e,r,h,t)==null,"Closed persisted original was automatically rearmed");e.method_31472();ctx.method_36036();
  });
 }
}
