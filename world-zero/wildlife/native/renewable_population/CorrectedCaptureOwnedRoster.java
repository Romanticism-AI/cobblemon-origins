package origins.nativeproof;
import com.google.gson.*;
import java.util.*;
import javax.crypto.SecretKey;
/** Independently signed durable corrected unresolved capture UUID roster.
 * No owned mutation or activation; native host can deny exact pending target
 * custody across restart even when the original Java observer is absent. */
public final class CorrectedCaptureOwnedRoster{
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-PENDING-OWNED-ROSTER-V1";
 public record Entry(String slot,long generation,UUID actor,UUID pokemon,String state,String preparedSha,String boundSha){}
 private final CorrectedOriginScope scope;private final long observed,expires;private final Map<UUID,Entry> entries;
 private CorrectedCaptureOwnedRoster(CorrectedOriginScope s,long observed,long expires,Map<UUID,Entry> entries){scope=s;this.observed=observed;this.expires=expires;this.entries=Map.copyOf(entries);}
 public boolean current(CorrectedOriginScope s,long now){return scope.equals(s)&&observed<=now&&now<=expires;}
 public boolean pending(CorrectedOriginScope s,UUID pokemon,long now){return current(s,now)&&pokemon!=null&&entries.containsKey(pokemon);}
 public int count(){return entries.size();}
 public static CorrectedCaptureOwnedRoster verify(CorrectedOriginScope expected,byte[] raw,byte[] tag,SecretKey key,long now){
  try{
   if(expected==null||!expected.exact()||raw==null||raw.length>32768||!ModeCaptureSpawnProof.authentic(key,raw,tag))return null;var arr=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray();if(arr.size()!=2||!DOMAIN.equals(arr.get(0).getAsString()))return null;var o=arr.get(1).getAsJsonObject();
   ModeV2DeploymentPermit.exact(o,Set.of("scope","observed","expires","rows"));var scope=o.getAsJsonObject("scope");var exact=CorrectedCaptureNativeObserver.modeScope(expected);ModeV2DeploymentPermit.exact(scope,exact.keySet());for(var e:exact.entrySet())if(!e.getValue().equals(ModeV2DeploymentPermit.str(scope,e.getKey())))return null;
   long t=ModeV2DeploymentPermit.num(o,"observed"),until=ModeV2DeploymentPermit.num(o,"expires");if(t>now||until<now||until-t>20)return null;var rows=o.getAsJsonArray("rows");if(rows.size()>100)return null;
   var map=new HashMap<UUID,Entry>();var wires=new ArrayList<Map<String,Object>>();var slots=new HashSet<String>();
   for(var x:rows){var v=x.getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("slot","generation","actor","pokemon","state","preparedSha","boundSha"));String slot=ModeV2DeploymentPermit.str(v,"slot"),state=ModeV2DeploymentPermit.str(v,"state"),p=ModeV2DeploymentPermit.str(v,"preparedSha");long generation=ModeV2DeploymentPermit.num(v,"generation");var actor=ModeV2DeploymentPermit.uid(v,"actor");var pokemon=ModeV2DeploymentPermit.uid(v,"pokemon");
    String b=v.get("boundSha").isJsonNull()?null:ModeV2DeploymentPermit.str(v,"boundSha");if(!slot.matches("[a-z0-9-]+/bed-01")||generation<=0||actor.equals(pokemon)||!Set.of("prepared","inserting","bound","seated","debited","terminal","missed","removed","clearing").contains(state)||!FiftyRegionalAdmission.digest(p)||((state.equals("prepared")||state.equals("inserting"))?b!=null:!FiftyRegionalAdmission.digest(b))||!slots.add(slot+":"+generation)||map.put(pokemon,new Entry(slot,generation,actor,pokemon,state,p,b))!=null)return null;
    var row=new TreeMap<String,Object>();row.put("slot",slot);row.put("generation",generation);row.put("actor",FiftyRegionalAdmission.hex(actor));row.put("pokemon",FiftyRegionalAdmission.hex(pokemon));row.put("state",state);row.put("preparedSha",p);row.put("boundSha",b);wires.add(row);
   }
   return Arrays.equals(raw,FiftyRegionalAdmission.canonical(List.of(DOMAIN,Map.of("scope",exact,"observed",t,"expires",until,"rows",wires))))?new CorrectedCaptureOwnedRoster(expected,t,until,map):null;
  }catch(Exception|LinkageError denied){return null;}
 }
}
