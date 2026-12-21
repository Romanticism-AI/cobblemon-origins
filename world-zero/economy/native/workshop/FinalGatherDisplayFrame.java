package origins.workshop;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
/** Exact native marker display frame, no stock or inventory authority. */
final class FinalGatherDisplayFrame{
 static final Set<String> BASE=Set.of("kettle","outwash","shoulder","basalt_shoulder","calcite_rib","dry_fan"),STORM=Set.of("stormfern_bank","stormfern_clay","stormfern_shelf");
 record State(int state,boolean cue){}
 record Frame(UUID world,long tick,Map<String,State> pools){Frame{pools=Map.copyOf(pools);}}
 static boolean valid(Frame f){if(f==null||!WorkshopNativeProjection.uuid(f.world)||f.tick<0||f.tick>Long.MAX_VALUE-701||f.pools.size()!=9)return false;var expected=new HashSet<>(BASE);expected.addAll(STORM);return f.pools.keySet().equals(expected)&&f.pools.values().stream().allMatch(s->s!=null&&s.state>=0&&s.state<=3&&(!s.cue||s.state==2));}
 static Frame decode(byte[] raw){try{if(raw==null||raw.length==0||raw.length>8192)return null;var e=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8));if(!Arrays.equals(raw,FinalGatherXpWire.canonical(e)))return null;var o=e.getAsJsonObject();if(!o.keySet().equals(Set.of("schema","geometry","packset","stormfernMarker","world","tick","pools"))||!"origins/final-gather-display/1".equals(o.get("schema").getAsString())||!FinalPhysicalStageScope.GEOMETRY.equals(o.get("geometry").getAsString())||!FinalPhysicalStageScope.PACKSET.equals(o.get("packset").getAsString())||!NativeStormfernObserver.PROVIDER.equals(o.get("stormfernMarker").getAsString()))return null;var pool=o.getAsJsonObject("pools");Map<String,State> states=new TreeMap<>();for(var k:pool.keySet()){var s=pool.getAsJsonObject(k);if(!s.keySet().equals(Set.of("state","cue"))||!s.get("cue").getAsJsonPrimitive().isBoolean()||!s.get("state").getAsJsonPrimitive().isNumber()||!s.get("state").getAsString().matches("[0-3]"))return null;states.put(k,new State(s.get("state").getAsInt(),s.get("cue").getAsBoolean()));}String world=o.get("world").getAsString();UUID id=UUID.fromString(world);if(!id.toString().equals(world)||!o.get("tick").getAsJsonPrimitive().isNumber()||!o.get("tick").getAsString().matches("0|[1-9][0-9]*"))return null;var f=new Frame(id,Long.parseLong(o.get("tick").getAsString()),states);return valid(f)?f:null;}catch(RuntimeException|LinkageError refusal){return null;}}
 private FinalGatherDisplayFrame(){}
}
