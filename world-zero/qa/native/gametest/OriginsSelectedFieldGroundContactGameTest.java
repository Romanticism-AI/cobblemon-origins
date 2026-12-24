package origins.nativeproof;
import java.util.*;
import com.google.gson.*;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.properties.UncatchableProperty;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Actual selected six field/support beds translated into disposable stock
 * native fixture; not an installed world, player login or encounter grant. */
public final class OriginsSelectedFieldGroundContactGameTest implements FabricGameTest{
 private static final List<String> SLOTS=List.of("frostpine-hollow/bed-01","frostwillow-run-igglybuff/bed-01","reedlock-fen-floodgate/bed-01","reedwind-meadows-igglybuff/bed-01","cinderline-west-ash-fan-ekans/bed-01","emberthorn-wash-igglybuff/bed-01");
 private static JsonObject data(String name){try(var in=OriginsSelectedFieldGroundContactGameTest.class.getResourceAsStream(name)){if(in==null)throw new IllegalStateException("missing exact field geometry");return JsonParser.parseReader(new java.io.InputStreamReader(in,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();}catch(java.io.IOException denied){throw new IllegalStateException(denied);}}
 private static JsonObject find(JsonArray rows,String id){return rows.asList().stream().map(JsonElement::getAsJsonObject).filter(r->id.equals(r.get("slot").getAsString())).findFirst().orElseThrow();}
 private record Probe(String slot,String species,int level,int x,int y,int z,PokemonEntity entity,Object pokemon,class_243 position,class_238 body,float hp,int pokemonHp,List<class_2338> cells,List<class_2680> material){}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void actualSixNoAiFieldGroundContacts(class_4516 c){
  var world=c.method_35943();var policy=data("/field-selected-policy.json");var body=data("/field-selected-body.json");var rows=new ArrayList<Probe>();
  for(int i=0;i<SLOTS.size();i++){
   String slot=SLOTS.get(i);var spec=find(policy.getAsJsonArray("rows"),slot);var guard=find(body.getAsJsonArray("rows"),slot);var base=spec.getAsJsonArray("bed");
   int sx=base.get(0).getAsInt(),sy=base.get(1).getAsInt(),sz=base.get(2).getAsInt();var target=c.method_36052(new class_2338(2,3+5*i,2));
   int x=target.method_10263(),y=target.method_10264(),z=target.method_10260();var cells=new ArrayList<class_2338>();var material=new ArrayList<class_2680>();
   for(String key:List.of("floor","air"))for(var v:guard.getAsJsonArray(key)){var row=v.getAsJsonArray();var at=new class_2338(x+row.get(0).getAsInt()-sx,y+row.get(1).getAsInt()-sy,z+row.get(2).getAsInt()-sz);var s=class_7923.field_41175.method_17966(class_2960.method_60654(row.get(3).getAsString())).orElseThrow().method_9564();world.method_8652(at,s,3);cells.add(at);material.add(s);}
   String species=spec.get("species").getAsString();int level=spec.get("level").getAsInt();
   var props=new PokemonProperties();props.setSpecies(species);props.setLevel(level);props.setAlpha(false);props.setShiny(false);props.setScaleModifier(1f);props.setOriginalTrainerType(OriginalTrainerType.NONE);props.setCustomProperties(List.of(UncatchableProperty.INSTANCE.uncatchable()));
   var entity=props.createEntity(world,null);var m=entity.getPokemon();m.setScaleModifier(1f);m.setAlpha(false);UncatchableProperty.INSTANCE.uncatchable().apply(entity);entity.method_5977(true);entity.method_5971();entity.method_5780(CorrectedFieldCombatHost.MARKER);entity.method_5814(x+.5,y,z+.5);
   c.method_46226(world.method_18768(entity)&&world.method_14190(entity.method_5667())==entity&&entity.method_5987()&&entity.isUncatchable()&&entity.canWalk()&&!entity.canFly(), "actual selected NoAI stock insertion "+slot);
   var b=entity.method_5829();c.method_46226(b.field_1320-b.field_1323<=spec.get("conservativeWidth").getAsDouble()+.001&&b.field_1324-b.field_1321<=spec.get("conservativeWidth").getAsDouble()+.001&&b.field_1325-b.field_1322<=spec.get("conservativeHeight").getAsDouble()+.001,"actual selected body envelope "+slot);
   rows.add(new Probe(slot,species,level,x,y,z,entity,m,entity.method_19538(),b,entity.method_6032(),m.getCurrentHealth(),cells,material));
  }
  c.method_35951(8,()->{
   for(var p:rows){
    var e=p.entity();boolean linked=e.getPokemon()==p.pokemon()&&e.getPokemon().getEntity()==e;
    c.method_46226(linked&&world.method_14190(e.method_5667())==e&&e.method_5987()&&e.method_19538().equals(p.position())&&e.method_5829().equals(p.body()),"exact selected original before contact "+p.slot());
    for(int i=0;i<p.cells().size();i++)c.method_46226(world.method_8320(p.cells().get(i))==p.material().get(i),"exact translated raw geometry "+p.slot());
    boolean groundedBefore=e.method_24828();
    c.method_46226(!CorrectedPopulationGroundContact.confirm(e,world,p.x(),p.y(),p.z()),"field original cannot use ordinary/capture contact "+p.slot());
    e.method_5780(CorrectedOrdinarySpawnHost.MARKER);
    c.method_46226(!CorrectedPopulationGroundContact.confirmField(e,world,p.x(),p.y(),p.z())&&e.method_24828()==groundedBefore,"aliased marker denied before write "+p.slot());
    e.method_5738(CorrectedOrdinarySpawnHost.MARKER);
    c.method_46226(CorrectedPopulationGroundContact.confirmField(e,world,p.x(),p.y(),p.z())&&e.method_24828()&&e.method_19538().equals(p.position())&&e.method_5829().equals(p.body())&&e.method_6032()==p.hp()&&e.getPokemon().getCurrentHealth()==p.pokemonHp()&&e.method_5987(),"actual exact native one grounded contact "+p.slot());
    System.out.println("ORIGINS_SELECTED_FIELD_CONTACT "+p.slot()+" "+p.species()+" level="+p.level()+" groundedBefore="+groundedBefore+" groundedAfter=true rawExact=true nativeIdentity=true unchangedPoseHp=true markerAliasDenied=true");
   }
   for(var p:rows)p.entity().method_31472();c.method_36036();
  });
 }
}
