package origins.nativeproof;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.properties.UncatchableProperty;
import com.google.gson.*;
import java.util.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;

/** Seventeen stock native insertions on translated exact raw stage floor/body
 * envelopes; not the actual live stage, authenticated seats or repin. */
public final class OriginsHeldGroundReplacementInsertionGameTest implements FabricGameTest{
 private record Probe(JsonObject row,PokemonEntity entity,class_2338 feet){}
 private static JsonObject review(){
  try(var in=OriginsHeldGroundReplacementInsertionGameTest.class.getResourceAsStream("/origins-held-ground-17-envelope.json")){
   if(in==null)throw new IllegalStateException("exact reviewed envelope absent");
   return JsonParser.parseString(new String(in.readAllBytes(),StandardCharsets.UTF_8)).getAsJsonObject();
  }catch(IOException denied){throw new IllegalStateException(denied);}
 }
 private static class_2338 relative(class_2338 p,JsonArray a){return new class_2338(p.method_10263()+a.get(0).getAsInt(),p.method_10264()+a.get(1).getAsInt(),p.method_10260()+a.get(2).getAsInt());}
 private static void place(class_4516 c,class_2338 base,JsonArray list){
  var w=c.method_35943();for(var value:list){
   var row=value.getAsJsonArray();var state=row.get(3).getAsJsonObject();
   c.method_46226(state.keySet().equals(Set.of("Name")),"raw fixture requires independent state mapping");
   var block=class_7923.field_41175.method_17966(class_2960.method_60654(state.get("Name").getAsString())).orElseThrow();
   w.method_8652(relative(base,row),block.method_9564(),3);
  }
 }
 private static boolean geometry(class_4516 c,Probe p){
  var w=c.method_35943();var e=p.entity;var eBox=e.method_5829();var row=p.row;
  if(e.method_31481()||!e.method_5805()||w.method_14190(e.method_5667())!=e||e.getPokemon().getEntity()!=e||!e.method_24828()||!e.method_5987()||!e.canWalk()||e.canFly()||eBox.field_1320-eBox.field_1323>row.get("conservativeWidth").getAsDouble()+.001||eBox.field_1324-eBox.field_1321>row.get("conservativeWidth").getAsDouble()+.001||eBox.field_1325-eBox.field_1322>row.get("conservativeHeight").getAsDouble()+.001||!w.method_8587(e,eBox))return false;
  for(var key:List.of("floorRelative","bodyRelative"))for(var value:row.getAsJsonArray(key)){
   var r=value.getAsJsonArray();var state=w.method_8320(relative(p.feet,r));if(!class_7923.field_41175.method_10221(state.method_26204()).toString().equals(r.get(3).getAsJsonObject().get("Name").getAsString()))return false;
  }
  return true;
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void actualHeldGroundInsets(class_4516 c){
  var doc=review();var rows=doc.getAsJsonArray("rows");c.method_46226(rows.size()==17&&!doc.get("runtimeActivation").getAsBoolean()&&!doc.get("repin").getAsBoolean(),"review scope");
  var w=c.method_35943();var probes=new ArrayList<Probe>();int i=0;var base=c.method_36052(new class_2338(2,2,2));
  int cx=base.method_10263()>>4,cz=base.method_10260()>>4;
  var chunk=new class_1923(cx,cz);boolean previouslyForced=w.method_17984().contains(chunk.method_8324());if(!previouslyForced)w.method_17988(cx,cz,true);
  for(var value:rows){
   var row=value.getAsJsonObject();var feet=new class_2338((cx<<4)+1+(i%5)*3,base.method_10264(),(cz<<4)+1+(i/5)*3);i++;
   place(c,feet,row.getAsJsonArray("floorRelative"));place(c,feet,row.getAsJsonArray("bodyRelative"));
   var props=new PokemonProperties();props.setSpecies(row.get("species").getAsString());props.setLevel(row.get("level").getAsInt());props.setScaleModifier(1f);props.setAlpha(false);props.setShiny(false);props.setOriginalTrainerType(OriginalTrainerType.NONE);
   var e=props.createEntity(w,null);var m=e.getPokemon();m.setAlpha(false);m.setScaleModifier(1f);UncatchableProperty.INSTANCE.uncatchable().apply(e);
   e.method_5977(true);e.method_5971();e.method_5780(i%3==0?CorrectedFieldCombatHost.MARKER:i%3==1?CorrectedOrdinarySpawnHost.MARKER:CorrectedCaptureSpawnHost.MARKER);e.method_5814(feet.method_10263()+.5,feet.method_10264(),feet.method_10260()+.5);
   c.method_46226(m.getSpecies().getResourceIdentifier().toString().equals(row.get("species").getAsString())&&m.getLevel()==row.get("level").getAsInt()&&m.getForm()==m.getSpecies().getStandardForm()&&m.getOwnerUUID()==null&&m.getOriginalTrainerType()==OriginalTrainerType.NONE&&m.isUncatchable()&&w.method_18768(e),"actual released native insertion refused "+row.get("site"));
   probes.add(new Probe(row,e,feet));
  }
  c.method_36003(20,()->{
   int beforeCount=0,contactCount=0;
   for(var p:probes){
    var e=p.entity;var pos=e.method_19538();if(!e.method_24828())beforeCount++;
    boolean field=e.method_5752().contains(CorrectedFieldCombatHost.MARKER);
    c.method_46226(!(field?CorrectedPopulationGroundContact.confirmField(e,w,p.feet.method_10263()+1,p.feet.method_10264(),p.feet.method_10260()):CorrectedPopulationGroundContact.confirm(e,w,p.feet.method_10263()+1,p.feet.method_10264(),p.feet.method_10260()))&&e.method_19538().equals(pos),"wrong bed contact accepted");
    c.method_46226(!(field?CorrectedPopulationGroundContact.confirm(e,w,p.feet.method_10263(),p.feet.method_10264(),p.feet.method_10260()):CorrectedPopulationGroundContact.confirmField(e,w,p.feet.method_10263(),p.feet.method_10264(),p.feet.method_10260()))&&e.method_19538().equals(pos),"foreign marker contact accepted");
    var box=e.method_5829();var vel=e.method_18798();boolean contact=(field?CorrectedPopulationGroundContact.confirmField(e,w,p.feet.method_10263(),p.feet.method_10264(),p.feet.method_10260()):CorrectedPopulationGroundContact.confirm(e,w,p.feet.method_10263(),p.feet.method_10264(),p.feet.method_10260()))&&e.method_19538().equals(pos);
    if(contact)contactCount++;else System.out.println("ORIGINS_HELD_GROUND_CONTACT_TRIAGE "+p.row.get("site")+" ground="+e.method_24828()+" noclip="+e.field_5960+" xy="+e.method_19538()+" before="+pos+" afterBox="+e.method_5829()+" beforeBox="+box+" velocity="+vel+" chunkLoaded="+w.method_8398().method_12123(p.feet.method_10263()>>4,p.feet.method_10260()>>4)+" blockSupport="+w.method_20812(e,box.method_989(0,-.01,0)).iterator().hasNext()+" currentCollisionFree="+w.method_8587(e,box)+" alive="+e.method_5805()+" linked="+(e.getPokemon().getEntity()==e)+" noAI="+e.method_5987()+" walk="+e.canWalk()+" fly="+e.canFly()+" markers="+e.method_5752()+" fall="+e.field_6017+" supported="+!w.method_8587(e,box.method_989(0,-.0625,0))+" livingBelow="+w.method_8333(e,box.method_989(0,-.0625,0),q->q instanceof class_1309&&q.method_5805()).size());
   }
   System.out.println("ORIGINS_HELD_GROUND_CONTACT initialNoGround="+beforeCount+" exactContact="+contactCount+" noPositionChange=true");
   c.method_46226(contactCount==17,"actual native contact only "+contactCount+"/17");
  });
  c.method_36003(28,()->{
   var ids=new HashSet<UUID>();var pk=new HashSet<UUID>();
   int accepted=0;for(var p:probes){
    var e=p.entity;var box=e.method_5829();
    boolean pass=geometry(c,p)&&ids.add(e.method_5667())&&pk.add(e.getPokemon().getUuid());if(pass)accepted++;
    if(!pass){System.out.println("ORIGINS_HELD_GROUND_TRIAGE "+p.row.get("site")+" alive="+e.method_5805()+" removed="+e.method_31481()+" loaded="+(w.method_14190(e.method_5667())==e)+" linked="+(e.getPokemon().getEntity()==e)+" grounded="+e.method_24828()+" noAI="+e.method_5987()+" walk="+e.canWalk()+" fly="+e.canFly()+" width="+(box.field_1320-box.field_1323)+" height="+(box.field_1325-box.field_1322)+" collisionFree="+w.method_8587(e,box)+" pos="+e.method_19538()+" age="+e.field_6012);e.method_31472();continue;}
    System.out.println("ORIGINS_HELD_GROUND_INSERT "+p.row.get("site").getAsString()+" "+p.row.get("species").getAsString()+" "+p.row.get("level").getAsInt()+" actualW="+(box.field_1320-box.field_1323)+" actualH="+(box.field_1325-box.field_1322)+" grounded=true translatedFloorExact=true approval="+p.row.get("approval").getAsString());
    e.method_31472();
   }
   c.method_46226(accepted==17,"actual grounded body/floor accepted "+accepted+"/17");if(!previouslyForced)w.method_17988(cx,cz,false);c.method_36036();
  });
 }
}
