package origins.nativeproof;
import java.util.*;
import com.google.gson.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import com.cobblemon.mod.common.battles.BattleFormat;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Actual selected stock boss/assistant specimens in translated test-only geometry.
 * No player authorization, battle, dungeon clear, reward or production mount. */
public final class OriginsGuardianSpecimenGameTest implements FabricGameTest{
 private static JsonObject book(String name){try(var in=OriginsGuardianSpecimenGameTest.class.getResourceAsStream(name)){if(in==null)throw new IllegalStateException("missing selected corpus");return JsonParser.parseString(new String(in.readAllBytes(),java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();}catch(Exception denied){throw new IllegalStateException(denied);}}
 private static List<JsonObject> profiles(String site){
  var out=new ArrayList<JsonObject>();var p=book("/origins-selected-pair.json");var solo=book("/origins-selected-solo.json");
  for(var row:p.getAsJsonArray("sites")){var r=row.getAsJsonObject();if(site.equals(r.get("site").getAsString())){var v=r.get("pairProfile");if(v.isJsonArray()){for(var value:v.getAsJsonArray())out.add(value.getAsJsonObject());}else{out.add(v.getAsJsonObject().getAsJsonObject("guardian"));out.add(v.getAsJsonObject().getAsJsonObject("support"));}}}
  for(var row:solo.getAsJsonArray("rows")){var r=row.getAsJsonObject();if(site.equals(r.get("site").getAsString()))out.add(r.getAsJsonObject("profile"));}
  return List.copyOf(out);
 }
 private record Sample(GuardianSelectedSpecimenFactory.Target target,PokemonEntity entity,UUID entityId,UUID pokemonId){}
 private static void test(class_4516 ctx,String site){
  ctx.method_46226(GuardianSelectedNativeGuard.transformed(),"Actual selected guardian guard mixins absent");var profiles=profiles(site);ctx.method_46226(profiles.size()==(Set.of("whiteout","thunderhead","ashencrown").contains(site)?2:3),"Missing exact selected profile");
  var w=ctx.method_35943();var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:smooth_basalt")).orElseThrow().method_9564();var air=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:air")).orElseThrow().method_9564();
  var samples=new ArrayList<Sample>();var ids=new HashSet<UUID>();
  for(int i=0;i<profiles.size();i++){
   var json=profiles.get(i);var pos=ctx.method_36052(new class_2338(2,3+5*i,2));int x=pos.method_10263(),y=pos.method_10264(),z=pos.method_10260();
   for(int a=x-2;a<=x+2;a++)for(int b=z-2;b<=z+2;b++){w.method_8652(new class_2338(a,y-1,b),floor,3);for(int h=y;h<y+3;h++)w.method_8652(new class_2338(a,h,b),air,3);}
   var moves=new ArrayList<GuardianLoadoutSpec.MoveSpec>();for(var mv:json.getAsJsonArray("moves")){if(mv.isJsonArray()){var m=mv.getAsJsonArray();moves.add(new GuardianLoadoutSpec.MoveSpec(m.get(0).getAsString(),m.get(1).getAsInt()));}else{String id=mv.getAsString();int pp=switch(id){case "tackle","scratch"->35;case "astonish","smackdown","flameburst"->15;case "powdersnow","ember"->25;case "leer","tailwhip","thundershock"->30;case "feintattack","charge"->20;case "growl"->40;default->throw new IllegalStateException("unknown exact PP "+id);};moves.add(new GuardianLoadoutSpec.MoveSpec(id,pp));}}
   String species=json.get("species").getAsString().toLowerCase(Locale.ROOT);if(!species.startsWith("cobblemon:"))species="cobblemon:"+species;
   var t=new GuardianSelectedSpecimenFactory.Target(species,json.get("level").getAsInt(),json.get("ability").getAsString(),moves,i!=1,x,y,z);
   var e=GuardianSelectedSpecimenFactory.build(w,t);
   ctx.method_46226(e!=null,"Actual stock selected specimen preparation refused: "+site+"/"+t.species()+" Lv"+t.level());var pokemon=e.getPokemon();
   ctx.method_46226(GuardianSelectedSpecimenFactory.shape(t,pokemon)&&e.isUncatchable()&&pokemon.isUncatchable()&&pokemon.getOwnerUUID()==null&&pokemon.getOriginalTrainerType()==OriginalTrainerType.NONE&&pokemon.getOriginalTrainer()==null&&pokemon.getStoreCoordinates().get()==null&&!e.isBattling()&&ids.add(e.method_5667())&&ids.add(pokemon.getUuid()),"Actual selected stock identity, shape or HP mismatch");
   ctx.method_46226(w.method_18768(e)&&w.method_14190(e.method_5667())==e,"Selected stock fixture insertion refused");
   samples.add(new Sample(t,e,e.method_5667(),pokemon.getUuid()));
  }
  ctx.method_35951(8,()->{
   try{for(var s:samples){var e=s.entity();var t=s.target();var pokemon=e.getPokemon();var body=e.method_5829();boolean large=t.species().equals("cobblemon:camerupt")&&t.alpha();int r=large?2:1;
    ctx.method_46226(s.entityId().equals(e.method_5667())&&s.pokemonId().equals(pokemon.getUuid())&&pokemon.getEntity()==e&&w.method_14190(e.method_5667())==e&&e.isUncatchable()&&pokemon.isUncatchable()&&e.method_5987()&&GuardianSelectedSpecimenFactory.shape(t,pokemon),"Actual selected stock association or profile changed");
    ctx.method_46226(GuardianSelectedSpecimenFactory.confirmGroundContact(w,t,e)&&(e.method_24828()||GuardianSelectedSpecimenFactory.hoverSupported(w,t,e))&&w.method_8587(e,body)&&w.method_8333(e,body,x->x instanceof class_1309&&x.method_5805()).isEmpty(),"Actual selected grounded dry collision envelope refused: "+site+"/"+t.species()+" grounded="+e.method_24828()+" collision="+w.method_8587(e,body)+" others="+w.method_8333(e,body,x->x instanceof class_1309&&x.method_5805()).size()+" posY="+e.method_23318()+" expectedY="+t.y()+" noGravity="+e.method_5740());
    ctx.method_46226(body.field_1323>=t.x()-r&&body.field_1320<=t.x()+r+1&&body.field_1321>=t.z()-r&&body.field_1324<=t.z()+r+1&&body.field_1322>=t.y()-.075&&body.field_1325<=t.y()+3,"Actual selected body exceeds intended geometry: "+site+"/"+t.species()+" "+body);
    if(large)ctx.method_46226(body.field_1320-body.field_1323>3&&body.field_1320-body.field_1323<=3.05&&body.field_1325-body.field_1322>=2.20&&body.field_1325-body.field_1322<=2.30,"Actual Camerupt capstone alpha body not in exact known oversized interval");
    var mock=ctx.method_36021(class_1934.field_9215);float hp=e.method_6032();int ph=pokemon.getCurrentHealth();ctx.method_46226(GuardianSelectedNativeGuard.marked(e)&&!e.method_5643(mock.method_48923().method_48802(mock),1f)&&e.method_6032()==hp&&pokemon.getCurrentHealth()==ph,"Actual selected field damage not independently refused");
    var packet=new BattleChallengePacket(e.method_5628(),UUID.randomUUID(),BattleFormat.Companion.getGEN_9_SINGLES());ctx.method_46226(GuardianSelectedNativeGuard.blockBattleTarget(packet,w.method_8503(),w),"Actual native marker challenge lookup not refused");
    var saved=new class_2487();ctx.method_46226(e.method_5662(saved)&&saved.method_10554("Tags",8).stream().anyMatch(tag->GuardianSelectedNativeGuard.MARKER.equals(tag.method_10714())),"Actual selected guard marker did not persist");
    var reloaded=class_1299.method_5892(saved,w).orElseThrow();ctx.method_46226(reloaded instanceof PokemonEntity,"Actual selected saved entity type changed");var orphan=(PokemonEntity)reloaded;
    ctx.method_46226(orphan!=e&&orphan.method_5667().equals(s.entityId())&&orphan.getPokemon().getUuid().equals(s.pokemonId())&&GuardianSelectedNativeGuard.blockDamage(orphan)&&orphan.isUncatchable()&&w.method_14190(orphan.method_5667())==e,"Actual re-materialized selected orphan lost marker or identity");
    var sample=new TreeMap<String,Object>();sample.put("site",site);sample.put("species",t.species());sample.put("level",t.level());sample.put("alpha",t.alpha());sample.put("ability",t.ability());sample.put("hp",pokemon.getMaxHealth());sample.put("moves",t.moves().size());sample.put("width",body.field_1320-body.field_1323);sample.put("height",body.field_1325-body.field_1322);sample.put("fixtureOnly",true);sample.put("nativeGuardDamageDenied",true);sample.put("mockNativeChallengeLookupDenied",true);sample.put("persistedGuardMarker",true);sample.put("reloadedOrphanMarker",true);sample.put("grounded",e.method_24828());sample.put("nativeHoverSupported",!e.method_24828()&&GuardianSelectedSpecimenFactory.hoverSupported(w,t,e));System.out.println("ORIGINS_GUARDIAN_SPECIMEN "+new Gson().toJson(sample));
   }
   if(site.equals("moraine")){
    var t=samples.getFirst().target();int y=t.y()+20;w.method_8652(new class_2338(t.x(),y-1,t.z()),floor,3);
    var props=new PokemonProperties();props.setSpecies("cobblemon:numel");props.setLevel(5);props.setAlpha(false);var e=props.createEntity(w,null);e.method_5977(true);e.method_5814(t.x()+.5,y,t.z()+.5);
    ctx.method_46226(w.method_18768(e)&&!GuardianSelectedNativeGuard.marked(e),"Unmarked stock control insertion refused");try{
     var mock=ctx.method_36021(class_1934.field_9215);var packet=new BattleChallengePacket(e.method_5628(),UUID.randomUUID(),BattleFormat.Companion.getGEN_9_SINGLES());float hp=e.method_6032();int ph=e.getPokemon().getCurrentHealth();
     ctx.method_46226(!GuardianSelectedNativeGuard.blockBattleTarget(packet,w.method_8503(),w)&&e.method_5643(mock.method_48923().method_48802(mock),1f)&&e.method_6032()<hp&&e.getPokemon().getCurrentHealth()==ph,"Unmarked stock behavior modified by selected guard");
     System.out.println("ORIGINS_GUARDIAN_UNMARKED_CONTROL PASS");
    }finally{e.method_31472();}
   }}finally{for(var s:samples)s.entity().method_31472();}ctx.method_36036();
  });
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100) public void moraine(class_4516 c){test(c,"moraine");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100) public void reedglass(class_4516 c){test(c,"reedglass");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100) public void cinderline(class_4516 c){test(c,"cinderline");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100) public void iceglass(class_4516 c){test(c,"iceglass");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100) public void fulgar(class_4516 c){test(c,"fulgar");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100) public void blackglass(class_4516 c){test(c,"blackglass");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100) public void whiteout(class_4516 c){test(c,"whiteout");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100) public void thunderhead(class_4516 c){test(c,"thunderhead");}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100) public void ashencrown(class_4516 c){test(c,"ashencrown");}
}
